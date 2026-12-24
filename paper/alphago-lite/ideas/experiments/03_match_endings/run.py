"""Experiment 03: replay recorded matches with their original seeds and score each game twice,
as the old play_match did (raw) and at the position where the game first ended (correct).
Imports the trainer read-only; writes only to results/. Resumable.

    python run.py --runs <repo>/trainer/runs [--sets log fresh32 ...] [--workers 10]
"""
import argparse
import json
import multiprocessing as mp
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[2]
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "trainer"))

SETS = ["strength_v2", "log", "fresh32", "cons64", "anchored", "strength", "log_v2"]


def play(job):
    """The old play_match loop, kept here so the recorded results stay reproducible."""
    key, wa, wb, n, sims, seed, rule_a, rule_b, max_moves = job
    import numpy as np
    import torch
    from alphago_lite.go import Position
    from alphago_lite.mcts import run_searches
    from alphago_lite.net import Evaluator, load_net
    from alphago_lite.selfplay import _pick
    torch.set_num_threads(1)
    rng = np.random.default_rng(seed)
    evs, rules = (Evaluator(load_net(wa)), Evaluator(load_net(wb))), (rule_a, rule_b)
    pos = [Position(max_moves=max_moves) for _ in range(n)]
    a_black = [i < n // 2 for i in range(n)]
    ended = {}  # game -> position where it first ended
    active = list(range(n))
    while active:
        for who in (0, 1):
            idx = [i for i in active if ((pos[i].to_play == 1) == a_black[i]) == (who == 0)]
            if not idx:
                continue
            roots = run_searches([pos[i] for i in idx], evs[who], sims, pass_rule=rules[who])
            for i, root in zip(idx, roots):
                pos[i] = pos[i].play(_pick(root.N, pos[i].move_count, 6, rng))
                if i not in ended and pos[i].is_over():
                    ended[i] = pos[i]
        active = [i for i in active if not pos[i].is_over()]
    won = lambda p, i: (p.winner() == 1) == a_black[i]
    return key, [{"raw": won(pos[i], i), "correct": won(ended[i], i), "a_black": a_black[i],
                  "end_move": ended[i].move_count, "last_move": pos[i].move_count} for i in range(n)]


def matches(name, runs):
    """(key, weights A, weights B, chunks, games per chunk, sims, seed(chunk), rules, max_moves, recorded A wins)"""
    from alphago_lite.go import MAX_MOVES
    w = lambda run, g: str(runs / run / "weights" / f"gen_{g:04d}.pt")
    load = lambda p: json.loads(Path(p).read_text())
    if name in ("log", "log_v2"):
        run, v2 = ("v2", True) if name == "log_v2" else ("main", False)
        m = load(runs / run / "metrics.json")
        cap = m["config"].get("max_moves", MAX_MOVES) if v2 else MAX_MOVES
        for g in m["generations"]:
            if g.get("winrate_vs_prev") is not None and g["gen"] > (44 if v2 else 0):
                n = g["gen"]
                yield (f"{name}:{n}:{n - 1}", w(run, n), w(run, n - 1), 10, 4, 32, lambda c, n=n: n * 7919 + c,
                       (v2, v2), cap, round(g["winrate_vs_prev"] * 40))
    elif name == "fresh32":
        for r in load(HERE.parent / "01_fresh_32sim_replay/results/replay32.json")["results"]:
            a = r["a"]
            yield (f"{name}:{a}:{r['b']}", w("main", a), w("main", r["b"]), 10, 4, 32,
                   lambda c, a=a: 777000 + 1000 * a + c, (False, False), MAX_MOVES, r["wins_a"])
    elif name in ("cons64", "anchored"):
        for r in load(PAPER / "data" / ("consecutive.json" if name == "cons64" else "anchored.json"))["results"]:
            a, b = r["a"], r["b"]
            yield (f"{name}:{a}:{b}", w("main", a), w("main", b), 10, 4, 64,
                   lambda c, a=a, b=b: 1_000_003 * a + 1009 * b + c, (False, False), MAX_MOVES, r["wins_a"])
    else:
        run = "v2" if name == "strength_v2" else "main"
        for r in load(runs / run / "strength.json"):
            ra, rb = r.get("pass_rule", False), r.get("vs_pass_rule", False)
            vs_run = Path(r["vs_run"]).name if r.get("vs_run") else run
            yield (f"{name}:{r['gen']}:{r['vs']}" + (":both" if ra and rb and r["gen"] == 51 else ""), w(run, r["gen"]),
                   w(vs_run, r["vs"]), 10, 8, r["sims"], lambda c: 99 + c, (ra, rb), MAX_MOVES, r["wins"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=Path, default=ROOT / "trainer/runs")
    ap.add_argument("--sets", nargs="+", default=SETS, choices=SETS)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--limit", type=int, default=None, help="matches per set (for a trial)")
    args = ap.parse_args()
    out = HERE / "results" / "rescored.json"
    out.parent.mkdir(exist_ok=True)
    done = json.loads(out.read_text()) if out.exists() else {}
    jobs, recorded, sims_of = [], {}, {}
    for name in args.sets:
        for key, wa, wb, chunks, per, sims, seed, rules, cap, rec in list(matches(name, args.runs))[:args.limit]:
            if key in done:
                continue
            recorded[key], sims_of[key] = rec, sims
            jobs += [(key, wa, wb, per, sims, seed(c), *rules, cap) for c in range(chunks)]
    need = defaultdict(int)
    for j in jobs:
        need[j[0]] += 1
    print(f"{len(recorded)} matches, {len(jobs)} jobs", flush=True)
    got, t = defaultdict(list), time.time()
    with mp.get_context("spawn").Pool(args.workers) as pool:
        for key, games in pool.imap_unordered(play, jobs):
            got[key].append(games)
            if len(got[key]) < need[key]:
                continue
            g = [x for chunk in got.pop(key) for x in chunk]
            raw = sum(x["raw"] for x in g)
            done[key] = {"sims": sims_of[key], "games": len(g), "recorded_a": recorded[key], "raw_a": raw,
                         "correct_a": sum(x["correct"] for x in g), "reproduced": raw == recorded[key],
                         "resumed": sum(x["last_move"] > x["end_move"] + 1 for x in g),
                         "to_a": sum(x["raw"] and not x["correct"] for x in g),
                         "to_b": sum(x["correct"] and not x["raw"] for x in g)}
            out.write_text(json.dumps(done, indent=1, sort_keys=True))
            d = done[key]
            print(f"{key}: recorded {d['recorded_a']} raw {raw} correct {d['correct_a']} of {len(g)}"
                  f"{'' if d['reproduced'] else '  NOT REPRODUCED'} [{time.time() - t:.0f}s]", flush=True)


if __name__ == "__main__":
    main()

"""Correct the match results in an exported metrics.json.

    python -m alphago_lite.rescored ../web/data/metrics.json ../MacApp/Resources/metrics.json

Matches played before December 2026 let one side play on after a game had ended (see
paper/alphago-lite/ideas/experiments/03_match_endings). This replaces their win rates,
chained Elo and head-to-head wins with the rescored ones, and keeps the recorded values
next to them. The exporters call it, so the run's own logs are never changed.
"""
import argparse
import json
import math
from pathlib import Path

RESCORED = Path(__file__).resolve().parents[2] / "paper/alphago-lite/data/rescored.json"


def elo_gain(winrate):
    """Elo difference for a win rate; same formula as train.py."""
    w = min(max(winrate, 0.02), 0.98)
    return -400 * math.log10(1 / w - 1)


def _find(table, name, a, b, recorded):
    """The rescored match, if it is this one: same pair, same recorded score."""
    for key in (f"{name}:{a}:{b}", f"{name}_v2:{a}:{b}"):
        r = table.get(key)
        if r and abs(r["recorded_a"] / r["games"] - recorded) < 1e-3:
            return r
    return None


def correct(metrics, table=None):
    """Return a corrected copy of an exported metrics dict. A run that isn't the rescored one comes back unchanged."""
    if table is None:
        table = json.loads(RESCORED.read_text())
    out = json.loads(json.dumps(metrics))
    if out.get("rescored"):
        return out
    gens = out["generations"]
    log = {g["gen"]: _find(table, "log", g["gen"], g["gen"] - 1, g["winrate_vs_prev"])
           for g in gens if g.get("winrate_vs_prev") is not None}
    # The run is the rescored one only if every generation the file covers matches it.
    if any(r is None and (f"log:{n}:{n - 1}" in table or f"log_v2:{n}:{n - 1}" in table) for n, r in log.items()) \
            or not any(log.values()):
        return out
    elo = gens[0]["elo"]
    for g in gens:
        g["elo_recorded"] = g["elo"]
        if g.get("winrate_vs_prev") is not None:
            g["winrate_vs_prev_recorded"] = g["winrate_vs_prev"]
            r = log[g["gen"]]
            if r:
                g["winrate_vs_prev"] = r["correct_a"] / r["games"]
            elo += elo_gain(g["winrate_vs_prev"])
        g["elo"] = round(elo, 1)
    for c in out.get("strength_checks") or []:
        r = _find(table, "strength", c["gen"], c["vs"], c["wins"] / c["games"])
        if r:
            c["wins_recorded"], c["wins"] = c["wins"], r["correct_a"]
    out["rescored"] = True
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", type=Path)
    for path in ap.parse_args().files:
        before = json.loads(path.read_text())
        after = correct(before)
        path.write_text(json.dumps(after))
        print(f"{path}: {'corrected' if after != before else 'unchanged'}, "
              f"last Elo {before['generations'][-1]['elo']} -> {after['generations'][-1]['elo']}")


if __name__ == "__main__":
    main()

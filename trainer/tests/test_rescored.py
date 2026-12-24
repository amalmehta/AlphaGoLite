import json

import pytest

from alphago_lite.rescored import correct, elo_gain

TABLE = {
    "log:1:0": {"recorded_a": 16, "correct_a": 20, "games": 40},
    "log:2:1": {"recorded_a": 22, "correct_a": 30, "games": 40},
    "strength:2:0": {"recorded_a": 46, "correct_a": 50, "games": 80},
}


def run(*rates):
    gens, elo = [{"gen": 0, "elo": 0.0}], 0.0
    for i, w in enumerate(rates, 1):
        elo += elo_gain(w)
        gens.append({"gen": i, "elo": round(elo, 1), "winrate_vs_prev": w})
    return {"generations": gens, "strength_checks": [{"gen": 2, "vs": 0, "wins": 46, "games": 80}]}


def test_corrects_the_rescored_run_and_keeps_the_record():
    before = run(0.4, 0.55)
    copy = json.loads(json.dumps(before))
    after = correct(before, TABLE)
    assert before == copy
    assert [g.get("winrate_vs_prev") for g in after["generations"]] == [None, 0.5, 0.75]
    assert [g["elo"] for g in after["generations"]] == [0.0, 0.0, pytest.approx(elo_gain(0.75), abs=0.06)]
    assert [g["elo_recorded"] for g in after["generations"]] == [g["elo"] for g in before["generations"]]
    assert (after["strength_checks"][0]["wins"], after["strength_checks"][0]["wins_recorded"]) == (50, 46)
    assert correct(after, TABLE) == after


def test_later_generations_carry_on_from_the_corrected_total():
    after = correct(run(0.4, 0.55, 0.6), TABLE)
    assert after["generations"][3]["winrate_vs_prev"] == 0.6
    assert after["generations"][3]["elo"] == pytest.approx(elo_gain(0.75) + elo_gain(0.6), abs=0.06)


def test_leaves_other_runs_alone():
    other = run(0.4, 0.6)
    assert correct(other, TABLE) == other

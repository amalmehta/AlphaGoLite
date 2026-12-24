# Second run, generations 45–107

Copied from `trainer/runs/v2/`, as recorded:

- `metrics.json`: losses, game lengths and the 40-game match against the previous generation.
- `strength.json`: 80-game head-to-head matches.
- `gnugo.json`: every game against GNU Go 3.8 level 1, with moves and both programs' scores.

Matches in `metrics.json` and `strength.json` were played before `play_match` was fixed. Rescored, generation 51 beats
44 in 55 of 80 instead of 54, and two of the 2,520 games in `metrics.json` change winner; generation 107's results don't
change. See [experiment 03](../../../paper/alphago-lite/ideas/experiments/03_match_endings/findings.md).

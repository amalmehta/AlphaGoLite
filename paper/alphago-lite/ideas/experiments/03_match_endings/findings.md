# Experiment 03 findings: a one-sided ending caused the false decline (run 2026-12-23, 5.8 h on a busy machine)

All numbers from `results/rescored.json`. All 193 matches (8,360 games) reproduced their recorded result exactly.
211 winners were wrong, every one in favor of side B.

| Set | Newer network on side | Recorded | Rescored | 95% Wilson |
|---|---|---|---|---|
| Training log, gens 25–44, 32 sims | A | 394/800 = 0.492 | 435/800 = 0.544 | 0.509–0.578 |
| Fresh seeds, 32 sims (experiment 01) | B | 457/800 = 0.571 | 422/800 = 0.527 | 0.493–0.562 |
| 64 sims | B | 430/800 = 0.537 | 417/800 = 0.521 | 0.487–0.556 |

- Log vs. fresh seeds: z = 3.2 as recorded, −0.7 rescored. The gap was the bug, not chance and not search depth.
- Whole log (gens 1–44): 399 of 1,760 games went on after ending, 111 changed winner; 0.508 → 0.571.
- Chained Elo of generations 19 / 25 / 34 / 44: +127 / +418 / +74 / +252 recorded, +1,315 / +1,807 / +1,896 / +2,324
  rescored. The decline after generation 25 is gone.
- 80-game checks: 6 of 880 changed. Generation 44 beats 39 in 50/80 (recorded 46), 34 beats 25 in 67/80 (66),
  19 beats 0 in 67/80 (66); the other eight are unchanged.
- Anchored matches: 43 of 1,200 changed, 26 of them in the five pairs among generations 0–12.
- Second run (gens 45–107, with the pass rule): 3 of 2,920 changed. Generation 107 is unchanged at 76/80 against 44,
  77/80 against 51 and 80/80 against 0; generation 51 beats 44 in 55/80 (54). The pass rule keeps games from being passed out
  early, which leaves little to play on for.

GNU Go matches use their own loop, which stops correctly, and are not affected. Neither is self-play.

`play_match` was fixed in commit 92d7cdb. Experiments 01 and 02 used the old version, so to repeat them exactly check out
an earlier commit, or use this experiment's `run.py`, which keeps the old loop.

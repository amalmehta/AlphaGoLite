# Experiment 03 — rescore every match at its true end

**Question.** Until this experiment, `play_match` searched side A's games, then side B's, and only then dropped finished
games. When A's pass ended a game, B still got a turn in it, and a stone there reset the pass count, so the game went on.
Side B could decline an ending; side A could not. How much did that move the measured results?

**Why it matters here.** The training log and the 80-game checks put the *newer* network on side A. The consecutive
replays (experiment 01 and `data/consecutive.json`) and the anchored matches put it on side B. The log and the replays
were therefore skewed in opposite directions, so experiment 01 did not differ from the log by its seeds alone.

**Design.** Replay every recorded match with its original seeds and the original loop. Games are deterministic given the
seed, so each match yields two scores for the *same* games: `raw`, scored as before, and `correct`, scored on the
position where the game first ended. A match counts only if `raw` equals the recorded result.

| Set | Matches | Newer network on side | Recorded in |
|---|---|---|---|
| `log` | generations 1–44 vs. previous, 40 games, 32 sims | A | `data/metrics.json` |
| `fresh32` | 24→44 consecutive, 40 games, 32 sims | B | experiment 01 |
| `cons64` | 24→44 consecutive, 40 games, 64 sims | B | `data/consecutive.json` |
| `anchored` | 30 pairs, 40 games, 64 sims | B | `data/anchored.json` |
| `strength` | 11 checks, 80 games, 64 sims | A | `data/strength.json` |
| `strength_v2` | generations 51 and 107, 80 games, 64–160 sims | A | `runs/v2/strength.json` |
| `log_v2` | generations 45–107 vs. previous, 40 games, 32 sims | A | `runs/v2/metrics.json` |

**What would change the conclusion.**
- Corrected log ≈ corrected replays → the scoring bug, not search depth or chance, explains the gap.
- The gap survives in the corrected scores → the log was a low draw, and the bug is a side issue.
- Anything in between → report both parts with their sizes.

Self-play is unaffected: its loop drops a game as soon as it ends.

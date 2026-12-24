"""Fig. 4: per-generation improvement over the same generations measured four ways, as recorded and
after rescoring every game where it first ended. Newer generation's win rate over one generation
step, with 95% Wilson intervals."""
import common as c
import figure_style as fs

cons, fresh = c.anchored("consecutive"), c.anchored("replay32")
first, last = min(r["a"] for r in cons), max(r["b"] for r in cons)
late = [r for r in c.anchored() if r["b"] - r["a"] == 4 and r["a"] >= first]
fix = c.rescored_log()
log = [g for g in c.generations() if g["gen"] > first]
newer = lambda rs, key: sum(r["games"] - r[key] for r in rs)
games = lambda rs: sum(r["games"] for r in rs)

# (label, recorded wins of the newer side, rescored wins, games, generations apart)
rows = [
    ("Training log\n(32 sims, newer = A)", sum(round(g["winrate_vs_prev"] * 40) for g in log),
     sum(fix[g["gen"]] for g in log), 40 * len(log), 1),
    ("Fresh seeds\n(32 sims, newer = B)", newer(fresh, "recorded_a"), newer(fresh, "wins_a"), games(fresh), 1),
    ("More search\n(64 sims, newer = B)", newer(cons, "recorded_a"), newer(cons, "wins_a"), games(cons), 1),
    ("Pairs 4 apart, per gen.\n(64 sims, newer = B)", newer(late, "recorded_a"), newer(late, "wins_a"), games(late), 4),
]

fig, ax = fs.figure(c.VENUE, width="column", aspect=0.62)
for i, (_, recorded, rescored, n, k) in enumerate(rows):
    for w, dy, color, marker, face, label in ((recorded, -0.16, fs.PALETTE[0], "o", "white", "as recorded"),
                                              (rescored, 0.16, fs.PALETTE[2], "o", None, "rescored")):
        y = 100 * c.to_step(w / n, k)
        lo, hi = (100 * c.to_step(v, k) for v in c.wilson(w, n))
        ax.errorbar(y, i + dy, xerr=[[y - lo], [hi - y]], color=color, marker=marker, capsize=2, ls="none",
                    markerfacecolor=face or color, label=label if i == 0 else None)
ax.axvline(50, color="0.6", lw=0.6, ls="--")
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows])
ax.set_ylim(len(rows) - 0.5, -0.95)
ax.legend(loc="upper right", ncols=2, fontsize=6.5, frameon=False, borderaxespad=0.1)
ax.set_xlabel("Newer network's win % per generation")
fs.save(fig, c.VENUE_DIR / "figures/step_gain.pdf")

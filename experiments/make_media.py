"""Infographic + animation for stc-formal, drawn from results/exhaustive_3x3.csv."""
import os, sys, csv, re, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from media_kit import *
FIG = os.path.join(HERE, "..", "figures"); RES = os.path.join(HERE, "..", "results")
R = list(csv.DictReader(open(os.path.join(RES, "exhaustive_3x3.csv"))))
cell = {(r["sensing"] == "True", r["pattern"]): (int(r["instances"]), int(r["collisions"])) for r in R}
total = sum(int(r["instances"]) for r in R); zero = sum(1 for r in R if int(r["collisions"]) == 0 and r["pattern"] != "none")
both2, one2 = cell[(True, "both_k2")][1], cell[(True, "0to1_k2")][1]


def info():
    infographic(os.path.join(FIG, "infographic.png"), kicker="stc-formal  |  verification",
        title="A thousand successful simulation runs say nothing about the one case you did not try",
        story="Testing a lift by riding it ten times does not prove the cable is safe. Formal checking asks a harder question: try every combination of failures in a small world, and show me the exact one that breaks it. "
              "Here, two agents negotiate corridors while chosen radio messages are blacked out, and the search enumerates every pattern.",
        steps=[("Shrink the world", "A 3x3 grid with two agents keeps the number of cases small enough to try all of them."),
               ("Black out messages on purpose", "Drops are scripted: one direction or both, for 1 to 6 steps, at every possible start."),
               ("Keep the counter-examples", "Every collision comes with the exact trace that caused it, to replay and study.")],
        stats=[(f"{total:,}", "scenarios checked exhaustively, not sampled"),
               (f"{one2} vs {both2}", "collisions for a one-way blackout vs a two-way blackout of the same length; the gap is not yet explained"),
               (f"{zero}", "blackout patterns (of those tested) with no collision at all, e.g. every 1-step blackout")],
        caveat="Only two agents on a 3x3 grid, and blackouts only up to six steps. It is a bounded exhaustive search, not a proof for larger fleets, and no SMT solver or model checker is used yet.",
        accent="coral", repo="github.com/olamida/stc-formal")


def anim():
    types = [("both", "both directions"), ("0to1", "agent 0 to 1 only"), ("1to0", "agent 1 to 0 only")]; ks = range(1, 7)
    fig, _, _ = stage(10.4, 5.6, "Try every blackout, find the ones that break it", "Animated from results/exhaustive_3x3.csv: green = no collision in any of 4,104 instances")
    axs = [fig.add_axes([0.17, 0.22, 0.30, 0.50]), fig.add_axes([0.66, 0.22, 0.30, 0.50])]
    patches = {}
    for ax, sens in zip(axs, (True, False)):
        ax.set_xlim(0, 6); ax.set_ylim(0, 3); ax.invert_yaxis(); ax.set_xticks([x + 0.5 for x in range(6)]); ax.set_xticklabels([f"{k}" for k in ks]); ax.set_yticks([y + 0.5 for y in range(3)]); ax.set_yticklabels([t[1] for t in types], fontsize=9)
        ax.set_xlabel("blackout length (steps)"); ax.set_title("with sensing" if sens else "without sensing", loc="left", fontsize=11)
        for s in ax.spines.values(): s.set_visible(False)
        ax.tick_params(length=0)
        for y, (tk, _) in enumerate(types):
            for x, k in enumerate(ks):
                key = (sens, f"{tk}_k{k}")
                if key not in cell: continue
                r = Rectangle((x + 0.06, y + 0.06), 0.88, 0.88, fc="#ece7db", ec="none"); ax.add_patch(r)
                t = ax.text(x + 0.5, y + 0.5, "", ha="center", va="center", fontsize=10, fontweight="bold", color="white")
                patches[key] = (r, t, x)
    cnt = fig.text(0.965, 0.915, "", ha="right", fontsize=15, fontweight="bold", color=INK); ct = caption(fig, "")
    order = sorted(patches, key=lambda kk: (patches[kk][2], kk[1]))
    n = 66
    def upd(i):
        done = min(int(i / 52 * len(order)), len(order)); seen = 0; coll = 0
        for j, key in enumerate(order):
            r, t, _ = patches[key]
            if j < done:
                inst, c = cell[key]; seen += inst; coll += c
                r.set_facecolor(ACC["coral"] if c else ACC["green"]); t.set_text(str(c) if c else "0")
            else:
                r.set_facecolor("#ece7db"); t.set_text("")
        cnt.set_text(f"{seen:,} scenarios checked")
        ct.set_text("Short blackouts are always safe." if done < 6 else "Longer blackouts find collisions, each with its own trace." if done < len(order) else f"{coll:,} collisions found, all with counter-example traces.")
    print("gif", render_gif(fig, upd, n, os.path.join(FIG, "anim_exhaustive.gif"), fps=12, colors=48, hold_last=16))
if __name__ == "__main__": info(); anim()

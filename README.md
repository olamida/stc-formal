# stc-formal

![ci](https://github.com/olamida/stc-formal/actions/workflows/ci.yml/badge.svg)

Formal-methods companion to [`stc-corridors`](../stc-corridors): **how safe is the
decentralized corridor protocol, exactly, and where does it break?** Simulation
only, no hardware, fully reproducible.

`stc-corridors` showed *that* the protocol works under lossy comms. This project
asks *why*, *by how much*, and *what is the smallest failure that breaks it*.

![results](figures/fig_formal.png)

## At a glance

![Infographic summarising the stc-formal results](figures/infographic.png)

![Animation: Animated from results/exhaustive_3x3.csv: exhaustive blackout scenarios.](figures/anim_exhaustive.gif)

*Animated from results/exhaustive_3x3.csv: exhaustive blackout scenarios. Regenerate with `python experiments/make_media.py`.*

## Research context

**Problem.** A simulation success rate is not a safety argument. For safety-relevant autonomy (drone corridors, autonomous vehicles) a team needs to state *exactly* which communication faults break a protocol, and needs runtime monitors that judge a trace independently of what the agents believe. **Decision it informs:** how much message loss the corridor protocol can be certified against, and which failure patterns a safety layer must still cover.

**Published methods this repository implements or compares.**
* **Signal Temporal Logic** (Maler & Nickovic 2004): a deliberately tiny fragment (`Always`, `Eventually`, quantitative robustness) is implemented as a trace monitor.
* **Exhaustive bounded enumeration** of all two-agent 3x3 instances under scripted blackouts (a finite check, not a proof).
* A **closed-form loss model** compared against Monte Carlo; **control barrier functions** (Ames et al. 2019) are the proposed next safety layer, not implemented.

**Industry tools this maps to (next steps, not used here).** STL monitoring and falsification tools (RTAMT, S-TaLiRo, Breach), protocol model checkers (UPPAAL, nuXmv, TLA+), and property-based testing (Hypothesis). They are the industrial/academic counterparts of the hand-rolled pieces here; none is used.

**Open research questions.**
* Can the exhaustive search be extended beyond two agents and 3x3 grids (symbolic/SMT encoding)?
* Why does a one-way blackout (0 to 1) cause more collisions with sensing (624) than blacking out both directions (384)? (`results/exhaustive_3x3.csv`; not yet explained.)
* Can the loss model be generalised beyond one crossing geometry and combined with a control-barrier safety filter?


## What is in here

| Piece | File | What it does |
|---|---|---|
| Runtime monitor | `src/stcformal/monitor.py` | Small STL-style fragment (`Always`, `Eventually`, quantitative robustness) evaluated on recorded traces; independent re-derivation of the simulator's collision count (vertex + swap). |
| Loss model | `src/stcformal/loss_model.py` | Closed-form missed-conflict estimate `p^min(L+a, H)` compared with Monte Carlo. |
| Counterexample search | `src/stcformal/search.py` | Exhaustive enumeration of all 4104 two-agent 3x3 instances under scripted (deterministic) message blackouts. |
| Planner oracle | `src/stcformal/planner_check.py` | Time-expanded BFS used to test that the space-time A* returns the earliest arrival. |
| Tests | `tests/test_formal.py` | 65 tests (incl. 60 randomized planner-vs-BFS cases). |

## Results (all numbers from `results/*.csv`)

**1. Lossless safety, exhaustively.** For all 4104 two-agent 3x3 instances, with
and without adjacent-cell sensing, the protocol completes with 0 collisions.
(Two agents, 3x3, lossless only; this is a finite check, not a general proof.)

**2. How little loss breaks it.** Scripted blackouts of the *first k broadcast
ticks*: k = 1 is always safe; **k = 2 already causes collisions** (384/4104
instances with sensing, 624/4104 without, both directions blacked out). Only
the direction high-priority -> low-priority matters: blacking out the reverse
direction caused 0 collisions. Sensing helps but cannot fix everything: a
representative failure is two agents entering the same *free* cell in the same tick (sensing only
sees cells that are already occupied).

**3. A one-line model of the loss curve.** Two agents crossing on an open grid,
sensing off, 3000 runs per cell. Missed-conflict probability follows
`p ** min(L + a, H)`: the number of broadcasts that carry the conflict is capped by the horizon `H`, and
`a = 1` with announce-then-act (the forced first wait delays the conflict one tick).
Honest history: my first model had `a = 0` and was off by exactly one factor of `p`;
I corrected it after seeing the data, so those 15 points are *in-sample*. The
correction was then tested out of sample by turning announce-then-act off (prediction `a = 0`):
**3 of 4 new points fall inside the 95% Wilson interval**, the fourth (L=5, H=3, p=0.7:
measured 0.324 vs predicted 0.343) is marginally outside. Overall 18 of 19 points are inside.
This is a model of *one* geometry, not a general theorem.

## Limitations
* Two-agent instances only for the exhaustive search; the loss model is for one crossing geometry.
* Blackouts are indexed by message-draw count, which equals ticks only while both agents are active.
* The STL fragment is deliberately tiny (no nesting, no until); it is a monitor, not a model checker.
* **Unexplained result:** with sensing on, blacking out only the high-to-low direction (`0to1_k2`: 624 collisions) causes *more* collisions than blacking out both directions (`both_k2`: 384). I have not found the mechanism; both rows are in `results/exhaustive_3x3.csv`.

## Reproduce
```bash
pip install numpy matplotlib pytest
# needs ../stc-corridors next to this folder (or `pip install -e` it)
PYTHONPATH=src python -m pytest -q tests          # 65 passed
python experiments/run_formal.py 3000              # ~30 s, writes results/*.csv
python experiments/make_figures.py
```
MIT licensed.

## References

1. Maler, O. and Nickovic, D. (2004). Monitoring temporal properties of continuous signals. *FORMATS/FTRTFT 2004*, LNCS 3253. doi:10.1007/978-3-540-30206-3_12
2. Ames, A. D., Coogan, S., Egerstedt, M., Notomista, G., Sreenath, K. and Tabuada, P. (2019). Control barrier functions: theory and applications. *European Control Conference (ECC) 2019*. arXiv:1903.11199

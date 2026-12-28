# Economy and living world

Objective: finish the roadmap rebalance, make starter quests affordable, and make estate administration manageable.
Branch: `feat/economy-and-living-world`. Delivery: `ask-on-risk`; the user pushes. Checks: `py -3 source/build_dev_module.py` (differential build) plus in-game tests by the user.

## Specs

- **S1** Lower the noble level 25+ wage surcharge from x1.9 to x1.25; everyone else keeps the current surcharge. (User: "dale", answering that exact proposal.)
- **S2** "con esto tambien has los otros cambios que se propusieron al mod": roadmap items A.2 workshops, A.3 trade margins, A.4 prisoners and ransom, B.1 autocalc, B.2 reinforcement waves, B.3 lord armies.
- **S3** "quiero que pongas misiones mas realistas que pongan los alcaldes porque supuestamente siendo misiones del inicio lo mandan a comprar vacas u otras cosas que para el inicio con solo 100 danares no alcanza"
- **S4** "la idea es volver mas vivo el mundo y que se pueda hacer mas formas de crecer"
- **S5** "que la administracion tenga mas sentido porque cuando uno tiene muchos edificios funcionando empieza a peder plata por mala administracion y no hay una forma clara de solucionar eso"
- **S6** (enabler) Only records whose source changed reach the installed module; every other record stays byte-identical to the original mod.

## Tasks

- [x] T1 (S6) Differential build tool. Inline. Commit 6350b94.
- [x] T2 (S1) Noble wage surcharge. Inline. Commit 84ef4a8.
- [x] T3 (S3, S4) Starter quests from village elders and mayors. Inline. Commit 84ef4a8.
- [x] T4 (S5) Estate administration. Inline. Commit 84ef4a8.
- [x] T5 (S2) A.2 workshops, A.3 trade margins, A.4 ransom. Inline. Commit 84ef4a8.
- [x] T6 (S2) B.1 autocalc, B.2 reinforcement waves, B.3 lord armies. Inline. Commit 84ef4a8.

## Log

- L1 (2026-12-28, user, verbatim): "dale y con esto tambien has los otros cambios que se propusieron al mod / ademas quiero que pongas misiones mas realistas que pongan los alcaldes porque supuestamente siendo misiones del inicio lo mandan a comprar vacas u otras cosas que para el inicio con solo 100 danares no alcanza / la idea es volver mas vivo el mundo y que se pueda hacer mas formas de crecer / asi como que la administracion tenga mas sentido porque cuando uno tiene muchos edificios funcionando empieza a peder plata por mala administracion y no hay una forma clara de solucionar eso"
- L2 The roadmap claim that `test_build` compiles correctly is wrong: the decompiler shifted the names of operations 713, 714 and 716 and dropped animation names (`anim_`), so untouched scripts compile to different opcodes or `-1`.
- L3 In-game (user): wages match the prediction with a 15% leadership discount; the village crash is gone after lowering texture memory.
- L4 Checks: differential build passes with no new compiler problems; the installed module differs from the original only in the edited records and Spanish translations. A script simulation gives (leadership 3) spearman 10, tennant 19, sea raider 49, knight 246; the 49 matches the game. With 100 denars, elders offered only the two starter errands in 400 draws.
- L5 Pending: every feature needs an in-game test by the user. `camp_test_army` must be removed before a release. Other battle templates (ambush, village raid, sieges) keep their original waves.

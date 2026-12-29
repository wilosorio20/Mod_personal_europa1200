# House and lineage

Objective: give a commoner a viable path to marriage, lineage and land without conquest; fix the mixed guildmaster dialogs.
Branch: `feat/economy-and-living-world`. Delivery: `ask-on-risk`; the user pushes. Checks: `py -3 source/build_dev_module.py`, script simulation, in-game tests by the user.

## Specs

- **S1** "me estaban hablando de un trabajo de llevar un ganado al momento siguiente me dice que lleva una plata a los bandidos o sino muere la damisela ademas no indican la sona sino que ponen un punto"
- **S2** "necesito que haya mas profundidad que el casarse si tenga mas sentido y sea viable porque un campesino tiene una pared practicamente para hacer linaje y toca conquistar todo por la fuerza"
- **S3** "podemos darle mas profundidad al juego y varias formas de jugar"

Design assumptions (not requested literally): social standing replaces raw renown at the marriage and vassalage gates; children age one year every 15 days.

## Tasks

- [x] T1 (S1) Realign the shifted Spanish dialogs. Inline.
- [x] T2 (S2, S3) Social standing, patronage, farms, citizenship, town house, village lordship purchase. Inline.
- [x] T3 (S2) Local marriage, children, coming of age, marriages of children; noble marriage gates use standing. Inline.

## Log

- L1 (2026-12-28, user, verbatim): "bueno los trabajos de grangero y mercader esta cheveres sirven, encontre un bug me estaban hablando de un trabajo de llevar un ganado al momento siguiente me dice que lleva una plata a los bandidos o sino muere la damisela ademas no indican la sona sino que ponen un punto, aunque bueno cuando miro la mision si sale la ciudad / bueno igual eso que te conte fue algo leve he estado probando y lo demas esta bien el tema de los administradores me gusta da mas claridad / ahora necesito que haya mas profundidad que el casarse si tenga mas sentido y sea viable porque un campesino tiene una pared practicamente para hacer linaje y toca conquistar todo por la fuerza y pues yo creo que podemos darle mas profundidad al juego y varias formas de jugar"
- L2 Cause of S1: the Spanish file of the original mod is shifted against the English lines for `merchant_quest_requested`, `start:close_window`, `start:lord_start` and `lord_start:lord_talk`.
- L3 Checks: differential build passes with no new compiler problems; installed files equal the staged build. Simulation: a peasant starts at standing 10 and is refused; one with 40 renown, friends, two workshops, three farms and a town house reaches 230 and is accepted by vassal-only lords of every tested type. Over 1000 days each kind of spouse gives 5 children, at least 120 days apart, coming of age 270 days after birth.
- L4 Assumptions chosen without asking: a local marriage closes the courtship of nobles for the player, but not for the children; noble dowry and dower are halved and capped at 8000.
- L5 Pending: no menu or dialog has been seen in game yet. There is no playable succession: the player never dies or hands over the house.
- L6 (2026-12-29, user, verbatim): "si agrega esa opcion para mirar el tema de la familia"
- L7 Added the menu `test_family` (camp and soldier menu): a birth now, children grow 6 years, link to the house. Births now go through `script_house_add_child`. Fixed the birth wait: a wedding before day 61 waited up to 120 days instead of 60. Simulated: first birth 59 days or more after weddings on days 3, 30, 60 and 200; children come of age after three uses. Installed; not seen in game yet. Remove `test_family`, both `*_test_family` options and `script_test_grow_children` before a release.

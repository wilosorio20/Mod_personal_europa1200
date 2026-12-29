# Merchant career, caravans and guild

Objective: make trade a full way of life: caravans, a merchant career, lands that produce goods, a guild, power and rivals, and the family in the business.
Branch: `feat/economy-and-living-world`. Delivery: `ask-on-risk`; the user pushes. Checks: `py -3 source/build_dev_module.py`, script simulation, in-game tests by the user.

## Specs

- **S1** "me gustaria ver si me puede dedicar como mercader"
- **S2** "si se puede formar gremios de mercaderes para darle mas profundidad a las tierras que se compran"
- **S3** "si arracan por eso pero haslo todo cuando este hecho lo pones en dev yo reviso": all six points of the accepted proposal: 1 caravans, 2 merchant career, 3 own guild, 4 lands with a specialty, 5 power and rivals (loans to lords, monopoly, rival guild), 6 family inside the business.

Design assumptions (not requested literally): all prices, thresholds and chances below are chosen by the developer.

## Tasks

- [x] T1 (S1, S3.1) Caravans. Inline.
- [x] T2 (S1, S3.2) Merchant career. Inline.
- [x] T3 (S2, S3.4) Lands with a specialty. Inline.
- [x] T4 (S2, S3.3) Guild, branches. Inline.
- [x] T5 (S3.5) Loans, monopoly, rival guild. Inline.
- [x] T6 (S3.6) Children as branch managers, alliance by marriage. Inline.

## Log

- L1 (2026-12-29, user, verbatim): "bueno y ayudame con ideas todos los cambios que se han hecho los veo bien me gustaria ver si me puede dedicar como mercader y si se puede formar gremios de mercaderes para darle mas profundidad a las tierras que se compran" / "si arracan por eso pero haslo todo cuando este hecho lo pones en dev yo reviso"
- L2 State lives in the slots of the unused quest `qst_blank_quest_25`; never reuse that quest. No new global variables.
- L3 Real prices read from a save (91 towns): the best spread between neighbours has a median of 800 points over a purchase price of 820, so caravans only keep a share of the spread and every sale moves the price.
- L4 A caravan closes its deal on departure and moves the prices of both towns at once; otherwise several caravans took the same route and higher ranks lost money in the simulation.
- L5 Evidence: build exit 0; simulated scripts and menus with the prices of a save, no failures. Average weekly result per home town over 12 weeks, without / with random attacks: peddler 98 / 8, merchant 425 / 183, master 1953 / 504, consul 2195 / 1063. The attack rate is an assumption. Not tested in game.
- L6 Wedding menus: the first birth no longer waits up to 120 days for weddings before day 61 (leftover of 9fc63bb).
- L7 Test options `test_family_trade` and `test_family_week` must be removed before a release.
- L8 Risk: item 6 (no automated test in the repository covers these scripts; the simulator is a scratch file).
- L9 (2026-12-29, user, verbatim): "has la revision que sugiere la IA" / "si corrige las fallas". Native review of d814327 approved with four advisory findings, all fixed: R4-001 caravans sold away from the market, R3-002 stores survived a raid or the loss of the land until the weekly check, R3-001 reputation by selling and buying back, R3-003 no repeatable test.
- L10 The simulator lives in `tests/trade_sim` (`py -2.7 tests/trade_sim/test_trade.py`). RED: 6 of 12 checks failed before the fixes; GREEN: 12 of 12. Build exit 0 and installed in Dev. Not tested in game. Income depends a lot on the home town, so averages of five towns move between samples.
- L11 Risk: none (only the trade scripts and their hooks in buying and selling goods, covered by the new checks).

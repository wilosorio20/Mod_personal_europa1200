# Service in a lord's army

Objective: give depth to serving a lord as a soldier, and make the test button raise what is needed to test the family system.
Branch: `feat/economy-and-living-world`. Delivery: `ask-on-risk`; the user pushes. Checks: `py -3 source/build_dev_module.py`, script simulation, in-game tests by the user.

## Specs

- **S1** "tambien existe la opcion de servirle a un señor me gustaria que dieras mas profundidad con lo que se puede hacer ahi"
- **S2** "existe un boton que me da muchas tropas y oro has tambien que me de los niveles del personaje al maximo y a las aldeas, castillos cercanos suba la confianza al maximo para probar lo de la familia"

Design assumptions (not requested literally): merit and esteem as the two currencies of service; three offices; knighthood adds 50 social standing; "nearby" means 30 map units (about 17 places); a castle has no opinion of its own that matters, so its lord is raised too.

## Tasks

- [x] T1 (S1) Duties, missions, offices, camp events, battle merit, rewards and discharge pay. Inline.
- [x] T2 (S2) Test button: level 60, attributes 63, skills 10, proficiencies 500, relations at the maximum. Inline.

## Log

- L1 (2026-12-29, user, verbatim): "mira necesito que hagas unos ajustes primero, tambien existe la opcion de servirle a un señor me gustaria que dieras mas profundidad con lo que se puede hacer ahi / sobre lo otro existe un boton que me da muchas tropas y oro has tambien que me de los niveles del personaje al maximo y a las aldeas, castillos cercanos suba la confianza al maximo para probar lo de la familia"
- L2 State lives in slots 101-113 of the unused quest `qst_blank_quest_26`; never reuse that quest.
- L3 Notification menus are dropped while `$g_infinite_camping` is 1, which is always the case in service. Camp events jump to their menu directly, a birth is also announced as a message, and leaving service now clears the flag.
- L4 Checks: differential build passes with no new compiler problems; simulation of the new scripts covers every event choice, battle merit, discharge, mission odds and the test button.
- L5 Pending: nothing seen in game yet. `camp_test_army` and `script_test_max_player` must be removed before a release.
- L6 (2026-12-29, user, verbatim): "cada rato sale el error de pie soldar map / estoy probando lo de la vida es en ejecito de un señor mientras espero que pasen los 60 dias"
- L7 `pic_soldier_world_map`, `pic_soldier_rebel` and `pic_soldier_desert` are declared in `module_meshes.py` but exist in no loaded picture BRF. The 14 menu backgrounds that used them now use `pic_camp`, `pic_mb_warrior_1` and `pic_deserters`. The stray daily debug message "called" was removed. Built and installed; in-game confirmation pending. The user has seen duties and the service record working in game.
- L8 (2026-12-29, user, verbatim): "mira salio estos errores durante la partida / y si subelo a la rama por eso es la idea de utilzar git" (screenshot: SCRIPT ERROR, Invalid Party ID: 3, at battle_political_consequences).
- L9 Cause: party 3 is `p_temp_party_2`. The saves of 2026-12-29 15:46 and later no longer contain it; the 12:10 save does. The only code that puts it in a battle is the original "revolt and release the prisoners" option, which attached it to the player; the engine most likely destroyed it there (inferred, not observed). Fix: scripts, menus and dialogs use the unused `p_temp_casualties_3`, and a revolt uses its own party, resolved by `script_check_released_prisoners`. Existing saves are repaired by this too.
- L10 The build ordered new globals by source scan, so a new one could shift the values of saved games. `source/new_globals.txt` now fixes the order and the build refuses undeclared names.

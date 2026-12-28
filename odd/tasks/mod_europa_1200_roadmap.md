# Hoja de Ruta y Estado de Modding: Europa 1200 (Warband)

## 1. Estado del Entorno de Trabajo
- **Copia de seguridad del mod original:** `backup\Europe 1200 - original` (2330 archivos, 1.81 GB íntegros).
- **Código fuente descompilado:** Ubicado en `source\`.
- **Pipeline de compilación:** Configurado y verificado con Python 2.7 (`py -2.7`) y `build_module.bat`.
- **Ajustes y parches de compatibilidad aplicados al descompilador:**
  - `source\header_skills.py`: Ampliado para admitir niveles de habilidad hasta 15 (`knows_*_1` a `knows_*_15`).
  - `source\header_common.py`: Registros de posición extendidos agregados (`pos64` a `pos127`).
  - `source\header_scene_props.py`: Añadida bandera `sokf_weapon_knock_back_collision = 0x10000000`.
  - `source\header_operations.py`: Añadido alias de compatibilidad `mission_cam_animate_to_position_and_aparture`.
  - `source\ID_animations.py`: Añadido identificador de respaldo `anim_ = 0`.
  - `source\module_parties.py`: Corregido prefijo duplicado del descompilador `trp_trp_` -> `trp_`.
  - `source\module_mission_templates.py`: Corregida referencia de `itm_throwing_daggers` a `itm_practice_throwing_daggers`.
  - `source\module_presentations.py` y `source\module_dialogs.py`: Importaciones de headers faltantes agregadas.
  - `source\module_postfx.py`: Añadido módulo base.
- **Salida de prueba:** la compilación completa (`build_module.bat`) termina sin frenar, pero altera registros que nadie editó; NO instalar `test_build\`. Usar `py -3 source/build_dev_module.py --install <carpeta del módulo>`, que solo lleva al mod los registros modificados.
- **Control de versiones:** Repo git con remoto `origin` = `https://github.com/wilosorio20/Mod_personal_europa1200.git` (rama `main`). El `.gitignore` excluye `backup/`, el mod original, Scrubbed Module System, `decomp-master/`, `tools/`, `test_build/`, `.venv/`, `*.msi`, `*.exe`. Solo se versionan `source/` y `odd/`.
- **Notas de compilación:**
  - Python 2.7 (`C:\Python27`) no arranca dentro del sandbox del agente (error de reubicación de DLL); compilar fuera del sandbox.
  - Ejecutar desde `source\`: `echo x | cmd /c build_module.bat` (el `.bat` termina con `pause`).
  - La salida muestra avisos heredados del código descompilado (`ERROR: Usage of unassigned local variable`, `ImportError: module_variables` / `module_info_pages`); no bloquean la generación de los `.txt`.

## Estado de la Sesión (2026-10-13)
- Último commit: `f4b4f23 feat(economy): add tier surcharge to regular troop wages` (sin push; el push lo hace el usuario).
- **Pendiente:** probar A.1 en partida: copiar los `.txt` de `test_build\` a la carpeta del mod en `Modules\` (con backup previo) y revisar el salario semanal con un ejército veterano.
- **Siguiente tarea propuesta:** A.2 Empresas y Talleres Urbanos.

---

## 2. Temas Identificados para la Próxima Sesión

### A. Rebalanceo Económico
> Implementado en `feat/economy-and-living-world`; ver `economy_and_living_world.md`. Pendiente: prueba en partida.
1. **[HECHO] Mantenimiento y Salarios de Tropas (`game_get_troop_wage` en `module_scripts.py`):**
   - Recargo por tier según nivel (solo tropas regulares, no héroes), aplicado antes del descuento por liderazgo:
     - Nivel < 18: sin cambio (levas y milicias).
     - Nivel 18–24: ×1.25.
     - Nivel ≥ 25: ×1.9 (nobles: ×1.25, porque el mod ya les cobra ×3.5).
   - Calibración: 150 tropas montadas de nivel 30 ≈ 20.250/semana (antes ≈ 10.650), contra ~20.000/semana de ingreso medio a las 8 h de juego.
   - Probado en partida. La calibración anterior no contaba el ×3.5 de los nobles.
2. **Empresas y Talleres Urbanos (`script_process_weekly_enterprise_investments` y `simple_triggers.py`):**
   - Introducir costos operativos fijos o penalizaciones si la ciudad está bajo asedio o con baja prosperidad.
   - Evitar ingresos pasivos infinitos que rompan la economía en el mediano plazo.
3. **Márgenes de Comercio y Rutas (`calculate_price_factor` y precios base de bienes):**
   - Ajustar márgenes para que el comercio requiera mayor inversión y riesgo en lugar de ganancias garantizadas del 300%.
4. **Venta de Prisioneros / Rescates:**
   - Balancear el pago por captura de nobles y tropas de alto nivel con intermediarios de rescate.

### B. IA y Combate / Autocalculado
> Implementado en `feat/economy-and-living-world`; ver `economy_and_living_world.md`. Pendiente: prueba en partida.
1. **Tamaño de Grupos y Autocalculado (`game_event_simulate_battle`):**
   - Ajustar el cálculo de bajas automáticas y ponderación de ventaja numérica vs calidad de tropa.
2. **Refuerzos y Oleadas en Batalla (`module_mission_templates.py`):**
   - Revisar disparadores de oleadas de refuerzo para que los ejércitos grandes no alimenten al jugador en grupos dispersos y fáciles de eliminar.
3. **Composición de Ejércitos de Lords (`module_party_templates.py` y scripts de reclutamiento de IA):**
   - Mejorar las plantillas de reclutamiento para que los señores feudales retengan más tropas de calidad y lancen formaciones más compactas.

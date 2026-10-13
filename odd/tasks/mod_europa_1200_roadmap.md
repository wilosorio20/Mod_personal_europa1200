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
- **Salida de prueba:** Verificada en `test_build\` con todos los `.txt` compilando correctamente.

---

## 2. Temas Identificados para la Próxima Sesión

### A. Rebalanceo Económico
1. **Mantenimiento y Salarios de Tropas (`game_get_troop_wage` en `module_scripts.py`):**
   - Escalar de forma exponencial el salario de tropas Tier 4, Tier 5 y unidades de caballería/élite.
   - Forzar que un ejército de 150 veteranos de élite requiera un gasto financiero masivo para incentivar el uso de tropas de levas y milicias.
2. **Empresas y Talleres Urbanos (`script_process_weekly_enterprise_investments` y `simple_triggers.py`):**
   - Introducir costos operativos fijos o penalizaciones si la ciudad está bajo asedio o con baja prosperidad.
   - Evitar ingresos pasivos infinitos que rompan la economía en el mediano plazo.
3. **Márgenes de Comercio y Rutas (`calculate_price_factor` y precios base de bienes):**
   - Ajustar márgenes para que el comercio requiera mayor inversión y riesgo en lugar de ganancias garantizadas del 300%.
4. **Venta de Prisioneros / Rescates:**
   - Balancear el pago por captura de nobles y tropas de alto nivel con intermediarios de rescate.

### B. IA y Combate / Autocalculado
1. **Tamaño de Grupos y Autocalculado (`game_event_simulate_battle`):**
   - Ajustar el cálculo de bajas automáticas y ponderación de ventaja numérica vs calidad de tropa.
2. **Refuerzos y Oleadas en Batalla (`module_mission_templates.py`):**
   - Revisar disparadores de oleadas de refuerzo para que los ejércitos grandes no alimenten al jugador en grupos dispersos y fáciles de eliminar.
3. **Composición de Ejércitos de Lords (`module_party_templates.py` y scripts de reclutamiento de IA):**
   - Mejorar las plantillas de reclutamiento para que los señores feudales retengan más tropas de calidad y lancen formaciones más compactas.

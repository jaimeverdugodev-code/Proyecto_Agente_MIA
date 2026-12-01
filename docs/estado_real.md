# Estado real del proyecto

Fecha de verificaciÃ³n: 2026-12-01 (entorno local).

## Verificado
- Dependencias instaladas desde `requirements.txt`.
- `pytest -q`: **20 passed in 1.19s**.
- `python scripts/smoke_test.py`: OK, traza `traces/20261201T152754Z_smoke_test.json`.
- `python scripts/run_task_a.py`: traza `traces/demo/20261201T152729Z_task_a_comparador.json`.
- `python scripts/run_task_b.py`: traza `traces/demo/20261201T152730Z_task_b_personas.json`.
- `python scripts/run_task_c.py`: traza `traces/demo/20261201T152730Z_task_c_recomendacion_checkpoint.json`.
- App Flask/HTML smoke test: `HTTP 200` en `/` (Flask test client).

## No realizado / requiere humano
- No se ha desplegado pÃºblicamente la app.
- No se ha enviado a Devpost.
- No se han tomado capturas UI finales (carpeta `docs/capturas/` con README placeholder).
- Campos personales/institucionales y contribuciones individuales deben completarse por el equipo.


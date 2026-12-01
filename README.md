# Pricing War-Gamer â€” AI Pricing Simulator for Founders

AplicaciÃ³n gratuita (presupuesto 0 â‚¬) para el reto **AI Agents for Founders Challenge (HETIC)**. Ayuda a fundadores a comparar estrategias de pricing mediante cÃ¡lculos deterministas, simulaciÃ³n hipotÃ©tica de Buyer Personas, recomendaciÃ³n explicada y un **Human Checkpoint** obligatorio antes de la decisiÃ³n final.

## Problema
Los emprendedores suelen definir precios con poca informaciÃ³n, sin comparar modelos ni estimar el impacto econÃ³mico y de percepciÃ³n del cliente. Esto genera incertidumbre, riesgo de margen negativo y pÃ©rdida de tiempo.

## Funcionalidades
- **Tarea 1 â€” Comparador de modelos de pricing:** compara SuscripciÃ³n fija, Pago por uso y Freemium con cÃ¡lculos deterministas en Python.
- **Tarea 2 â€” Simulador de Buyer Personas:** simula 3 perfiles (sensible al precio, profesional/enterprise, early adopter) con IA gratuita o fallback local.
- **Tarea 3 â€” RecomendaciÃ³n y decisiÃ³n estratÃ©gica:** genera recomendaciÃ³n explicada, riesgos, supuestos y exige confirmaciÃ³n humana final.
- Dashboard con estado, demo StudyFlow AI, grÃ¡ficos Plotly, informe descargable (Markdown/HTML) y trazas de transparencia.
- Modo **fallback local** funcional sin API key.

## TecnologÃ­as
- Python 3.10+ (probado en Python 3.14)
- Streamlit (UI)
- Pandas / Plotly (tablas y grÃ¡ficos)
- Requests (cliente OpenRouter opcional)
- Pytest (tests)
- python-dotenv (variables de entorno)

## Arquitectura
```text
Usuario -> UI Streamlit -> ValidaciÃ³n de inputs
  -> Motor determinista Python (A/B/C) -> Escenarios/grÃ¡ficos
  -> Capa PLN/Agente (extracciÃ³n, clasificaciÃ³n, NLG, Q&A)
      -> LLM OpenRouter :free (opcional) o fallback local
  -> SimulaciÃ³n Buyer Personas (hipotÃ©tica)
  -> RecomendaciÃ³n + riesgos + supuestos
  -> Human Checkpoint (confirmaciÃ³n explÃ­cita)
  -> Informe + Trazas JSON
```
Detalle en `docs/arquitectura.md`.

## InstalaciÃ³n
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## ConfiguraciÃ³n de modelo gratuito (opcional)
1. Copia `.env.example` a `.env`.
2. Si tienes una clave gratuita de OpenRouter, aÃ±ade `OPENROUTER_API_KEY`.
3. Usa un modelo con sufijo `:free`, por ejemplo `meta-llama/llama-3.3-8b-instruct:free`.
4. Si no hay clave, modelo no `:free` o falla la API, la app usa **fallback local** automÃ¡ticamente.

Variables en `.env.example`:
- `OPENROUTER_API_KEY`
- `OPENROUTER_BASE_URL`
- `OPENROUTER_MODEL`
- `ENABLE_LLM`
- `LLM_TIMEOUT_SECONDS`
- `LLM_MAX_RETRIES`
- `LLM_TEMPERATURE`
- `TRACE_DIR`

## EjecuciÃ³n
```bash
streamlit run app.py
```
PowerShell:
```powershell
.\scripts\run_app.ps1
```

## Modo fallback
La aplicaciÃ³n funciona sin API key. Las simulaciones y recomendaciones se generan con reglas/plantillas locales transparentes. Los cÃ¡lculos financieros siempre son deterministas en Python.

## Ejemplo de demo
Pulsa **"Cargar escenario de demostraciÃ³n"** en la barra lateral. Carga el caso ficticio **StudyFlow AI** desde `data/demo_studyflow.json`.

## Tests
```bash
python -m pytest -q
```
TambiÃ©n: `.\scripts\run_tests.ps1`.

## Pruebas de las tres tareas (rÃºbrica)
```bash
python scripts/run_task_a.py  # Tarea A: comparador
python scripts/run_task_b.py  # Tarea B: buyer personas
python scripts/run_task_c.py  # Tarea C: recomendaciÃ³n + human checkpoint
```
Las trazas reales se guardan en `traces/demo/`.

## CÃ³mo grabar una demo (mÃ¡x. 3 min)
1. Abrir Dashboard y mostrar estado/fallback.
2. Cargar demo StudyFlow AI.
3. Mostrar comparativa de 3 modelos y grÃ¡ficos.
4. Generar Buyer Personas y explicar que son hipotÃ©ticas.
5. Mostrar recomendaciÃ³n, riesgos y Q&A.
6. Confirmar estrategia en Human Checkpoint.
7. Descargar informe y mostrar traza.

## Limitaciones
- Las Buyer Personas son simulaciones hipotÃ©ticas, no investigaciÃ³n real.
- Los resultados dependen de la calidad de los inputs.
- No hay garantÃ­a de rentabilidad ni Ã©xito comercial.
- Modelos gratuitos pueden tener lÃ­mites/rate limits o indisponibilidad.
- El despliegue pÃºblico no se ha realizado en este entorno; se entrega ejecuciÃ³n local lista.

## Human Checkpoint
Antes de aprobar la estrategia final, el usuario debe seleccionar/modificar/rechazar y confirmar explÃ­citamente en la secciÃ³n **Human Checkpoint**. La decisiÃ³n se registra en trazas e informe.

## Uso de IA durante el desarrollo
Se han utilizado herramientas de IA para asistir en el desarrollo. Completar la lista exacta en `docs/documentacion_academica.md` (secciÃ³n de declaraciÃ³n de uso de IA) con las herramientas realmente usadas por el equipo.

## Estructura del proyecto
```text
app.py
src/            # lÃ³gica: cÃ¡lculos, PLN, personas, agente, trazas, reporte
ui/             # layout/estilos Streamlit
data/           # demo StudyFlow AI
tests/          # pytest
scripts/        # ejecuciÃ³n, smoke, tareas A/B/C
docs/           # documentaciÃ³n acadÃ©mica y arquitectura
traces/         # trazas; traces/demo evidencias rÃºbrica
assets/         # recursos
```

## Estado real del proyecto
- AplicaciÃ³n funcional localmente: **sÃ­** (verificado con smoke test Streamlit).
- Tests automatizados: **20 passed** (pytest).
- Trazas reales tareas A/B/C: **generadas** en `traces/demo/`.
- API LLM gratuita: **opcional**; fallback local verificado.
- Despliegue pÃºblico: **no realizado** en este entorno.
- EnvÃ­o a Devpost: **no realizado**. Requiere acciÃ³n manual del equipo.




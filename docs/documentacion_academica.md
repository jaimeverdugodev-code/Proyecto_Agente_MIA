# DocumentaciÃ³n acadÃ©mica â€” Pricing War-Gamer

## 1. Portada

- **Nombre del proyecto:** Pricing War-Gamer
- **SubtÃ­tulo:** AI Pricing Simulator for Founders
- **Reto:** AI Agents for Founders Challenge (HETIC)
- **Asignatura:** [COMPLETAR POR EL EQUIPO]
- **Equipo:** [COMPLETAR POR EL EQUIPO]
- **Integrantes:** [COMPLETAR POR EL EQUIPO]
- **Fecha:** 01/12/2026
- **Repositorio local / entrega:** [COMPLETAR POR EL EQUIPO]

> Nota: los campos personales/institucionales se dejan editables para que el equipo los complete de forma honesta.

## 2. Resumen ejecutivo

Pricing War-Gamer es una aplicaciÃ³n gratuita (presupuesto 0 â‚¬) diseÃ±ada para ayudar a fundadores y startups a comparar estrategias de monetizaciÃ³n. El sistema compara tres modelos de pricing â€”suscripciÃ³n fija, pago por uso y freemiumâ€” mediante cÃ¡lculos econÃ³micos deterministas en Python. AdemÃ¡s, incorpora capacidades de Procesamiento del Lenguaje Natural (PLN) para interpretar la descripciÃ³n del producto, simular la reacciÃ³n hipotÃ©tica de tres Buyer Personas, responder preguntas en lenguaje natural y generar recomendaciones explicadas. Antes de cualquier decisiÃ³n final, la aplicaciÃ³n exige un **Human Checkpoint**: el fundador debe seleccionar, modificar o rechazar la recomendaciÃ³n y confirmar explÃ­citamente la estrategia. La soluciÃ³n funciona en modo local con fallback sin API, cumpliendo la restricciÃ³n de coste cero.

## 3. Problema

Los emprendedores suelen tomar decisiones de pricing con informaciÃ³n incompleta: desconocen el punto de equilibrio, subestiman costes, eligen modelos por intuiciÃ³n o copian a competidores sin validar la percepciÃ³n de valor. Esto consume tiempo, aumenta la incertidumbre y puede llevar a estrategias no rentables o con baja adopciÃ³n. Pricing War-Gamer reduce este trabajo inicial al centralizar datos, cÃ¡lculos, escenarios, simulaciones de percepciÃ³n y una recomendaciÃ³n trazable, manteniendo al fundador como responsable final de la decisiÃ³n.

## 4. Objetivos

### Objetivo principal
Construir un agente de IA funcional y gratuito que ayude a fundadores a comparar estrategias de pricing y tomar decisiones informadas con supervisiÃ³n humana.

### Objetivos especÃ­ficos
- Implementar cÃ¡lculos deterministas para suscripciÃ³n, pago por uso y freemium.
- Simular tres Buyer Personas con perfiles diferenciados.
- Aplicar PLN real para extracciÃ³n, clasificaciÃ³n, anÃ¡lisis contextual, generaciÃ³n e interacciÃ³n conversacional.
- Incluir un Human Checkpoint obligatorio antes de la decisiÃ³n final.
- Proveer trazas, tests y documentaciÃ³n que demuestren el funcionamiento.
- Garantizar presupuesto 0 â‚¬ y modo fallback sin dependencia de API de pago.

## 5. Usuario objetivo

- Fundadores de startups en etapa temprana.
- Emprendedores que evalÃºan modelos de monetizaciÃ³n.
- Equipos de producto que necesitan una primera estimaciÃ³n comparativa de pricing.
- Estudiantes/emprendedores en contextos acadÃ©micos o de incubaciÃ³n.

## 6. DescripciÃ³n funcional

### 6.1 Estrategias de pricing

#### Modelo A â€” SuscripciÃ³n fija
El cliente paga una cuota mensual fija. El sistema calcula ingresos mensuales, costes variables, costes fijos, costes totales, beneficio, margen, punto de equilibrio (clientes/mes), sensibilidad ante cambios de precio, ventajas, inconvenientes y riesgos.

#### Modelo B â€” Pago por uso
El cliente paga por cada uso. El sistema estima usos (usuarios activos Ã— usos medios), calcula ingresos por uso, coste por uso, costes totales, beneficio, margen, punto de equilibrio en usos cuando es calculable, escenarios de sensibilidad por nivel de uso y riesgos asociados.

#### Modelo C â€” Freemium
Existe una capa gratuita y una premium de pago. El sistema estima usuarios gratuitos/pago, tasa de conversiÃ³n, ingresos premium, costes de usuarios gratuitos y de pago, beneficio, margen, punto de equilibrio en usuarios de pago cuando es calculable y escenarios de sensibilidad por conversiÃ³n.

### 6.2 SimulaciÃ³n de Buyer Personas
Se simulan tres perfiles obligatorios:
1. **Cliente sensible al precio:** presupuesto limitado, compara alternativas, valora gratis y relaciÃ³n calidad-precio.
2. **Cliente profesional / Enterprise:** valora fiabilidad, soporte, seguridad, productividad y continuidad.
3. **Early Adopter:** valora innovaciÃ³n, experimentaciÃ³n y acceso temprano.

Cada simulaciÃ³n incluye valor percibido, precio razonable/caro hipotÃ©tico, objeciones, funcionalidades por las que pagarÃ­a, motivos de abandono/no compra, modelo preferido y justificaciÃ³n. Todas las salidas incluyen la etiqueta: *â€œSimulaciÃ³n hipotÃ©tica de Buyer Persona. No representa investigaciÃ³n real de clientes.â€*

## 7. Uso del PLN

El proyecto implementa PLN real con tÃ©cnicas ligeras, transparentes y verificables en el cÃ³digo. No se afirma el uso de tÃ©cnicas no implementadas (por ejemplo, embeddings entrenados, fine-tuning o clasificaciÃ³n ML supervisada externa).

| TÃ©cnica de PLN | ImplementaciÃ³n real | UbicaciÃ³n | Funcionalidad concreta |
|---|---|---|---|
| ComprensiÃ³n semÃ¡ntica / interpretaciÃ³n de texto | ExtracciÃ³n heurÃ­stica de seÃ±ales desde descripciÃ³n, problema, propuesta de valor, caracterÃ­sticas y pÃºblico objetivo | `src/nlp.py` (`extract_text_signals`) | Identifica seÃ±ales de automatizaciÃ³n, seguridad, soporte, analÃ­tica, integraciÃ³n e innovaciÃ³n para contextualizar el anÃ¡lisis |
| ExtracciÃ³n de informaciÃ³n | Reglas por palabras clave y normalizaciÃ³n de campos textuales | `src/nlp.py`, `src/validation.py` | Extrae/estructura informaciÃ³n relevante del input del usuario y la convierte en seÃ±ales utilizables |
| ClasificaciÃ³n semÃ¡ntica | ClasificaciÃ³n heurÃ­stica de ajuste persona-producto y sensibilidad por perfil | `src/nlp.py` (`classify_persona_fit`), `src/personas.py` | Clasifica motivaciones/ajuste de cada Buyer Persona y orienta la preferencia de modelo en fallback |
| AnÃ¡lisis contextual | Mapeo de seÃ±ales del producto con motivaciones de persona y resultados deterministas | `src/personas.py`, `src/agent.py` | Relaciona caracterÃ­sticas/valor con objeciones, disposiciÃ³n hipotÃ©tica y recomendaciÃ³n |
| GeneraciÃ³n de lenguaje natural (NLG) | Plantillas/rules locales y, opcionalmente, LLM gratuito `:free` para enriquecer texto | `src/personas.py`, `src/agent.py`, `src/report.py` | Genera simulaciones de personas, recomendaciones, resumen ejecutivo e informe final |
| InteracciÃ³n conversacional | DetecciÃ³n de intenciÃ³n por patrones y respuesta contextual | `src/nlp.py` (`detect_intent`), `src/agent.py` (`answer_question`), `app.py` | Responde preguntas como â€œÂ¿Por quÃ© recomiendas...?â€, â€œÂ¿QuÃ© pasarÃ­a si...?â€, â€œÂ¿QuÃ© modelo es mÃ¡s arriesgado?â€ |

### Detalle tÃ©cnico honesto
- **LLM opcional:** OpenRouter con modelo configurable acabado en `:free`. Se usa solo si hay API key, el modelo es gratuito y la llamada tiene Ã©xito.
- **Fallback obligatorio:** si no hay API, hay error, timeout o rate limit, el sistema usa reglas/plantillas locales. La app sigue operativa.
- **CÃ¡lculos:** no los genera el LLM; provienen de `src/calculations.py`.

## 8. Utilidad del PLN

El PLN es Ãºtil porque el pricing no es solo un cÃ¡lculo numÃ©rico: tambiÃ©n depende de cÃ³mo se percibe el valor, quÃ© objeciones tiene cada segmento y cÃ³mo se comunica la estrategia.

- **QuÃ© tarea resuelve:** interpreta contexto del producto, simula percepciÃ³n hipotÃ©tica de clientes y explica recomendaciones en lenguaje natural.
- **QuÃ© trabajo automatiza:** sÃ­ntesis de ventajas/riesgos, generaciÃ³n de perfiles de reacciÃ³n, borrador de informe y respuesta a preguntas del fundador.
- **QuÃ© tiempo puede ahorrar:** evita preparar manualmente comparativas iniciales, borradores de anÃ¡lisis y simulaciones cualitativas preliminares.
- **Por quÃ© no basta una calculadora:** una calculadora da nÃºmeros; no interpreta propuesta de valor, objeciones, lenguaje del usuario ni genera recomendaciones explicadas.
- **QuÃ© aporta la simulaciÃ³n de perfiles:** permite anticipar hipÃ³tesis de aceptaciÃ³n/rechazo antes de validar con clientes reales.
- **QuÃ© limitaciones tiene la IA:** puede simplificar, depender de heurÃ­sticas o del modelo disponible, y no sustituye evidencia de mercado.
- **QuÃ© decisiones quedan en manos del fundador:** selecciÃ³n, modificaciÃ³n y confirmaciÃ³n final de la estrategia mediante Human Checkpoint.
- **Por quÃ© no sustituye entrevistas reales:** las personas son hipotÃ©ticas; no representan datos estadÃ­sticos ni feedback real de clientes.

## 9. Arquitectura tÃ©cnica

### Diagrama
El diagrama fuente estÃ¡ en `docs/arquitectura.md` (Mermaid). Resumen del flujo:

```mermaid
flowchart LR
    U[Usuario] --> UI[Flask + HTML/CSS/JS UI]
    UI --> IN[Inputs/ValidaciÃ³n]
    IN --> CALC[CÃ¡lculos deterministas Python]
    CALC --> CMP[Comparativa/Escenarios]
    UI --> NLP[PLN: extracciÃ³n/clasificaciÃ³n/intenciÃ³n]
    NLP --> AG[Agente]
    CMP --> AG
    AG --> LLM{OpenRouter :free?}
    LLM -->|SÃ­| GEN[GeneraciÃ³n LLM]
    LLM -->|No/Fallback| RULES[Reglas/plantillas locales]
    GEN --> PER[Buyer Personas hipotÃ©ticas]
    RULES --> PER
    PER --> AG
    AG --> REC[RecomendaciÃ³n + riesgos + supuestos]
    REC --> HC[Human Checkpoint explÃ­cito]
    HC --> OUT[Informe + Trazas]
```

### Componentes y flujo de datos
- **UI Flask + HTML/CSS/JS:** recoge inputs, muestra resultados, grÃ¡ficos, personas, recomendaciÃ³n y checkpoint.
- **ValidaciÃ³n:** normaliza tipos, rangos y errores.
- **Motor determinista:** calcula mÃ©tricas A/B/C.
- **PLN/Agente:** interpreta texto, clasifica, genera simulaciones/recomendaciones y responde Q&A.
- **LLM opcional:** solo modelos `:free`, con timeout/reintentos/fallback.
- **Checkpoint:** bloquea aprobaciÃ³n final hasta confirmaciÃ³n explÃ­cita.
- **Report/Traces:** genera informe descargable y trazas JSON sanitizadas.

## 10. TecnologÃ­as

| TecnologÃ­a | Uso | Licencia/coste |
|---|---|---|
| Python 3.14 (compatible 3.10+) | LÃ³gica principal | Gratuito |
| Flask + HTML/CSS/JS | Interfaz web | Gratuito |
| Pandas | Tablas/comparativas | Gratuito |
| Plotly | GrÃ¡ficos interactivos | Gratuito |
| Requests | Llamadas HTTP a OpenRouter | Gratuito |
| python-dotenv | Carga de `.env` | Gratuito |
| Pytest | Tests automatizados | Gratuito |
| OpenRouter (opcional) | LLM gratuito con sufijo `:free` | Plan gratuito segÃºn disponibilidad |

No se utilizan servicios de pago, crÃ©ditos de pago ni infraestructura premium.

## 11. ImplementaciÃ³n

La implementaciÃ³n separa responsabilidades por mÃ³dulos. `calculations.py` contiene fÃ³rmulas deterministas y manejo de casos no calculables. `nlp.py` implementa extracciÃ³n y clasificaciÃ³n heurÃ­stica; `personas.py` genera las tres personas con el mismo esquema de salida en modo LLM o fallback; `agent.py` combina resultados, personas y seÃ±ales PLN para recomendar y responder preguntas. `checkpoint.py` gestiona el estado de decisiÃ³n humana. `traces.py` registra evidencia JSON sin secretos. `app.py` orquesta la UI y el flujo completo. Esta separaciÃ³n permite probar la lÃ³gica de negocio sin depender de la interfaz ni de APIs externas.

## 12. Tres tareas Ãºtiles

### Tarea 1 â€” Comparador de modelos de pricing
- **Entrada:** escenario StudyFlow AI (`data/demo_studyflow.json`).
- **Proceso:** cÃ¡lculo determinista de A/B/C.
- **Evidencia:** `scripts/run_task_a.py`, traza `traces/demo/20261201T152729Z_task_a_comparador.json`.
- **Resultado real:**
  - SuscripciÃ³n fija: beneficio 4552.0 â‚¬, margen 56.96 %, break-even 305 clientes/mes.
  - Pago por uso: beneficio 960.0 â‚¬, margen 19.2 %, break-even 15637 usos/mes.
  - Freemium: beneficio -3242.32 â‚¬, margen -563.61 %, break-even 523 usuarios de pago/mes.

### Tarea 2 â€” Simulador de Buyer Personas
- **Entrada:** mismo escenario + resultados deterministas.
- **Proceso:** simulaciÃ³n de 3 perfiles con fallback local (sin API key en entorno de prueba).
- **Evidencia:** `scripts/run_task_b.py`, traza `traces/demo/20261201T152730Z_task_b_personas.json`.
- **Resultado real:** se generaron 3 personas con disclaimer hipotÃ©tico; preferencias observadas: sensible al precio â†’ Freemium, enterprise â†’ SuscripciÃ³n fija, early adopter â†’ Freemium (modo fallback_local).

### Tarea 3 â€” RecomendaciÃ³n y decisiÃ³n estratÃ©gica
- **Entrada:** resultados + personas simuladas.
- **Proceso:** recomendaciÃ³n del agente + Human Checkpoint explÃ­cito.
- **Evidencia:** `scripts/run_task_c.py`, traza `traces/demo/20261201T152730Z_task_c_recomendacion_checkpoint.json`.
- **Resultado real:** recomendaciÃ³n = SuscripciÃ³n fija; checkpoint confirmado con `selected_model=suscripcion`, `status=confirmed`, comentario del fundador registrado.

## 13. Human Checkpoint

El Human Checkpoint estÃ¡ implementado en la secciÃ³n â€œHuman Checkpointâ€ de la app y en `src/checkpoint.py`. El flujo es:
1. El agente muestra recomendaciÃ³n, riesgos, supuestos y limitaciones.
2. El fundador puede aceptar, rechazar, seleccionar otra estrategia, modificar inputs y recalcular.
3. La estrategia no se considera aprobada hasta pulsar **â€œConfirmar estrategia finalâ€**.
4. La decisiÃ³n se guarda en estado, traza JSON e informe.

No se ejecutan acciones externas irreversibles. La decisiÃ³n final queda siempre en manos humanas.

## 14. Tests

### Tests automatizados ejecutados
Comando ejecutado: `python -m pytest -q`  
Resultado real: **20 passed in 1.19s**.

| Archivo | Cobertura | Resultado |
|---|---:|---|
| `tests/test_calculations.py` | CÃ¡lculos A/B/C, break-even, casos lÃ­mite, no calculable | Pass |
| `tests/test_validation.py` | ValidaciÃ³n, negativos, %, tipos | Pass |
| `tests/test_personas_fallback.py` | Estructura y disclaimer de 3 personas en fallback | Pass |
| `tests/test_agent_recommendation.py` | Estructura de recomendaciÃ³n y campos requeridos | Pass |
| `tests/test_checkpoint.py` | ConfirmaciÃ³n/rechazo explÃ­cito | Pass |
| `tests/test_traces.py` | SanitizaciÃ³n y escritura/lectura de trazas | Pass |

### Pruebas funcionales ejecutadas
- `python scripts/smoke_test.py` â†’ `SMOKE_OK TRACE=C:\...\traces\20261201T152754Z_smoke_test.json`.
- `Flask + HTML/CSS/JS run app.py --server.headless true --server.port 8502` + `curl -I http://127.0.0.1:8502` â†’ `HTTP/1.1 200 OK`.
- EjecuciÃ³n Task A/B/C: trazas reales generadas en `traces/demo/`.

### Casos lÃ­mite considerados
Valores cero, datos faltantes, contribuciÃ³n <= 0, conversiÃ³n 0% y 100%, inputs invÃ¡lidos, modo sin API/fallback. Las validaciones rechazan negativos y porcentajes fuera de rango.

## 15. Limitaciones

- Las Buyer Personas son simulaciones hipotÃ©ticas, no investigaciÃ³n de clientes ni datos estadÃ­sticos reales.
- Los resultados dependen de la calidad y completitud de los inputs.
- El LLM gratuito puede no estar disponible, tener lÃ­mites o variar en calidad; existe fallback local.
- La extracciÃ³n/clasificaciÃ³n PLN es heurÃ­stica (basada en reglas/patrones), no un modelo NLP entrenado.
- No se garantiza rentabilidad, adopciÃ³n ni Ã©xito comercial.
- Costes y mÃ¡rgenes son estimaciones, no contabilidad real.
- No se ha realizado despliegue pÃºblico en este entorno ni envÃ­o a Devpost.
- Las capturas UI deben tomarse en ejecuciÃ³n local por el equipo para el vÃ­deo/entrega final.

## 16. ContribuciÃ³n individual

| Integrante | Rol / tareas | Evidencia (commits, archivos, pruebas) | Horas estimadas |
|---|---|---|---|
| [Nombre integrante 1] | [Completar] | [Completar] | [Completar] |
| [Nombre integrante 2] | [Completar] | [Completar] | [Completar] |
| [Nombre integrante 3] | [Completar] | [Completar] | [Completar] |

> Completar de forma honesta por el equipo. No inventar contribuciones.

## 17. Uso de herramientas de IA para programaciÃ³n

Se declara honestamente que se han utilizado herramientas de IA para asistir en el desarrollo del proyecto (generaciÃ³n de borradores de cÃ³digo, refactorizaciÃ³n, documentaciÃ³n y apoyo a pruebas), bajo supervisiÃ³n y validaciÃ³n humana.

| Herramienta | Uso | Responsable de validaciÃ³n | Fecha |
|---|---|---|---|
| [Completar herramienta IA 1] | [Completar] | [Completar] | [Completar] |
| [Completar herramienta IA 2] | [Completar] | [Completar] | [Completar] |

> El equipo debe listar Ãºnicamente herramientas realmente utilizadas.

## 18. Conclusiones

Pricing War-Gamer cumple el objetivo de proporcionar una herramienta gratuita para explorar estrategias de pricing con base determinista, apoyo de PLN y control humano. La combinaciÃ³n de cÃ¡lculos verificables, simulaciones hipotÃ©ticas y Human Checkpoint permite reducir la incertidumbre inicial sin delegar la decisiÃ³n en la IA. Como mejoras futuras: integraciÃ³n con datos reales anonimizados, experimentos A/B, persistencia multiusuario, despliegue gratuito verificado y evaluaciÃ³n de modelos `:free` alternativos.

## 19. Anexos

### A. Arquitectura
- `docs/arquitectura.md`

### B. Capturas / evidencias
- `docs/capturas/` (capturas UI a generar por el equipo en ejecuciÃ³n local).
- `traces/demo/` con trazas reales de tareas A/B/C.
- `traces/20261201T152754Z_smoke_test.json`.

### C. Casos de prueba
- Tests pytest en `tests/`.
- Scripts de tareas: `scripts/run_task_a.py`, `scripts/run_task_b.py`, `scripts/run_task_c.py`.

### D. Prompts relevantes (resumen)
- Prompt de persona: solicita JSON con campos obligatorios, prohÃ­be datos de mercado inventados e impone disclaimer hipotÃ©tico (`src/personas.py`).
- Prompt de recomendaciÃ³n: pide resumen ejecutivo breve usando solo datos proporcionados, sin inventar cifras (`src/agent.py`).

### E. Trazas seleccionadas
- `traces/demo/20261201T152729Z_task_a_comparador.json`
- `traces/demo/20261201T152730Z_task_b_personas.json`
- `traces/demo/20261201T152730Z_task_c_recomendacion_checkpoint.json`


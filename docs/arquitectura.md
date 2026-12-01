# Arquitectura â€” Pricing War-Gamer

## Diagrama (Mermaid)

```mermaid
flowchart TD
    U[Fundador / Usuario] --> UI[Interfaz web HTML/CSS/JS + Flask\nDashboard, Config, Pricing, Personas, RecomendaciÃ³n, Checkpoint, Informe, Trazas]
    UI --> VAL[ValidaciÃ³n y normalizaciÃ³n\nsrc/validation.py]
    VAL --> CALC[Motor determinista Python\nsrc/calculations.py\nSuscripciÃ³n / Pago por uso / Freemium]
    CALC --> SCN[Escenarios y comparativa\nsrc/scenarios.py]
    UI --> NLP[Capa PLN\nsrc/nlp.py\nExtracciÃ³n semÃ¡ntica, clasificaciÃ³n, intenciÃ³n]
    NLP --> AG[Agente de pricing\nsrc/agent.py]
    SCN --> AG
    AG --> LLM{LLM gratuito disponible?\nOpenRouter :free}
    LLM -->|SÃ­| API[Cliente LLM\nsrc/llm_client.py\ntimeout/reintentos]
    LLM -->|No/Fallo| FB[Fallback local\nreglas/plantillas]
    API --> PER[SimulaciÃ³n Buyer Personas\nsrc/personas.py]
    FB --> PER
    PER --> AG
    AG --> REC[RecomendaciÃ³n explicada\nriesgos, supuestos, limitaciones]
    REC --> HC[Human Checkpoint\nsrc/checkpoint.py\nconfirmaciÃ³n explÃ­cita]
    HC --> REP[Informe\nsrc/report.py\nMarkdown/HTML]
    HC --> TR[Trazas JSON\nsrc/traces.py\nsin secretos]
    REP --> U
    TR --> U
```

## Componentes
| Componente | Archivo(s) | Responsabilidad |
|---|---|---|
| UI | `app.py`, `ui/layout.py` | Interfaz, navegaciÃ³n, formularios, grÃ¡ficos, checkpoint, exportaciÃ³n |
| ValidaciÃ³n | `src/validation.py` | CoerciÃ³n, rangos, errores claros |
| CÃ¡lculos | `src/calculations.py` | MÃ©tricas financieras deterministas A/B/C |
| Escenarios | `src/scenarios.py` | Comparativa tabular y selecciÃ³n por beneficio |
| PLN | `src/nlp.py` | ExtracciÃ³n de seÃ±ales, clasificaciÃ³n, detecciÃ³n de intenciÃ³n |
| LLM | `src/llm_client.py` | OpenRouter `:free`, timeout, reintentos, fallback |
| Personas | `src/personas.py` | 3 Buyer Personas, etiqueta hipotÃ©tica, LLM/fallback |
| Agente | `src/agent.py` | RecomendaciÃ³n, Q&A, what-if determinista |
| Checkpoint | `src/checkpoint.py` | Estado y confirmaciÃ³n humana explÃ­cita |
| Trazas | `src/traces.py` | JSON sanitizado, evidencia demo |
| Reporte | `src/report.py` | Informe Markdown/HTML descargable |

## Flujo de datos
1. El usuario introduce datos o carga demo StudyFlow AI.
2. La validaciÃ³n normaliza y rechaza valores invÃ¡lidos.
3. El motor determinista calcula ingresos, costes, beneficio, margen, break-even y sensibilidad.
4. La capa PLN extrae seÃ±ales del texto y clasifica ajuste de personas.
5. El mÃ³dulo de personas genera simulaciones hipotÃ©ticas vÃ­a LLM `:free` o fallback local.
6. El agente combina resultados y personas para generar recomendaciÃ³n, riesgos y preguntas.
7. El usuario revisa, modifica o rechaza y **confirma explÃ­citamente** en Human Checkpoint.
8. Se genera informe y se registra traza JSON sin secretos.

# ANTI-PINSKER

**Pregunta.** Un proceso gaussiano queda fijado por su media y su covarianza. Si las dos son exactas, ¿basta para decidir bien?

**Respuesta.** En el peor caso, no. Entre todos los priors que comparten con el GP los momentos conjuntos hasta orden $2m$, el mayor riesgo de Bayes al decidir si se despliega un diseño es de orden $n^{-1/2}$, frente a $n^{-1}$ bajo el propio GP. La cota vale para toda política adaptativa.

**Lo que no se afirma.** Que esto ocurra en problemas reales. En la única prueba con datos reales (TabRepo, 8 familias de modelos) no apareció una pérdida que se pudiera recuperar.

Artículo: [`paper/main.pdf`](paper/main.pdf)

## Resultados

| | Enunciado | Estado |
|---|---|---|
| 1 | $\sqrt n\,\sup_P R_n^*(P)\to c_*\,\sigma\,\lambda_m(z_0)$ en el despliegue de un diseño | Demostrado. Cota inferior con $2m=6$ en Lean |
| 2 | El precio de no saber cuál de dos priors es el verdadero depende de la asimetría local junto al empate | Demostrado. Casos finitos certificados con Arb |
| 3 | Para distinguir dos poblaciones con los mismos momentos bajos, el número óptimo de lecturas por tarea pasada es proporcional a $\sigma^2$ | Demostrado |
| 4 | Un certificado gaussiano del 1 % puede ocultar un 15,6 %, 6,2 % o 4,7 % de fallo con 2, 4 o 6 momentos correctos | Demostrado. Valores con Arb |
| 5 | El exceso de un umbral aprendido de $T$ tareas pasadas (`SING-EB-BO`) sobre el mejor umbral fijo es como mucho del orden de $T^{-1/2}$ | Demostrado. Con miles de tareas ayuda en datos sintéticos sesgados; en los reales, no |

## Dónde está cada cosa

| Carpeta | Contenido |
|---|---|
| `docs/THEORY.md` | Enunciados y demostraciones |
| `docs/ADVERSARIAL_MATH_AUDIT.md` | Errores encontrados al atacar las pruebas |
| `docs/ERRATA_AND_KILLS.md` | Hipótesis de partida que resultaron falsas |
| `docs/PHASE1_DISCOVERY.md`, `docs/PHASE4_RESULTS.md` | Resultados numéricos y experimentos |
| `docs/PROTOCOL_EXPERIMENTS.md` | Protocolo sellado antes de ejecutar |
| `docs/PRIORITY_AUDIT.md` | Precedentes y qué se leyó de cada uno |
| `docs/LEAN_STATUS.md`, `lean/` | Formalización y su alcance |
| `paper/` | Artículo, auditoría como Revisor 2 y lista de envío |
| `src/`, `experiments/`, `results/`, `tests/` | Código, ejecuciones, salidas y pruebas |
| `quality/` | Control de calidad automático |

## Reproducir

```bash
python -m venv .venv && .venv/bin/pip install -e '.[dev]'
export PY=$PWD/.venv/bin/python
$PY -m pytest -q tests                                        # 1 min
experiments/run_phase1.sh                                     # resultados de la Fase 1
$PY experiments/e2_certificates.py                            # certificados con Arb
TABREPO=/tmp/tabrepo experiments/run_phase4.sh                # 15-25 min con 4 núcleos; descarga 20 MB
$PY paper/make_numbers.py && $PY paper/make_figures.py
(cd paper && latexmk -pdf main.tex) && $PY paper/check_numbers.py
(cd lean && lake exe cache get && lake build)
```

`check_numbers.py` falla si alguna cifra, tabla o figura del artículo no coincide con `results/`.

## Control de calidad

`python3 quality/gate.py` repasa el artículo como lo haría un revisor: cifras, PDF, redacción, objeciones ya resueltas, enunciados, protocolo, Lean y pruebas. Tarda medio minuto.

- **Con Claude Code** se ejecuta solo: impide un `git push` que no pase y, si un cambio lo rompe, devuelve el trabajo a Claude para que lo corrija antes de terminar. Está en `.claude/settings.json`.
- **Con git a mano**, actívalo una vez: `git config core.hooksPath .githooks`.
- **Si cambias un teorema**, repasa su prueba y después ejecuta `python3 quality/gate.py --sellar`.

Que pase no garantiza que el artículo se acepte. Lo que solo puede hacer una persona está en `paper/SUBMISSION_CHECKLIST.md`.

## Relación con `BO_SINGULAR`

Parte de [`BO_SINGULAR`](https://github.com/untiojovial/BO_SINGULAR) en el commit `d3ddf02`, usado solo en lectura. `docs/REUSE_AND_OVERLAP.md` detalla qué se reutiliza y qué es nuevo.

## Licencia

Pendiente de que la elija el autor. Véase `LICENSE`.

# Fase 4: resultados

Protocolo sellado en el commit `78ebe9d`, antes de ejecutar. Las tablas salen de `experiments/render_docs.py`. Para repetirlo: `PY=.venv/bin/python TABREPO=/ruta experiments/run_phase4.sh`.

## 1. Dictamen

<!-- tabla:hipotesis -->
| # | ¿Se cumple? | Medido |
|---|---|---|
| H1 | sí | El menor cociente entre arrepentimiento y suelo es 1,46 en 120 casos |
| H2 | sí | Con $n=10^4$: de 1,21 a 1,65 veces el oráculo, frente a 6,31 de la regla GP |
| H3a | sí | -11,2 % de arrepentimiento, IC [-13,6; -8,7] |
| H3b | sí | IC [-0,2; 0,6] % |
| H4 | sí | 44 combinaciones, ninguna por encima de $\delta$; el fallo del GP coincide con $c^*$ |
| H5 | sí | 3,0 % de fallo con un 1 % declarado |
| H6 | **no** | Diferencia $-0,07\cdot10^{-3}$, IC [-0,46; 0,31] |
| H7 | **no** | 230 positivos y 209 negativos; IC de $\log(N_+/N_-)$ [-0,10; 0,28] |
| H8 | sí | El coste en $s^*$ es como mucho 1,04 veces el mejor de la rejilla |
<!-- /tabla -->

- **H1, H4 y H5 son comprobaciones, no descubrimientos.** Los teoremas ya las implican, y el 3 % de H5 es la probabilidad de salto que se eligió para la ley.
- **En datos reales `SING-EB-BO` no aporta nada medible (H6).** Tampoco se confirma la asimetría que necesita (H7).
- **Consecuencia para el artículo:** el fenómeno es un resultado sobre lo que *puede* pasar con los momentos correctos. No hay base para decir que ocurra en ajuste de hiperparámetros.

## 2. Suite sintética

Riesgo dividido por el del oráculo en el juego del margen, con cuatro momentos iguales:

<!-- tabla:margen -->
| Ley | $n$ | Regla GP | $T=10^2$ | $10^3$ | $10^4$ | $10^5$ |
|---|---|---|---|---|---|---|
| P, sesgada | 1000 | 2,99 | 3,11 | 1,92 | 1,09 | 1,02 |
| P, espejo | 1000 | 2,99 | 3,08 | 1,88 | 1,08 | 1,02 |
| P, sesgada | 10000 | 6,31 | 6,28 | 4,42 | 1,27 | 1,06 |
| P, espejo | 10000 | 6,31 | 6,27 | 4,05 | 1,21 | 1,04 |
| S, equilibrada | 1000 | 1,00 | 1,09 | 1,04 | 1,01 | 1,00 |
| S, sesgada | 1000 | 2,99 | 3,19 | 2,30 | 1,23 | 1,02 |
| S, equilibrada | 10000 | 1,00 | 1,10 | 1,06 | 1,02 | 1,00 |
| S, sesgada | 10000 | 6,31 | 6,31 | 4,94 | 1,65 | 1,08 |
<!-- /tabla -->

Cambio del arrepentimiento (%) al añadir `SING-EB-BO` en 8 puntos. Negativo es mejor:

<!-- tabla:suite -->
| Política base | $T$ | Leyes sesgadas | IC 95 % | Equilibradas y GP | IC 95 % |
|---|---|---|---|---|---|
| GP-EI | 400 | 2,3 | [1,4; 3,3] | 0,7 | [0,4; 1,0] |
|  | 1600 | 0,3 | [-0,4; 1,0] | 0,1 | [-0,0; 0,3] |
|  | 6400 | -0,6 | [-1,2; 0,0] | -0,0 | [-0,1; 0,1] |
| Student-t EI | 400 | 1,3 | [0,7; 1,9] | 0,9 | [0,4; 1,3] |
|  | 1600 | -0,1 | [-0,5; 0,3] | 0,3 | [0,1; 0,5] |
|  | 6400 | -0,7 | [-1,3; -0,2] | 0,0 | [-0,1; 0,1] |
| GP-KG | 400 | 1,8 | [0,4; 3,3] | 1,1 | [0,6; 1,6] |
|  | 1600 | -3,3 | [-4,9; -1,8] | 0,8 | [0,2; 1,3] |
|  | 6400 | -6,5 | [-8,8; -4,2] | -0,0 | [-0,3; 0,2] |
| GP-MCMC | 400 | -0,4 | [-1,6; 0,8] | 1,3 | [0,8; 1,8] |
|  | 1600 | -7,0 | [-8,7; -5,2] | 0,6 | [0,2; 1,0] |
|  | 6400 | -11,2 | [-13,6; -8,7] | 0,2 | [-0,2; 0,6] |
| GP-UCB | 400 | -2,9 | [-4,1; -1,7] | 1,6 | [1,1; 2,0] |
|  | 1600 | -9,6 | [-11,8; -7,4] | 0,9 | [0,3; 1,5] |
|  | 6400 | -14,9 | [-17,7; -12,1] | 0,3 | [-0,3; 0,9] |
<!-- /tabla -->

- **Hace falta mucho archivo.** Con $T=400$ no hay ganancia con GP-MCMC, y en poblaciones equilibradas empeora algo más de un 1 %, de forma estadísticamente clara.
- **En las dos reglas EI el efecto es casi nulo.** Su arrepentimiento viene sobre todo de explorar poco.

Arrepentimiento medio de las políticas base, en diezmilésimas. Las dos últimas columnas usan el objetivo robusto y no se comparan con las demás:

<!-- tabla:politicas -->
| Población | GP-EI | Student-t EI | GP-KG | GP-MCMC | GP-UCB | GP-MCMC, robusto | Unscented BO, robusto |
|---|---|---|---|---|---|---|---|
| GP | 22,8 | 21,8 | 5,9 | 4,3 | 3,6 | 10,6 | 17,7 |
| SA | 18,5 | 18,4 | 6,0 | 4,7 | 4,3 | 11,2 | 15,0 |
| SB | 17,4 | 16,7 | 5,5 | 4,4 | 3,3 | 9,1 | 12,3 |
| PA | 20,1 | 19,0 | 6,0 | 4,4 | 4,1 | 12,7 | 16,9 |
| PB | 21,4 | 19,5 | 6,4 | 4,9 | 4,7 | 11,2 | 15,7 |
| M | 33,8 | 33,1 | 25,6 | 24,7 | 23,1 | 27,1 | 59,2 |
<!-- /tabla -->

- **Elegir bien la adquisición importa más que calibrar.** Bajo el prior GP, GP-EI tiene unas seis veces el arrepentimiento de GP-UCB.

**Reparto entre tareas y lecturas (H8).** El mínimo es plano y está donde dice la teoría. Con $2m=6$ y una lectura por tarea la simulación llegó a su tope de 16 384 tareas sin alcanzar el 5 % de error, así que ese punto es solo una cota inferior.

## 3. Agarre planar

Fallo real (%) cuando se busca un 1 %:

<!-- tabla:agarre -->
| Ley del error | Cuantil gaussiano | Unscented BO | Certificado $2m=2$ | 4 | 6 | Archivo $T=100$ | 1000 |
|---|---|---|---|---|---|---|---|
| gaussiana | 1,0 | 4,1 | 0,0 | 0,0 | 0,1 | 0,0 | 0,3 |
| adherencia (2 momentos) | 3,0 | 3,0 | 0,0 | 3,0 | 3,0 | 0,0 | 0,5 |
| genérica 2m=2 | 1,1 | 2,7 | 0,0 | 0,2 | 0,5 | 0,0 | 0,2 |
| genérica 2m=4 | 0,5 | 2,9 | 0,0 | 0,0 | 0,1 | 0,0 | 0,3 |
| genérica 2m=6 | 0,7 | 5,4 | 0,0 | 0,0 | 0,1 | 0,0 | 0,2 |
| peor para SafeOpt 2m=2 | 15,6 | 15,6 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| peor para SafeOpt 2m=4 | 6,2 | 6,2 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| peor para SafeOpt 2m=6 | 4,7 | 4,7 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| peor para Unscented 2m=2 | 0,0 | 24,8 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| peor para Unscented 2m=4 | 0,0 | 16,4 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| peor para Unscented 2m=6 | 0,0 | 16,4 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 |
| *utilidad, error gaussiano* | 0,70 | 0,69 | 0,36 | 0,67 | 0,69 | 0,00 | 0,69 |
| *abstención, error gaussiano* | 0,00 | 0,00 | 0,33 | 0,00 | 0,00 | 1,00 | 0,00 |
<!-- /tabla -->

- **Los miembros genéricos de la clase apenas fallan más de lo declarado.** Los fallos grandes exigen una ley construida contra el margen.
- **El certificado con dos momentos es válido, pero caro:** se abstiene en un tercio de los objetos y pierde la mitad de la utilidad.
- **Los de cuatro y seis momentos fallan con adherencia y salto,** porque esa ley no comparte el cuarto momento. No contradice el teorema.
- **Con 1000 errores registrados** el margen aprendido cumple a un coste moderado. Con 100 no puede certificar un 1 % y se abstiene.

## 4. Ajuste de hiperparámetros

Mejora relativa sobre el titular, en milésimas, en dos pliegues no vistos:

<!-- tabla:hpo -->
| Familia | Regla GP | SING-EB | Mejor $\tau$ a posteriori | Diferencia | IC 95 % | $N_+/N_-$ |
|---|---|---|---|---|---|---|
| CatBoost | 38,5 | 38,3 | 39,5 | -0,20 | [-1,26; 0,86] | 49/38 |
| ExtraTrees | 69,3 | 69,3 | 70,3 | -0,03 | [-0,66; 0,59] | 21/18 |
| KNeighbors | 114,4 | 114,4 | 115,8 | 0,01 | [-0,40; 0,42] | 9/9 |
| LightGBM | 38,6 | 38,6 | 42,7 | -0,01 | [-0,62; 0,60] | 36/25 |
| LinearModel | 39,8 | 39,8 | 43,6 | -0,00 | [-0,03; 0,03] | 39/41 |
| NeuralNetTorch | 45,5 | 45,1 | 48,0 | -0,39 | [-3,03; 2,26] | 19/28 |
| RandomForest | 64,5 | 64,5 | 65,7 | 0,07 | [-1,30; 1,43] | 18/24 |
| XGBoost | 39,2 | 39,1 | 40,4 | -0,04 | [-0,34; 0,26] | 39/26 |
<!-- /tabla -->

- **Había poco que ganar.** Ni el mejor umbral elegido a posteriori mejora mucho a la regla GP.
- **Exploratorio:** con ventanas de 0,02 y 0,05 sí hay más efectos positivos que negativos. Que la asimetría se diluya al estrechar la ventana es lo que produce una densidad suave con pendiente, y ese es el régimen de precio 1.
- **Con tres pliegues no se pueden estimar los exponentes locales** y no se afirma nada sobre ellos.

## 5. Qué no se ha probado

Un robot real, otras colecciones de hiperparámetros y archivos con muchas repeticiones por tarea, que es donde se podrían medir los exponentes.

## 6. Desviaciones del protocolo

No cambió ninguna hipótesis, criterio ni semilla. Se corrigieron tres errores de programación:

1. **TabRepo, configuraciones fallidas.** Hay valores no finitos y la ejecución se detuvo en LinearModel. Ahora toman el peor error de su tarea y pliegue. Se repitieron las 8 familias, sin haber mirado antes sus resultados.
2. **Script de análisis.** Convertía una etiqueta en entero y se paraba antes de dar resultados.
3. **Unscented BO.** Mi versión comparaba el EI de los puntos sigma con el incumbente robusto. Nogueira et al. usan el ordinario y reservan el criterio *unscented* para la recomendación final. **Se detectó después de ver un resultado sospechosamente malo** de ese método. Se repitió toda la suite con las mismas semillas: las demás políticas dieron exactamente lo mismo. Los valores antiguos están en `results/e4a_v1_ubo.json`. Ninguna hipótesis usaba este método.

`docs/PROTOCOL_EXPERIMENTS.sha256` recoge el código corregido. La versión sellada original está en el commit `78ebe9d`.

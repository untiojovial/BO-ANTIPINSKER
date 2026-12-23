# Protocolo de la Fase 4

Escrito y sellado **antes** de ejecutar con las semillas definitivas. `docs/PROTOCOL_EXPERIMENTS.sha256` contiene los hashes de este documento y de todo el código que interviene; `experiments/run_phase4.sh` se niega a arrancar si algo cambió.

## 0. Qué se vio antes de sellar

- **Pilotos** con la semilla 1, distinta de las definitivas. Motivaron cuatro cambios:
  1. La validación de `SING-EB-BO` usa $n$ lecturas por tarea pasada y no una. Con una sola, el umbral aprendido no mejoraba al GP ni con $10^5$ tareas.
  2. Filtro: solo se aparta del GP si la ganancia empírica supera 1,5 errores típicos. Sin él, con 100 tareas empeoraba.
  3. Ruido 0,1 en vez de 0,25 en la suite de 8 puntos, para que el efecto fuera medible.
  4. *Unscented BO* se evalúa en su propio objetivo, el robusto, y con ruido de entrada al ejecutar. Evaluarlo en el arrepentimiento simple nominal era injusto.
- **TabRepo:** solo formas de las tablas, nombres de tareas e hiperparámetros. Ningún valor de error. El código se depuró con datos simulados.

## 1. Suite sintética

**Tarea.** $f=w+sZe$ en 8 puntos, kernel Matérn-5/2 de longitud 0,25, estacionario (`est`) o deformado con $x^{0{,}35}$ (`warp`). Todas las políticas reciben la media, el kernel y el ruido **exactos**. $n=100$, $\sigma=0{,}1$.

| Población | Ley de $Z\mid w$ | Momentos |
|---|---|---|
| `GP` | $N(0,1)$ | todos |
| `SA` | equilibrada junto al empate, exponentes $\frac12,\frac12$ | 2, 4, 6 |
| `SB` | sesgada, $\frac32,\frac12$ | 2, 4, 6 |
| `PA`, `PB` | sesgadas en sentidos opuestos, $\frac12,\frac32$ y su espejo | 2, 4, 6 |
| `M` | la menos favorable del Teorema 1.4 | 2, 4, 6 |

**Políticas.** GP-EI, GP-UCB, GP-KG, GP-MCMC (muestreo exacto proporcional a EI), Student-t EI ($\nu=5$), Unscented BO, y `SING-EB-BO` sobre cada una. *Funneled BO* no es una fila aparte: en este marco sería un GP con kernel deformado, y con el kernel exacto coincide con las filas `warp`.

**`SING-EB-BO`.** Con $U$ el estadístico tipificado entre los mejores candidatos de los dos grupos, se elige «+» si $U>\hat\tau$. $\hat\tau$ maximiza la ganancia empírica en $T$ tareas pasadas de la misma población, limitado a $|\tau|\le\sqrt{6\log n}$ y con el filtro de 1,5 errores típicos. $T\in\{400,1600,6400\}$.

**Juego del margen.** Parejas P y S exactas de orden 4, $n\in\{10^3,10^4\}$, $T\in\{10^2,\dots,10^5\}$.

**Reparto.** Pareja O de orden 2, 4 y 6: mínimo $T$ para identificar la población con error del 5 %, con $s=k/\sigma^2\in\{1,2,\dots,128\}$.

## 2. Agarre planar

Elipse con borde recto, cono de fricción y error de ejecución con desviación 0,25 cm. El fallo es unilateral: pasado el borde se pierde el contacto. 200 objetos. Se declara $\delta\in\{0{,}05;\,0{,}01\}$.

- **Leyes del error:** gaussiana; adherencia y salto, que comparte solo dos momentos; miembros genéricos de $\mathcal M_{2m}$; la peor para SafeOpt y la peor para Unscented.
- **Políticas:** SafeOpt con cuantil gaussiano, Unscented BO, margen certificado con $2m=2,4,6$ y margen aprendido del archivo con cota de Clopper–Pearson al 95 %.

## 3. Ajuste de hiperparámetros

TabRepo: 241 conjuntos de datos (213 en KNN), 8 familias, 3 pliegues.

- **Titular:** configuración con mejor rango medio en el archivo.
- **Aspirante:** la recomendada por un GP con media y covarianza estimadas en el archivo, tras 10 lecturas del pliegue 0.
- **Pago:** mejora relativa $y=(e_0-e_1)/\max(e_0,e_1)$ en los pliegues 1 y 2.
- 20 particiones aleatorias, dos tercios de archivo. Ajuste cruzado dentro del archivo para no reutilizar datos.
- **Reglas:** nunca cambiar, siempre, GP ($U>0$), un error típico ($U>1$) y `SING-EB-BO`.

## 4. Hipótesis y criterios

| # | Hipótesis | Criterio de éxito |
|---|---|---|
| H1 | Ninguna política baja del suelo del Teorema 1.4 en `M` | Ningún caso más de 3 errores típicos por debajo |
| H2 | En el juego del margen, `SING-EB-BO` con $T=10^4$ mejora al GP en todas las leyes sesgadas | Media más 2 errores típicos menor que el GP |
| H3a | En 8 puntos, sobre GP-MCMC y con $T=6400$, mejora en `SB`, `PA`, `PB` | IC del 95 % de la diferencia agregada por debajo de 0 |
| H3b | No empeora en `GP`, `SA`, `M` | Límite superior del IC menor que el 5 % |
| H4 | El margen certificado con los momentos correctos nunca supera $\delta$, y SafeOpt con cuantil gaussiano falla exactamente $c^*(2m,\delta)$ en su peor ley | Tolerancia $5\cdot10^{-4}$ |
| H5 | Con adherencia y salto, el cuantil gaussiano al 1 % falla más del 1 % | Directo |
| H6 | En hiperparámetros reales, `SING-EB-BO` mejora al GP | IC del 95 % por encima de 0, con la $t$ corregida de Nadeau y Bengio sobre la media de las 8 familias |
| H7 | Los efectos pequeños reales son asimétricos | IC del 95 % de $\log(N_+/N_-)$ con $\lvert y\rvert\le0{,}01$ que excluya 0; remuestreo por conjunto de datos |
| H8 | El coste sintético en $s^*$ es casi mínimo | A menos de 1,5 veces el mejor de la rejilla |

H6 y H7 pueden salir en contra. **Se publican igual.** Con tres pliegues no se puede estimar el exponente local, solo la asimetría, y no se afirmará otra cosa.

## 5. Reglas

1. Una sola ejecución con las semillas definitivas. Si hay un error de programación, se corrige, se anota en la sección 6 de `docs/PHASE4_RESULTS.md` y se repite todo lo afectado.
2. El análisis está escrito en `experiments/e4_analyze.py` y sellado.
3. Cualquier análisis añadido después se marca como exploratorio.

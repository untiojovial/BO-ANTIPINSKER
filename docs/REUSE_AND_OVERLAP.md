# Qué viene de `BO_SINGULAR` y qué es propio de aquí (Fase 0)

Referencia: `untiojovial/BO_SINGULAR` @ `d3ddf0287be3ea051a08b739433d18a3fcaf61e2`, solo lectura. Los SHA-256 de los archivos consultados están en `upstream/BO_SINGULAR_MANIFEST.json`. Sobre una copia aparte, sus 34 tests pasan.

## 1. Inventario de `BO_SINGULAR`

El juego: $f(x)=r\,g(x-\theta)$ con $g=(1+\cos)/2$ en el círculo (modo positivo), o $f\equiv-v$ (modo negativo). Se decide desplegar o no, y dónde.

| Resultado | Enunciado resumido | Alcance |
|---|---|---|
| Prop. M | Pareja con $k$ momentos **del radio** iguales, $\epsilon\sim3/k^3$ | Familia trigonométrica |
| Pareja S | Pesos racionales; igual media y mismo kernel | Orden $2m=2$ |
| T1, T2, T3 | Riesgos de los oráculos, precio $(\lambda/B)^{3/4}$, efecto de la historia | Familia de la guía |
| Teorema F | Todo algoritmo adaptativo queda bajo una curva de un parámetro $\tau$ | Familia trigonométrica |
| Teorema G | Versión general con $k>0$ | Exponentes $1<\alpha<2$ |
| Teorema S | Signos opuestos: precio $\asymp(\log n)^{\alpha/2}$ | Igual |
| Teorema U | Una fórmula para toda la historia | Igual |
| Corolario V | Mezcla jerárquica casi óptima: máximo $\le2\mathcal C-1$ | Dos poblaciones cualesquiera |
| Lema de dilución | $(1-\varepsilon)\delta_0+\varepsilon P$ conserva el precio y empobrece la historia | Pérdida nula en $f=0$ |
| Certificados Arb | $\mathcal C_{1000,0}\ge1{,}63$, entre otros | Pareja S |

## 2. Qué se reutiliza y cómo

| Pieza | Uso aquí | Atribución |
|---|---|---|
| Idea del Teorema F (Neyman–Pearson en vez de Cauchy–Schwarz, un solo parámetro) | Se vuelve a demostrar para el margen de un proceso cualquiera | `BO_SINGULAR`, Teorema F |
| Corolario V | Se cita como competidor obligatorio | `BO_SINGULAR`, Corolario V |
| Lema de dilución | Se extiende a orden $2m$ | `BO_SINGULAR`, sección 11 |
| Código | **No se copia ninguno.** `src/antipinsker/` es independiente | — |

## 3. Qué falta en `BO_SINGULAR`

1. **Orden.** Solo iguala media y covarianza. Su tercer momento ya difiere.
2. **Kernel.** Uno solo, el de la familia trigonométrica.
3. **Pérdida.** Solo despliegue con umbral. No trata el arrepentimiento simple.
4. **Tamaño.** El precio es polilogarítmico porque el coste de localizar $\hat x$ impide que el oráculo baje de $F_A(n^{-1/2})$. No se estudia qué ocurre sin ese coste.
5. **Frontera con Kato.** Se señala, no se clasifica.
6. **Seguridad.** No aparece.
7. **Reparto historia/repeticiones.** El óptimo de unas 64 lecturas por tarea es empírico.
8. **Formalización.** No hay Lean.

## 4. Contribuciones que se buscan aquí

Todas son `[CONJ]` hasta que la Fase 1 las contraste y la Fase 2 las demuestre.

| Descubrimiento | Diferencia con `BO_SINGULAR` |
|---|---|
| 1 | Momentos conjuntos hasta orden $2m$, cualquier proceso gaussiano en $C(\mathcal X)$, toda política |
| 2 | Clasificación por exponentes a cada lado del empate, para despliegue y para arrepentimiento simple |
| 3 | Ley de asignación $k^*\propto\sigma^2$ deducida, no observada |
| 4 | Fallo oculto máximo con momentos fijados |
| 5 | Política con garantía sin conocer el prior, y verificación formal |

## 5. Solapamiento que hay que declarar en el artículo

- El mecanismo de «signos opuestos» es del Teorema S de `BO_SINGULAR`.
- La reducción a un parámetro $\tau$ es del Teorema F.
- La dilución es del lema del mismo nombre.
- Con $2m=2$ y la familia trigonométrica, los resultados de aquí no mejoran los suyos en las constantes.

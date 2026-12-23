# Estado de la formalización en Lean

Lean 4.20.0 y Mathlib v4.20.0 (versiones fijadas en `lean/lean-toolchain` y `lean/lake-manifest.json`). `lake build` termina sin errores. No hay `sorry`, `native_decide` ni axiomas propios.

`lean/AntiPinsker/Axioms.lean` ejecuta `#print axioms` sobre los 39 resultados principales. Los 39 dependen solo de `propext`, `Classical.choice` y `Quot.sound`. Salida completa en `results/lean_axioms.txt`.

```bash
cd lean && lake exe cache get && lake build && lake env lean AntiPinsker/Axioms.lean
```

## Qué está demostrado `[LEAN]`

| Resultado | Teorema en Lean | Alcance exacto |
|---|---|---|
| **Teorema 1.4, de extremo a extremo** | `anti_pinsker`, `anti_pinsker_rate` | $2m=6$; empate en $z^*=0$; $w$ fijo; pagos $a_d+zb_d$ con conjunto de decisiones arbitrario; política adaptativa y aleatorizada; todo $n$ |
| Ley explícita del teorema | `law6_match` | Átomos en $\pm h,\pm1,\pm2,\pm3$; momentos 0 a 6 iguales a los gaussianos para todo $h\in(0,\frac12]$ |
| Lema 1.1, fibras | `fibre_moment`, `joint_moment` | Cualquier número de puntos, repetidos o no; la ley de $z$ puede depender de $w$ |
| Lema 1.2, reducción de Blackwell | `blackwell` | Cualquier $n$; semilla propia; diseño adaptativo; una sola normal $N(\sqrt n\,z,v)$ |
| Cota de dos puntos adaptativa | `adaptive_two_point` | Pérdidas medibles cualesquiera sobre la historia |
| Lema 1.3, segunda diferencia y quiebro | `second_difference`, `kink` | Conjunto de decisiones arbitrario |
| Parejas racionales O, P y S | `A_O6_match`, … | $2m=2,4,6$; momentos de **la medida**, no solo identidades racionales |
| Forma local de las parejas | `A_P6_local`, `A_O6_one_sided` | Masa exacta en $(0,t]$ y $[-t,0)$ para todo $t\le\frac12$ |
| Momentos de $N(0,1)$ | `gaussian_moment_rat` | Todos los órdenes |
| *Warping* | `sameMoments_warp_iff`, `warp_regret` | Cualquier $\varphi$ sobreyectiva |
| Dilución convexa | `mix_match`, `chi2_dilution_integral` | Cualquier orden |
| Cota dual de fallo oculto | `hidden_failure_two`, `_four`, `_six` | $2m=2,4,6$, con umbral a la izquierda de la menor raíz de $He_m$ |
| Testigo exacto | `wit2_attains`, `safety_blind` | $2m=2$: fallo $1/5$ a dos desviaciones, frente a menos de $1/10$ del modelo gaussiano |

## Qué no está formalizado

| Resultado | Situación |
|---|---|
| Teorema 1.4 para $m$ general y $z^*\ne0$ | `[DEM]` en papel. Falta la teoría de representaciones canónicas, que Mathlib no tiene |
| Integración en $w$ | El teorema está en una fibra. La parte de momentos está en `joint_moment` |
| Constante exacta, Corolario 1.5 | `[DEM]`; $c_*$ con Arb |
| Teorema 2, diagrama de fases | `[DEM]`; suelos numéricos con Arb. En Lean solo están los momentos y la forma local de las parejas |
| Teorema 3, barrera y reparto | `[DEM]`. En Lean solo la dilución |
| Teorema 4, testigos para $2m=4,6$ y versión con datos | `[DEM]`; valores con Arb. En Lean están las cotas superiores |
| Teorema 5 | `[DEM]` |

## Cómo leer `anti_pinsker_rate`

> Para todo $t>0$ y todo $n$ con $t\sqrt v/\sqrt n\le\frac12$ existe una ley $P$ con los momentos 0 a 6 de $N(0,1)$ tal que, para **toda** política adaptativa,
> $$\text{riesgo de Bayes}\ \ge\ \frac7{18}\cdot\frac{t\sqrt v}{\sqrt n}\,(b_{d_1}-b_{d_2})\cdot N(0,v)(-\infty,-t\sqrt v\,].$$

La hipótesis $|e|\le1$ está en `Design.le_one`. La constante $\frac7{18}$ es menor que la óptima $\lambda_3(0)=\frac23$ porque los átomos se eligieron racionales.

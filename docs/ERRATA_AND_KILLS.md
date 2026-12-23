# Hipótesis refutadas o acotadas

Registro de lo que la especificación proponía y no resistió. Cada entrada dice qué falla, por qué y qué enunciado queda en pie.

| # | Afirmación de partida | Veredicto | Qué queda en pie |
|---|---|---|---|
| K1 | Inyectar la ley singular en un coeficiente de Karhunen–Loève basta | **Falsa en general** | Construcción por fibras |
| K2 | Toda pareja con $\alpha_A\ne\alpha_B$ hace explotar el cociente | **Falsa** | Decide la asimetría de signo |
| K3 | Densidad acotada y continua implica precio 1 | **Falsa si la densidad se anula en el empate** | Precio 1 si $p(0)>0$ |
| K4 | El precio sobre $\mathcal M_{2m}$ es $\asymp(\log n)^\gamma$ | **Se queda muy corta** | Es exponencial; el logaritmo es un régimen particular |
| K5 | El fenómeno vale para arrepentimiento simple con todo kernel | **Falsa** | Basta con que el argmax pueda saltar; en familias de un parámetro además es necesario |
| K6 | El precio podría desaparecer al subir $2m$ | **Falsa** | El cociente no cambia; el riesgo absoluto baja como $m^{-1/2}$ |
| K7 | El GP colapsa y una política mejor no lo haría | **Engañosa** | En riesgo absoluto la regla del GP es asintóticamente minimax |
| K8 | $k^*=\sigma^2\psi(m)$ con $\psi$ función solo de $m$ | **Falsa** | $k^*=\sigma^2s^*$, y $s^*$ depende de la pareja |
| K9 | La dilución $(1-\varepsilon)\delta_0+\varepsilon P$ sirve dentro de $\mathcal M_{2m}$ | **Falsa** | Dilución convexa con una tercera ley de la clase |
| K10 | $c^*(2m,\delta)$ es el supremo de la probabilidad *a posteriori* sobre toda la clase | **Falsa** | Vale a priori y para leyes por fibras |
| K11 | *SafeOpt* y *Unscented BO* emiten certificados que aquí fallan | **Mal planteada** | Falla la lectura gaussiana de los mismos momentos |
| K12 | Siempre hay una ley con masa $\lambda_m(z)$ en $z$ | **Falsa si $h_m(z)=0$** | El supremo se aproxima, no se alcanza |
| K13 | Basta una lectura de validación por tarea pasada para aprender el umbral | **Cierta en teoría, inútil en la práctica** | $n$ lecturas de validación por tarea y cota localizada |
| K14 | En ajuste de hiperparámetros real aparece la asimetría y `SING-EB-BO` gana | **No confirmada** | Efecto nulo dentro de $\pm0{,}5\cdot10^{-3}$; asimetría no concluyente |

## Detalle

**K1.** Si $\Delta(f)$ depende del coeficiente modificado y además de otro coeficiente gaussiano independiente con varianza $v>0$, su densidad está acotada por $1/\sqrt{2\pi v}$. La singularidad desaparece por convolución. La solución es descomponer $f=w+ze$ con $w$ independiente de $z$ y permitir que la ley de $z$ **dependa de $w$**: basta igualar los momentos en cada fibra.

**K2.** Dos leyes simétricas junto al empate, $|t|^{-0{,}7}$ y constante, comparten la regla óptima «seguir el signo». Su precio es 1 (tabla de fases, `e1c_phase.json`). El índice que decide es $d(P)=(\alpha_--\alpha_+)/2$.

**K3.** La pareja K tiene densidad continua, acotada y de soporte compacto, y precio certificado mayor que 5 con $n=10^4$. No contradice a Kato: su Corolario 7.3 da $R=o(1/n)$ en ese caso, porque su constante vale cero, y no habla del cociente.

**K4.** Si en A ningún deterioro es pequeño y en B ninguna mejora lo es, cada oráculo se equivoca con probabilidad $e^{-cn}$ y cualquier política ciega, con probabilidad constante. Fuera del rango de las raíces de $h_{m+1}$ el cociente puede ser incluso infinito: hay leyes de la clase con riesgo de oráculo cero. Por eso el resultado central se enuncia en **riesgo absoluto**, no en cociente.

**K5.** Para $f(x)=zx-x^2$ en $[-1,1]$ el máximo se mueve de forma continua, y el peor riesgo sobre $\mathcal M_{2m}$ es $\asymp1/n$, no $n^{-1/2}$ (`e1g_kink.json`). Basta con que $z\mapsto\sup_x f(x)$ tenga un quiebro. En familias de un parámetro sin quiebro el riesgo es $o(n^{-1/2})$, y $O(1/n)$ si la derivada es lipschitziana, así que ahí el quiebro es también necesario (Proposición 1.6 de THEORY).

**K6.** Las parejas P, S y K dan el mismo precio con 2, 4 y 6 momentos, en todas las cifras calculadas. El precio solo ve la forma local junto al empate, y los momentos no la fijan.

**K7.** La regla del signo, límite de la del GP, alcanza la constante minimax en riesgo absoluto. La obstrucción es de **información**, no del algoritmo. El GP sí queda peor que el minimax en *cociente* cuando una población es equilibrada y la otra no (pareja S: 6,31 frente a 1,61 con $n=10^4$).

**K8.** Con $2m=4$ el óptimo es 13,3 en la pareja O y 16,5 en la S; con $2m=6$, 20,1 y 33,6. No hay función de $m$ que lo recoja.

**K9.** $(1-\varepsilon)\delta_0+\varepsilon N(0,1)$ tiene varianza $\varepsilon$ y curtosis $3/\varepsilon$, así que sale de $\mathcal M_{2m}(\mu,K)$. Como $\mathcal M_{2m}$ es convexa, se diluye con una ley $C$ de la propia clase cuyos márgenes estén lejos del empate.

**K10.** Condicionado a que un dato exacto caiga en un intervalo pequeño $I$, existe una ley de la clase con fallo seguro en $I$: la perturbación de los momentos es del orden de la probabilidad de $I$ y se compensa fuera. El supremo puntual es 1 y no informa.

**K11.** El Teorema 1 de *SafeOpt* supone norma RKHS acotada, hipótesis que las leyes de aquí no cumplen. *Unscented BO* promedia sobre puntos sigma y no devuelve probabilidades. Lo refutable es construir una cola gaussiana con esos mismos momentos.

**K12.** En $z=0$ con $m$ impar, o en $z=1$ con $m=2$, un nodo de la representación canónica se va a infinito. Está recogido en `tests/test_phase1.py`.

**K13.** Con una lectura de validación $v_L$ es de orden 1 y la garantía exige $T\gg n^{1+\bar\alpha}$. En los pilotos no había mejora ni con $T=10^5$. Con $n$ lecturas basta $T\gg n^{\bar\alpha-\alpha_{\min}/2}$ (Teorema 5.1(c)).

**K14.** Son las hipótesis H6 y H7 del protocolo sellado. El detalle está en [PHASE4_RESULTS.md](PHASE4_RESULTS.md).

## Acotaciones menores

- **Dependencia de $n$.** La cota $n^{-1/2}$ es un supremo sobre la clase para cada $n$. Para una ley **fija** el riesgo es $o(n^{-1/2})$, aunque puede acercarse cuanto se quiera: $n^{-(1+\alpha)/2}$ con $\alpha\downarrow0$.
- **Ruido Student-$t$.** El trabajo de AISTATS 2018 robustifica la verosimilitud del ruido, no el prior. No se usa como ejemplo de prior elíptico.
- **Proceso Student-$t$.** Su media posterior tiene la misma forma que la del GP con el mismo kernel. En el juego del margen con el diseño fijado recomienda lo mismo, así que no aporta una fila nueva a las tablas.

# Auditoría matemática adversarial

Se revisó `THEORY.md` línea a línea buscando el paso que falla. Resultado: **ningún teorema cae, y trece pasos necesitaron corrección o una hipótesis explícita**. Todas las correcciones ya están en el texto.

La auditoría la hizo el mismo sistema que escribió las pruebas. No sustituye la lectura de un especialista externo.

## 1. Correcciones aplicadas

| # | Dónde | Qué fallaba | Corrección |
|---|---|---|---|
| A1 | Teorema 1.4 | Si $h_m(z^*\pm\varepsilon)=0$ no hay ley con masa $\lambda_m$ en ese punto. El desplazamiento «solo del átomo elegido» rompía la simetría que usa el Lema 1.3 | Se desplazan **los dos átomos y el centro** la misma cantidad $\delta_k(w)$, y se pasa al límite con Fatou |
| A2 | Proposición 1.6 | Se decía que sin quiebro el riesgo es $O(1/n)$. Falso si $M_w'$ es continua y no lipschitziana | Sin quiebro, $o(n^{-1/2})$; $O(1/n)$ solo con $M_w'$ lipschitziana |
| A3 | Lema 2.1 | Se usaba continuidad del umbral en el peso, sin probarla | No hace falta: basta convexidad, compacidad y unicidad de la regla de Bayes |
| A4 | Lema 2.1 | Los cocientes no están definidos si $R_n^*=0$ | Hipótesis $R_n^*(A),R_n^*(B)>0$ |
| A5 | Lema 2.2 | El control del error se daba por continuidad, sin acotar el término de la moda | Integración por partes a cada lado de la moda, con cota en ambos extremos |
| A6 | Teorema 2.3, IV | La optimalidad de $\tau=0$ con simetría local citaba un lema para priors finitos, y el problema límite tiene medida infinita | Derivada explícita, con el signo de $\tau$ |
| A7 | Proposición 2.5 | «Para todo $x_0$». Si $x_0$ no tiene varianza máxima, leer en otro punto puede informar más, y el juego del margen no es equivalente | Se restringe a $x_0$ de varianza máxima. La 2.6 sí vale para todo $x_0$ |
| A8 | Teorema 3.1(b) | Con leyes mutuamente singulares, $C(s)/s$ puede no tener máximo | Hipótesis: soportes a distancia cero. Se prueba $C(s)=o(s)$ |
| A9 | Teorema 4.1(b) | El enunciado estaba mal cuantificado («para casi toda $w$ existe una ley») y fallaba si $\zeta$ es constante | Una sola ley; se excluye el caso $f(x^*)\perp f|_S$, cubierto por (a) |
| A10 | Teorema 5.1(b) | La primera versión daba $8\sqrt{v/T}$ con $v=\mathbb E y'^2$, dominado por tareas fáciles: garantía cierta e inútil ($T\gg n^{1+\bar\alpha}$). Los pilotos de la Fase 4 lo confirmaron | Cota localizada con $v_L$, y consistencia frente al oráculo en (c) |
| A11 | Teorema 2.3, umbrales lejanos | Se decía que el factor «diverge» para $\lvert\tau\rvert>C\sqrt{\log n}$. Si $d(P)\ne0$ solo es tan grande como se quiera al crecer $C$ | Enunciado corregido; el argumento no cambia |
| A12 | Proposición 1.7, lectura | Se daba la cota $n^{-1/2}$ en $\mathcal X$ general sin decir que la tasa bajo $G$ en $\mathcal X$ infinito es desconocida. Hallado al hacer de revisor en la Fase 5 | Corolario 1.8: la brecha se demuestra en conjuntos finitos. Límite explícito en el resto |
| A13 | Teorema 3.1(b), existencia de $s^*$ | El enunciado admitía $A\ne B$ cualesquiera, pero la prueba usa que coinciden los momentos bajos. Con medias distintas es falso: $C(s)/s$ decrece y no hay óptimo positivo. Hallado al releer como revisor para el control de calidad | Hipótesis $A,B\in\mathcal M_{2m}$ y contraejemplo. Las parejas y las cifras no cambian: todas están en la clase |

## 2. Puntos que pedía la especificación

**Integrabilidad de colas.** $\mathcal M_{2m}$ exige momentos finitos hasta $2m\ge2$, así que $\mathbb E|\Delta|<\infty$ siempre. En el Lema 1.1, cada término es producto de una función de $w$ con todos los momentos y de $\mathbb E[|Z'|^{k}\mid w]$, $k\le2m$, acotado por $1+\mathbb E[(Z')^{2m}\mid w]=1+(2m-1)!!$, que no depende de $w$. En el Corolario 1.5(a) la cola $|z-z_0|>\rho$ se acota con $\mathbb E|Z-z_0|\le\sqrt{1+z_0^2}$, uniforme en la clase.

**Convergencia dominada.** Se usa en tres sitios. En 1.4 se sustituyó por Fatou, que no pide dominante. En 1.6 domina $|g|\sup\omega$. En 1.5(c) domina $v\Phi(-v)\phi(0)$.

**Intercambio de límite y supremo.** El Corolario 1.5(a) no intercambia nada: acota el supremo para cada $n$ y $\rho$, toma $n\to\infty$ y después $\rho\to0$. La cota polinómica es uniforme en la clase.

**Neyman–Pearson con políticas adaptativas.** El Lema 1.2 no aplica Neyman–Pearson a la trayectoria, cuyo cociente de verosimilitudes depende del diseño, sino a $n$ normales i.i.d. de las que la trayectoria es función aleatorizada. Condiciones comprobadas:

- $\rho_t$ es función del pasado, luego $Y_t$ es independiente de $\rho_t$.
- El mecanismo no depende de $z$, solo de $w$, que se revela.
- $|\rho_t|\le1$, y si $\rho_t=0$ la lectura no informa y el lema sigue valiendo.
- Vale igual si $n$ es aleatorio pero acotado por el presupuesto.
- **No** vale si la varianza del ruido depende de $x$ o de $f$. No se afirma.

**Exactitud de las constantes.** `results/arb_certificates.json` encierra cada constante con radio menor que $10^{-11}$:

| Constante | Valor certificado `[ARB]` |
|---|---|
| $t_*$ | $0{,}751791524693\ldots$ |
| $c_*=t_*\Phi(-t_*)$ | $0{,}169971207479\ldots$ |
| $\int_0^\infty v\Phi(-v)dv$ | $1/4$ |
| $c^*(2m,\,0{,}01)$ para $2m=2,4,6$ | $0{,}15596$; $0{,}06194$; $0{,}04675$ |

Los 60 suelos del precio son válidos. El suelo divide por un **techo** de $R_n^*$, el riesgo de una regla explícita, así que el error va en la dirección segura.

## 3. Ataques que no prosperaron

| Ataque | Comprobación | Resultado |
|---|---|---|
| La reducción del Lema 1.2 cambia la ley de la trayectoria si el diseño depende del pasado | Simulación con $2\cdot10^5$ trayectorias y diseño muy adaptativo; medias, segundos momentos y frecuencias | Coinciden |
| La constante $c_*$ no es la buena | Riesgo de Bayes exacto del prior de la prueba para $m=1,2,3,6,11$ y $n$ hasta $10^6$ | Nunca por debajo de la cota; a menos del 2 % de $c_*\lambda_m(z_0)/\sqrt n$ |
| Los átomos extra de las leyes canónicas estropean el límite | Mismo cálculo, incluye todos los átomos | No: su aportación es exponencialmente pequeña |
| $P_{\rm fail}$ no conserva momentos conjuntos, solo marginales | Todos los momentos conjuntos de $(f_1,f_2,f^*)$ hasta orden 2, 4 y 6 | Error menor que $2\cdot10^{-6}$ |
| El fallo dado $D_n$ no es $\mathbb E[\Lambda_m(\zeta)\mid D_n]$ con ruido | Posterior directa frente a la fórmula | Coinciden a $10^{-6}$ |
| La barrera $(1-\mathrm{TV})$ falla con reglas que dependen del historial | Óptimo exacto por programación lineal con historial binario | Se cumple en los cuatro casos |
| La cota $8\sqrt{v_L/T}$ es falsa para leyes singulares | Cuatro leyes, $T=100$ y $3000$, con $L$ finito e infinito | Se cumple con holgura |

Estas pruebas están en `tests/test_theory.py`.

## 4. Límites de los enunciados

1. **La información del oráculo.** En 1.4 se revela $w$. Eso hace válida la cota, pero para el arrepentimiento simple con dominios grandes la vuelve holgada: la política real no conoce $w$. En los experimentos, la mejor política queda entre 1,4 y 2,2 veces por encima del suelo.
2. **Supremo para cada $n$.** La ley más desfavorable depende de $n$. Para una ley fija el riesgo es $o(n^{-1/2})$.
3. **$\lambda_m$ decrece.** La cota absoluta pierde un factor $m^{-1/2}$. No es «inmune» al número de momentos; lo es el **exponente** de $n$ mientras $m\lesssim ns^2/\sigma^2$.
4. **El Teorema 5.1 no es fino.** Da consistencia frente al oráculo con $T\gg n^{\bar\alpha-\alpha_{\min}/2}$, pero no se demuestra que ese exponente sea óptimo.
5. **Resultados externos usados sin reprobar:** existencia y extremalidad de las representaciones canónicas (Chebyshev, Markov, Stieltjes), $\lambda_m\asymp m^{-1/2}$ (Szegő), exponente de Chernoff, Lema 9 de Wu y Yang, y universalidad de Matérn y RBF.

## Dictamen

Los cinco teoremas quedan en pie con las hipótesis escritas. Se puede pasar a la Fase 3.

# Auditoría de prioridad (Fase 0)

Fecha: 23-12-2026. Amplía `informe/PRECEDENTES.md` de `BO_SINGULAR` @ `d3ddf02`. No es una revisión sistemática.

**Cómo leer la columna «Leído».** Dice qué se abrió de verdad en esta auditoría. «Metadatos» significa que solo se comprobó título, año, revista y DOI. Project Euclid devuelve una página de protección contra robots, así que Brown–Low y Donoho–Liu–MacGibbon siguen sin leerse en original.

Etiquetas: `[CONOCIDO]` resultado publicado; `[CONJ]` afirmación de este proyecto aún sin prueba.

## 1. Estadística: qué está ya hecho

| Referencia | Qué contiene | Qué no contiene | Leído |
|---|---|---|---|
| Pinsker (1980), *Problemy Peredachi Informatsii* | `[CONOCIDO]` Minimax lineal asintótico en elipsoides con pérdida $L^2$; el prior gaussiano es asintóticamente menos favorable | Nada sobre pérdidas de decisión ni priors con momentos fijados | Metadatos |
| Donoho, Liu y MacGibbon (1990), [doi](https://doi.org/10.1214/aos/1176347758) | `[CONOCIDO]` Minimax lineal frente a minimax en hiperrectángulos y cuerpos ortosimétricos | Igual | Metadatos |
| Brown y Low (1996), [doi](https://doi.org/10.1214/aos/1032181166) | `[CONOCIDO]` Desigualdad de riesgo restringido con dos puntos, error cuadrático | Ponderación por un prior | Metadatos; lo conozco a través de Duchi–Ruan |
| Duchi y Ruan, [1804.08116](https://arxiv.org/abs/1804.08116) | `[CONOCIDO]` Teo. 1: si $R(\hat\theta,P_0)\le\delta$ entonces $R(\hat\theta,P_1)\ge(\Delta^{1/2}-(\rho\,\delta)^{1/2})_+^2$, por Cauchy–Schwarz | Los autores avisan de que no siempre da constantes agudas | §§1–2 |
| Cai y Low (2011), [1105.3039](https://arxiv.org/abs/1105.3039) | `[CONOCIDO]` Lema 1: dos priors en $[-1,1]$ con $k$ momentos iguales, construidos con **Hahn–Banach y Riesz**. Atribuyen el argumento a Lepski, Nemirovski y Spokoiny (1999) | Dimensión infinita; igualar los momentos de un proceso gaussiano; pérdidas de decisión | Lema 1 y §8 |
| Diakonikolas, Kane y Stewart, [1611.03473](https://arxiv.org/abs/1611.03473) | `[CONOCIDO]` Cond. 3.2 y Prop. 3.3: ley en $\mathbb R$ que iguala $m$ momentos de $N(0,1)$, escondida en una dirección de $\mathbb R^n$ | Usan independencia con el resto de direcciones y obtienen cotas SQ, no de riesgo de Bayes | Fragmentos de §1 y enunciados de §3 |
| Wu y Yang, [1807.07237](https://arxiv.org/abs/1807.07237) | `[CONOCIDO]` Lema 9: $\chi^2(\nu*N\Vert\nu'*N)\le e^{\sigma^2/2}\sum_j(\Delta m_j)^2/j!$ | Reparto entre tareas y repeticiones | Enunciado del Lema 9 |
| Bandeira et al., [1712.10163](https://arxiv.org/abs/1712.10163) | `[CONOCIDO]` Teo. 2.15–2.16: si coinciden los momentos hasta $d-1$ hacen falta $\Theta(\sigma^{2d})$ muestras | Coste de decisión | Enunciados de los Teo. 2.15 y 2.16 |
| Katsevich y Bandeira, [2006.15202](https://arxiv.org/abs/2006.15202) | `[CONOCIDO]` Expansión a baja señal para mezclas de soporte compacto | Igual | Fragmentos de §2 |
| Kato, [2506.24007](https://arxiv.org/abs/2506.24007) | `[CONOCIDO]` Cor. 7.3: con densidad **acotada y uniformemente continua** (Hip. 7.1), una política sin prior alcanza la constante de Bayes a orden $1/T$ | Véase §3 | §7 entera |
| Komiyama et al., [2111.09885](https://arxiv.org/abs/2111.09885) | `[CONOCIDO]` Arrepentimiento simple bayesiano $\Theta(1/T)$ con densidades condicionales uniformemente continuas | Su Ejemplo 3 (prior que depende de $T$) sale de la hipótesis | Hip. 1 y Ejemplos 1 y 3 |
| Simchowitz et al., [2107.01509](https://arxiv.org/abs/2107.01509) | `[CONOCIDO]` Exceso acotado por $\mathrm{TV}\cdot H^2$ y cota inferior del mismo orden | Aquí la TV entre los priors es constante | Fragmentos de §§1 y 3 |
| Watanabe, [1004.2316](https://arxiv.org/abs/1004.2316) | `[CONOCIDO]` El umbral log-canónico real $\lambda$ gobierna la validación cruzada bayesiana ($2\lambda/n$). La ley de volúmenes $t^{\lambda}(\log 1/t)^{m-1}$ es de su libro de 2009, no leído | Signo del margen, decisión | Resumen |

## 2. Precedentes que la especificación no citaba y que hay que citar

Estos cambian lo que se puede anunciar como nuevo.

| Referencia | Por qué importa |
|---|---|
| **Γ-minimax.** Robbins; Vidakovic (2000), [doi](https://doi.org/10.1007/978-1-4612-1306-2_13); Noubiap y Seidel (2001), [doi](https://doi.org/10.1214/aos/1013699995); Qiu y Luedtke, [2012.05465](https://arxiv.org/abs/2012.05465) | $\mathcal P_n^{(2m)}$ es un problema Γ-minimax con criterio de **cociente** y Γ definida por momentos. El marco es `[CONOCIDO]`. Lo propio puede ser el valor, no la definición |
| **Desigualdades óptimas con momentos.** Chebyshev, Markov, Stieltjes; Krein y Nudel'man (1977); Bertsimas y Popescu (2005), [doi](https://doi.org/10.1137/s1052623401399903) | La cota aguda del Teorema 4 en su forma marginal es **clásica**, y su cálculo por SDP también |
| Kirschner et al., [2002.09038](https://arxiv.org/abs/2002.09038); Inatsu et al., [2201.13112](https://arxiv.org/abs/2201.13112) | Optimización bayesiana robusta en distribución y con restricciones de probabilidad. Modelan incertidumbre del contexto, no del prior de $f$ |
| Wang, Kim y Kaelbling, [1811.09558](https://arxiv.org/abs/1811.09558) | Aprenden media y kernel con tareas previas: justo la clase de método que aquí queda ciega |

Leído de esta tabla: resúmenes o fragmentos de búsqueda, también Kirschner. Los libros y los artículos de pago, solo metadatos.

## 3. La lectura exacta de Kato

Su resultado es $T\cdot R\to C^{\mathrm{Bayes}}$. El **cociente** con el oráculo tiende a 1 solo si $C^{\mathrm{Bayes}}>0$, es decir, si la densidad no se anula en el conjunto de empates. Si se anula, el teorema dice $R=o(1/T)$ y no dice nada del cociente.

Consecuencia para el Descubrimiento 2: la frontera no tiene por qué ser «densidad acotada frente a singular». Es una hipótesis que la Fase 1 debe contrastar. `[CONJ]`

## 4. Optimización bayesiana: qué supone cada trabajo

La comparación debe apoyarse en lo que los artículos afirman, no en una versión simplificada.

| Trabajo | Qué supone o devuelve | Precaución al comparar | Leído |
|---|---|---|---|
| Martínez-Cantín, *BayesOpt*, JMLR 2014, [1405.7430](https://arxiv.org/abs/1405.7430) | Biblioteca con GP y procesos Student-$t$ | Es software: no promete nada bajo priors no gaussianos | Resumen |
| Martínez-Cantín, [1506.02080](https://arxiv.org/abs/1506.02080); *Adaptive kernels*, ICRA 2017, [doi](https://doi.org/10.1109/icra.2017.7989380); *Funneled BO*, IEEE Trans. Cybern., [doi](https://doi.org/10.1109/tcyb.2018.2805695) | Kernels no estacionarios. OpenAlex fecha *Funneled BO* en 2018 (publicación en línea) | Atacan la elección del kernel. El fenómeno de aquí es ortogonal, no los contradice | Resumen e introducción del primero; el resto, metadatos |
| Martínez-Cantín, Tee y McCourt, AISTATS 2018, [1712.04567](https://arxiv.org/abs/1712.04567) | Verosimilitud Student-$t$ para **ruido de observación** atípico | No es un prior sobre $f$. No se puede presentar como intento de modelar la cola del prior | Resumen |
| Nogueira et al., IROS 2016, [1603.02038](https://arxiv.org/abs/1603.02038) | Media de la adquisición sobre puntos sigma (UEI) y del GP (UO) | **No emite un certificado de probabilidad.** Lo que se puede contrastar es una cola gaussiana construida con los mismos momentos | §3 entera |
| García-Lechuz Sierra et al., RA-L 2024, [doi](https://doi.org/10.1109/lra.2024.3475914), [2410.18237](https://arxiv.org/abs/2410.18237) | Agarre robusto con mano sensorizada | Sin comprobar si usa la transformada *unscented* | Metadatos |
| García-Barcos y Martínez-Cantín, IJCAI 2019, [1902.09992](https://arxiv.org/abs/1902.09992); *Entropy* 27(1):58, 2025 | Muestreo de la adquisición | Con posterior GP exacto dependen solo de $(\mu,K)$ | Resumen |
| Shah, Wilson y Ghahramani, [1402.4306](https://arxiv.org/abs/1402.4306) | Procesos Student-$t$, familia elíptica | Un TP **no** pertenece a $\mathcal M_4$: su curtosis es distinta de 3. Entra como política ciega, no como verdad | Fragmentos de §§1–2 |
| Berkenkamp et al., *SafeOpt*, [1602.04450](https://arxiv.org/abs/1602.04450), Mach. Learn. 2021 | Teo. 1: garantía para $f$ con **norma RKHS acotada** y ruido sub-gaussiano | La garantía es **frecuentista** y no se viola aquí: una muestra del prior no tiene norma RKHS acotada en general. Solo cabe criticar la lectura bayesiana de sus intervalos | Enunciado del Teo. 1 y fragmentos |
| Snoek et al., [1402.0929](https://arxiv.org/abs/1402.0929) | *Warping* biyectivo con CDF Beta | Encaja con la invariancia por homeomorfismo | Fragmentos |

## 5. Dictamen por candidato

| Candidato | Parte ya conocida | Lo que podría ser propio | Riesgo principal para la Fase 1 |
|---|---|---|---|
| 1A, existencia en $\mathcal M_{2m}(\mu,K)$ | Igualar momentos por dualidad (Lepski et al., Cai–Low); direcciones ocultas (Diakonikolas et al.) | Hacerlo en $C(\mathcal X)$, para todo kernel, y con cualquier ley local del margen | **Inyectar la ley singular en un coeficiente de Karhunen–Loève independiente no basta:** el resto gaussiano la suaviza |
| 1B, divergencia para toda política | Tasa de dos puntos (Brown–Low, Duchi–Ruan); Teoremas F y S de `BO_SINGULAR` | El orden exacto sobre la clase completa | El cociente puede ser infinito o exponencial por razones triviales si el oráculo no se equivoca nunca |
| 1B.3, *warping* | Es una biyección: trivial | Nada. Presentarlo como observación | Ninguno |
| 2, frontera con Kato | Kato; Komiyama | Clasificación completa por exponentes laterales | La condición $\alpha_A\ne\alpha_B$ puede no ser la correcta |
| 3, meta-aprendizaje | $\sigma^{2d}$ (Bandeira); $\chi^2$ (Wu–Yang) | Ley de asignación $k^*$ y efecto en pérdida de decisión | Tratar $k$ como continuo; pares sin tercer momento |
| 4, ceguera de seguridad | **La cota marginal es clásica** | Que se alcance para todo kernel y todos los datos a la vez; el decaimiento con $m$ | Confundir la cota a priori con la posterior |
| 5, `SING-EB-BO` | Bayes empírico; mezcla jerárquica óptima (Corolario V de `BO_SINGULAR`) | Garantía de cociente | Que una mezcla de dos priors baste y el método sobre |

**Riesgo editorial transversal.** La especificación pide un tono sin personalismos. Por eso el artículo debe presentar los cinco pilares como *una clase de políticas* (las que dependen solo de momentos hasta $2m$) y no como la obra de un autor.

## 6. Dictamen de la Fase 0

**Cerrada, con paso a la Fase 1.** No se ha encontrado ningún trabajo que contenga los candidatos 1A en dimensión infinita, 1B, 2 o la ley de asignación de 3. Sí se han encontrado tres recortes obligatorios: el marco Γ-minimax, la cota de Chebyshev–Markov–Stieltjes y el alcance real de *SafeOpt* y *Unscented BO*.

Pendiente antes de afirmar prioridad por escrito, y solo lo puede hacer una persona con acceso:

1. Brown y Low (1996), Donoho, Liu y MacGibbon (1990) y Pinsker (1980) en original.
2. Johns y Van Ryzin (1972), Karunamuni (1996) y Liang (2000), que `BO_SINGULAR` ya dejó pendientes.
3. Krein y Nudel'man (1977), para la numeración exacta de los teoremas que se citen.
4. García-Lechuz Sierra et al. (2024) completo.

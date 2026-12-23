# Teoría: enunciados y demostraciones

Etiquetas: `[DEM]` demostrado aquí; `[CONOCIDO]` resultado clásico citado; `[NUM]` apoyo numérico. La correspondencia con Lean está en `LEAN_STATUS.md`.

## 0. Marco

$\mathcal X$ es un espacio métrico compacto y $G=GP(\mu,K)$ una ley gaussiana sobre $C(\mathcal X)$. Se supone que existe, es decir, que el proceso tiene versión continua; la continuidad de $K$ sola no lo garantiza. $\mathcal M_{2m}(\mu,K)$ es el conjunto de leyes $P$ sobre $C(\mathcal X)$ con
$$\mathbb E_P[f(x_1)\cdots f(x_r)]=\mathbb E_G[f(x_1)\cdots f(x_r)],\qquad 1\le r\le 2m,\ x_i\in\mathcal X.$$
$\mathcal M_{2m}$ sin argumentos es la clase análoga de leyes en $\mathbb R$ con los momentos $0,\dots,2m$ de $N(0,1)$.

**Observaciones.** $y_t=f(x_t)+\sigma\varepsilon_t$, con $\varepsilon_t$ i.i.d. $N(0,1)$ y $x_t$ función del pasado y de una aleatorización propia. Al final se elige $d\in\mathcal D$.

**Pérdida.** Hay un pago $u(d,f)$ **afín en $f$** y la pérdida es $\sup_{d'}u(d',f)-u(d,f)$. Cubre tres casos:

| Problema | $\mathcal D$ | $u(d,f)$ |
|---|---|---|
| Despliegue de $x_0$ con umbral $\tau$ | $\{0,1\}$ | $d\,(f(x_0)-\tau)$ |
| Arrepentimiento simple | $\mathcal X$ | $f(d)$ |
| Objetivo robusto con ruido de entrada $\xi$ | $\mathcal X$ | $\mathbb E_\xi f(d+\xi)$ |

$R_n(P,\pi)$ es el riesgo de Bayes y $R_n^*(P)=\inf_\pi R_n(P,\pi)$.

**Hermite.** $h_j$ son los polinomios de Hermite ortonormales en $L^2(\phi)$ y
$$\lambda_m(z)=\Big(\sum_{j=0}^m h_j(z)^2\Big)^{-1}.$$
**(CMS)** `[CONOCIDO]` (Chebyshev, Markov, Stieltjes; Krein y Nudel'man).
(i) $P\{z\}\le\lambda_m(z)$ para toda $P\in\mathcal M_{2m}$. (ii) Si $h_m(z)\ne0$ hay una única ley $\mathrm{can}_z\in\mathcal M_{2m}$ con $m+1$ átomos, uno de ellos $z$, con masa $\lambda_m(z)$; los átomos son las raíces de $He_{m+1}+b\,He_m$, con $b$ fijado por $z$. (iii) $\sup_{P\in\mathcal M_{2m}}P(-\infty,z]=\Lambda_m(z):=\mathrm{can}_z(-\infty,z]$ y $|P(-\infty,z]-\Phi(z)|\le\lambda_m(z)$.

La parte (i) es inmediata: $p(x)=\lambda_m(z)^2\big(\sum_jh_j(z)h_j(x)\big)^2\ge0$ tiene grado $2m$, $p(z)=1$ y $\mathbb E_Pp=\mathbb E_Gp=\lambda_m(z)$.

**Constante.** $c_*=\max_{t>0}t\,\Phi(-t)=0{,}16997\ldots$, alcanzada en $t_*\approx0{,}7518$.

---

## 1. Teorema 1: Anti-Pinsker

### Lema 1.1 (fibras). `[DEM]`

> Sea $f=w+Ze$ bajo $G$, con $e\in C(\mathcal X)$ fijo, $Z\sim N(0,1)$ y $w$ independiente de $Z$. Si $\kappa(w,\cdot)$ es un núcleo medible con valores en $\mathcal M_{2m}$, la ley de $w+Z'e$ con $Z'\mid w\sim\kappa(w,\cdot)$ está en $\mathcal M_{2m}(\mu,K)$.

*Prueba.* Para $r\le2m$, $\prod_{i\le r}(w(x_i)+Z'e(x_i))=\sum_{S}\prod_{i\notin S}w(x_i)\prod_{i\in S}e(x_i)\,(Z')^{|S|}$. Al condicionar en $w$, $\mathbb E[(Z')^{|S|}\mid w]$ es el momento gaussiano de orden $|S|\le2m$, que no depende de $w$. Todos los términos son integrables porque $w$ es gaussiano y los momentos pares de orden $\le2m$ dominan a los demás. $\square$

La descomposición existe para cualquier funcional lineal continuo $\ell$ con $\mathrm{Var}_G\,\ell(f)=s^2>0$: se toma $Z=(\ell(f)-\mathbb E\ell(f))/s$, $e(x)=\mathrm{Cov}_G(f(x),Z)$ y $w=f-Ze$. Como $(w,Z)$ es conjuntamente gaussiano y no correlacionado, es independiente. **No se usa nada más de $K$**: ni estacionariedad, ni rango, ni forma.

### Lema 1.2 (reducción de Blackwell). `[DEM]`

> Fijado $w$, toda la trayectoria de una política adaptativa bajo $f=w+ze$ es una función aleatorizada, con mecanismo **independiente de $z$**, de $n$ variables i.i.d. $N(z\|e\|_\infty,\sigma^2)$. En particular, para todo suceso final $A$ y $z<z'$,
> $$\Pr_{z'}(A)\le\Phi\big(\Phi^{-1}(\Pr_z(A))+\sqrt n\,(z'-z)\|e\|_\infty/\sigma\big).$$

*Prueba.* Sea $\rho_t=e(x_t)/\|e\|_\infty\in[-1,1]$, función del pasado, e $Y_t\sim N(z\|e\|_\infty,\sigma^2)$ i.i.d. Se define $y_t=w(x_t)+\rho_tY_t+\sqrt{1-\rho_t^2}\,\sigma\varepsilon'_t$. Dado el pasado, $y_t\sim N(w(x_t)+ze(x_t),\sigma^2)$, la ley correcta. Por inducción, la trayectoria tiene la ley conjunta correcta para todo $z$. Neyman–Pearson con el estadístico suficiente $\bar Y$ da la desigualdad. $\square$

*Atribución.* La simulación para dos puntos es de `BO_SINGULAR` §4.1. Aquí se usa para toda la familia a la vez.

### Lema 1.3 (segunda diferencia). `[DEM]`

> Sean $M_w(z)=\sup_du(d,w+ze)$ y $r_z(d)=M_w(z)-u(d,w+ze)$. $M_w$ es convexa y, para toda $d$ y $\varepsilon>0$,
> $$r_{z+\varepsilon}(d)+r_{z-\varepsilon}(d)\ \ge\ M_w(z+\varepsilon)+M_w(z-\varepsilon)-2M_w(z)\ \ge\ J_w(z)\,\varepsilon,\qquad J_w(z)=M_w'(z^+)-M_w'(z^-).$$

*Prueba.* $M_w$ es supremo de funciones afines de $z$. Como $u$ es afín, $u(d,w+(z+\varepsilon)e)+u(d,w+(z-\varepsilon)e)=2u(d,w+ze)\le2M_w(z)$. Lo segundo es convexidad: $M_w(z\pm\varepsilon)\ge M_w(z)\pm\varepsilon M_w'(z^\pm)$. $\square$

$J_w(z)>0$ significa que en $z$ hay dos decisiones óptimas con pendientes distintas: el óptimo **salta**.

### Teorema 1.4 (cota inferior universal). `[DEM]`

> Para todo $n,m\ge1$, $t>0$, con $\varepsilon=t\sigma/(\sqrt n\|e\|_\infty)$, y toda elección medible $z^*(w)$,
> $$\sup_{P\in\mathcal M_{2m}(\mu,K)}R_n^*(P)\ \ge\ \frac{\sigma}{\sqrt n\,\|e\|_\infty}\;t\,\Phi(-t)\;\mathbb E_w\Big[J_w(z^*)\min\{\lambda_m(z^*+\varepsilon),\lambda_m(z^*-\varepsilon)\}\Big].$$

*Prueba.* Supóngase primero $h_m(z^*\pm\varepsilon)\ne0$ c.s. Sea $\kappa(w,\cdot)=\frac12\mathrm{can}_{z^*+\varepsilon}+\frac12\mathrm{can}_{z^*-\varepsilon}$, que está en $\mathcal M_{2m}$ por convexidad; por el Lema 1.1 la ley resultante está en la clase. Se revela $w$ a la política, lo que solo puede ayudarla. Dado $w$, cada punto $z^*\pm\varepsilon$ tiene masa al menos $\frac12\lambda$, con $\lambda$ el mínimo del enunciado, y las pérdidas en otros átomos son $\ge0$. Si $Q_\pm$ son las leyes de $d$ bajo $z^*\pm\varepsilon$, el Lema 1.3 da
$$\int r_{+}dQ_++\int r_-dQ_-\ \ge\int(r_++r_-)\,d(Q_+\wedge Q_-)\ \ge J_w(z^*)\,\varepsilon\,\big(1-\mathrm{TV}(Q_+,Q_-)\big).$$
Por el Lema 1.2, $\mathrm{TV}(Q_+,Q_-)\le2\Phi(t)-1$, luego $1-\mathrm{TV}\ge2\Phi(-t)$. Multiplicar por $\frac12\lambda$ e integrar en $w$. 

*Caso general.* Para $k\ge1$ sea $\delta_k(w)$ el primer elemento de $\{1/k,1/(k+1),\dots\}$ tal que $h_m(z^*+\delta_k\pm\varepsilon)\ne0$; existe porque las raíces son finitas y es medible. Se repite el argumento centrado en $z^*+\delta_k$ con la primera desigualdad del Lema 1.3. Cuando $k\to\infty$, la segunda diferencia $M_w(z^*+\delta_k+\varepsilon)+M_w(z^*+\delta_k-\varepsilon)-2M_w(z^*+\delta_k)$ converge a la centrada en $z^*$, que es $\ge J_w(z^*)\varepsilon$, y $\lambda_m$ es continua. El lema de Fatou en $w$ da la cota. $\square$

### Corolario 1.5 (constante exacta y ley a dos escalas). `[DEM]`

> **(a) Despliegue.** Sea $s^2=K(x_0,x_0)=\max_xK(x,x)$ y $z_0=(\tau-\mu(x_0))/s$. Entonces
> $$\lim_{n\to\infty}\sqrt n\,\sup_PR_n^*(P)=\lim_{n\to\infty}\sqrt n\,\inf_\pi\sup_PR_n(P,\pi)=c_*\,\sigma\,\lambda_m(z_0),$$
> con el supremo sobre $\mathcal M_{2m}(\mu,K)$. La regla «leer siempre $x_0$ y desplegar si $\bar y>\tau$» alcanza el valor minimax y **no usa $\mu$, $K$ ni $m$**.
>
> **(b) Dos candidatos.** Si $\mathcal X=\{x_1,x_2\}$ y $K(x_1,x_1)=K(x_2,x_2)$, lo mismo para el arrepentimiento simple con constante $2c_*\sigma\lambda_m(z_0)$, $z_0=-(\mu(x_1)-\mu(x_2))/s$ y $s^2=\mathrm{Var}(f(x_1)-f(x_2))$. La alcanza el reparto a partes iguales.
>
> **(c) El gaussiano no es menos favorable.** $R_n^*(G)=\dfrac{\phi(z_0)\sigma^2}{2sn}(1+o(1))$ en (a), así que
> $$\frac{\sup_PR_n^*(P)}{R_n^*(G)}\sim2c_*\,\frac{\lambda_m(z_0)}{\phi(z_0)}\,\frac{s\sqrt n}\sigma\longrightarrow\infty.$$
>
> **(d) Cuántos momentos harían falta.** Sea $\nu=ns^2/\sigma^2$. Para $|z_0|\le Z$ hay constantes $0<c<C$, que dependen solo de $Z$, tales que para todo $m\ge1$ y $\nu\ge1$
> $$c\,\nu^{-1/2}\big(\nu^{-1/2}+m^{-1/2}\big)\ \le\ \sup_PR^*_n(P)/s\ \le\ C\,\nu^{-1/2}\big(\nu^{-1/2}+m^{-1/2}\big).$$
> Conocer los momentos conjuntos hasta orden $2m$ no mejora el orden $n^{-1/2}$ salvo que $m\gtrsim ns^2/\sigma^2$.

*Prueba de (a).* Cota inferior: $\ell(f)=f(x_0)$ da $e=K(\cdot,x_0)/s$ y $\|e\|_\infty=s$ por Cauchy–Schwarz y maximalidad. Además $M_w(z)=(s(z-z_0))_+$ salvo que $w(x_0)=\mu(x_0)$ es constante, luego $J=s$ en $z_0$. El Teorema 1.4 con $t=t_*$ da $\liminf\ge c_*\sigma\lambda_m(z_0)$. Cota superior: la regla indicada tiene pérdida esperada $V_n(z)=s|z-z_0|\Phi(-\sqrt n\,s|z-z_0|/\sigma)\le c_*\sigma/\sqrt n$. Para $\rho>0$ fijo y $|z-z_0|>\rho$ es $\le s|z-z_0|e^{-n s^2\rho^2/(2\sigma^2)}$. Por tanto
$$\sup_P\mathbb E_PV_n\le\frac{c_*\sigma}{\sqrt n}\sup_{P\in\mathcal M_{2m}}P(|Z-z_0|\le\rho)+Ce^{-cn}.$$
El polinomio $p$ de (CMS)(i) en $z_0$ cumple $p\ge1-\eta(\rho)$ en $|z-z_0|\le\rho$ con $\eta(\rho)\to0$, así que el supremo es $\le\lambda_m(z_0)/(1-\eta(\rho))$. Tomar $n\to\infty$ y luego $\rho\to0$. Como $\sup_PR^*_n\le\inf_\pi\sup_PR_n$, ambos límites coinciden.

*Prueba de (b).* Con $\ell(f)=f(x_1)-f(x_2)$, $e(x_1)=(K_{11}-K_{12})/s=s/2$ y $e(x_2)=-s/2$. Así $\|e\|_\infty=s/2$ y el salto de pendiente de $\max(w_1+zs/2,w_2-zs/2)$ es $J=s$. El Teorema 1.4 da $2c_*\sigma\lambda_m(z_0)$. Con $n/2$ lecturas en cada punto la diferencia de medias es $N(\Delta,4\sigma^2/n)$ y se repite la cota superior de (a) con $2\sigma$.

*Prueba de (c).* En (a), con prior $G$, el riesgo de la regla del signo es $\int s|u|\Phi(-\sqrt n\,s|u|/\sigma)\phi(z_0+u)\,du\sim\phi(z_0)\frac{\sigma^2}{sn}\cdot2\int_0^\infty v\Phi(-v)dv$ y la integral vale $1/4$. El umbral de Bayes difiere del de la regla del signo en $O(n^{-1/2})$ en la escala de $\sqrt n\,\bar y/\sigma$, lo que cambia el riesgo en un factor $1+o(1)$.

*Prueba de (d).* Inferior: $G\in\mathcal M_{2m}(\mu,K)$ y su riesgo es $\ge cs/\nu$; y el Teorema 1.4 con $\lambda_m\ge c\,m^{-1/2}$ en compactos. Superior: por (CMS)(iii), $\sup_PP(|Z-z_0|\le\rho)\le2\phi(0)\rho+2\sup_{|z-z_0|\le1}\lambda_m(z)\le C(\rho+m^{-1/2})$ si $\rho\le1$. Con $v=\sqrt\nu|z-z_0|$, $V_n=s\nu^{-1/2}v\Phi(-v)$. Sumando sobre las capas $k\le v<k+1$ con $k+1\le\sqrt\nu$ resulta $s\nu^{-1/2}\sum_k(k+1)\Phi(-k)\,C((k+1)\nu^{-1/2}+m^{-1/2})$; el resto es exponencialmente pequeño en $\nu$. El hecho $\lambda_m(z)\asymp m^{-1/2}$, uniforme en compactos, es `[CONOCIDO]`: sale de la asintótica de Plancherel–Rotach (Szegő, Teorema 8.22.6), que da $h_j(z)^2+h_{j+1}(z)^2\asymp j^{-1/2}$. $\square$

### Proposición 1.6 (el quiebro es necesario en familias de un parámetro). `[DEM]`

> Sea $w$ determinista, con decisión óptima alcanzada para todo $z$ y pendientes $z\mapsto u(d,w+ze)$ acotadas. Si $M_w$ no tiene quiebros, la política que lee siempre donde $|e|$ es máximo, estima $z$ por la media y decide como si la estimación fuera exacta cumple $\sup R_n=o(n^{-1/2})$, con el supremo sobre **todas** las leyes de $z$. Si además $M_w'$ es lipschitziana de constante $L$, $R_n\le L\sigma^2/(2n\|e\|_\infty^2)$.

*Prueba.* Si $d$ es óptima en $\hat z$, $z\mapsto u(d,w+ze)$ es afín, queda por debajo de $M_w$ y la toca en $\hat z$: es su tangente. Luego $r_z(d)=M_w(z)-M_w(\hat z)-M_w'(\hat z)(z-\hat z)\le\omega(|z-\hat z|)\,|z-\hat z|$, con $\omega$ el módulo de continuidad de $M_w'$. Una función convexa sin quiebros es $C^1$; $M_w'$ es continua, monótona y acotada, y por tanto uniformemente continua, así que $\omega$ es acotada y $\omega(0^+)=0$. Como $\hat z-z=\sigma g/(\sqrt n\|e\|_\infty)$ con $g\sim N(0,1)$, $\sqrt nR_n\le\frac{\sigma}{\|e\|_\infty}\mathbb E[|g|\,\omega(\sigma|g|/(\sqrt n\|e\|_\infty))]\to0$. En el caso lipschitziano $r_z(d)\le\frac L2(z-\hat z)^2$. $\square$

*Ejemplo.* $f(x)=zx-x^2$ en $[-1,1]$: $L=\frac12$, $\|e\|_\infty=1$ y cota $\sigma^2/(4n)$, que coincide con el valor numérico.

### Proposición 1.7 (kernels con soporte total). `[DEM]`

> Si el soporte de $G$ es todo $C(\mathcal X)$ y $\mathcal X$ tiene al menos dos puntos, existe $c(m,\mu,K)>0$ con $\sup_PR_n^*(P)\ge c\,\sigma n^{-1/2}$ para el arrepentimiento simple y todo $n\ge n_0$.

*Prueba.* Sean $x_1\ne x_2$, $\ell(f)=f(x_1)-f(x_2)$, con $e(x_1)-e(x_2)=s>0$. Sean $U_1\ni x_1$ y $U_2\ni x_2$ entornos cerrados disjuntos donde $e\ge a_1$ y $e\le a_2$, con $a_1-a_2\ge s/2$. Sea $f_0\in C(\mathcal X)$ con máximo 1 alcanzado solo en $x_1$ y $x_2$, y $f_0\le1-4\eta$ fuera de $U_1\cup U_2$. Como $\ell(f_0)=0$, la aplicación $f\mapsto w=f-Ze$ lleva entornos de $f_0$ a entornos de $f_0+c_0e$, con $c_0=\mathbb E\ell(f)/s$ constante; por tanto $w$ está con probabilidad positiva a distancia $\le\eta'$ de $f_0+c_0e$. Para esos $w$, $\sup_{U_1}(w+ze)-\sup_{U_2}(w+ze)$ es continua y creciente en $z$ y cambia de signo cerca de $z=-c_0$. En su cero, $z^*(w)$, el supremo se alcanza en $U_1$ y en $U_2$, luego $J_w(z^*)\ge a_1-a_2\ge s/2$. Aplicar el Teorema 1.4. $\square$

Cubre Matérn y RBF en compactos de $\mathbb R^d$ y sus versiones *warped* por homeomorfismos: el soporte de $G$ es la clausura del RKHS (trasladada por $\mu$) y esos kernels son universales `[CONOCIDO]`.

### Corolario 1.8 (conjuntos finitos). `[DEM]`

> Si $\mathcal X$ es finito con $N\ge2$ puntos y $K$ es definida positiva, existen $c,C>0$ con $R_n^*(G)\le C/n$ y $\sup_PR_n^*(P)\ge c/\sqrt n$ para el arrepentimiento simple y $n$ grande. La brecha es al menos de orden $\sqrt n$.

*Prueba.* La cota inferior es 1.7: una gaussiana no degenerada en $\mathbb R^N$ tiene soporte total. Para la superior, se lee cada punto $n'=\lfloor n/N\rfloor$ veces y se elige la mayor media. Con $\Delta=f(x)-f(x')$, $R_n(G)\le\sum_{x\ne x'}\mathbb E[\Delta_+\Phi(-\sqrt{n'/2}\,\Delta_+/\sigma)]$. Cada $\Delta$ tiene densidad acotada por algún $D$, y cada sumando es $\le D\int_0^\infty t\,\Phi(-\sqrt{n'/2}\,t/\sigma)dt=D\sigma^2/(2n')$. $\square$

**Límite.** En $\mathcal X$ infinito solo está la cota inferior. La tasa bajo $G$ no se conoce aquí, y con kernels rugosos podría no ser más rápida que $n^{-1/2}$: entonces 1.7 no mostraría ninguna brecha.

**Observación (*warping*).** Si $\varphi:\mathcal X\to\mathcal X_0$ es homeomorfismo y $K_\varphi(x,x')=K_0(\varphi(x),\varphi(x'))$, la aplicación $f\mapsto f\circ\varphi$ es una biyección entre $\mathcal M_{2m}(\mu,K_0)$ y $\mathcal M_{2m}(\mu\circ\varphi,K_\varphi)$ que transporta políticas y pérdidas. Todas las cantidades coinciden.

---

## 2. Teorema 2: clasificación del precio

**Marco.** Juego del margen: $n$ observaciones de $N(\Delta,1)$, decidir el signo, pérdida $|\Delta|$ si se falla. Por el Lema 1.2 es equivalente, para toda política adaptativa, al despliegue en un $x_0$ de varianza máxima y, cambiando $n$ por $n/4$, a dos candidatos de igual varianza.

### Lema 2.1 (clase completa). `[DEM]`

> Para todo prior con $\mathbb E|\Delta|<\infty$, no concentrado en $\{0\}$, la regla de Bayes es única c.s. y es de umbral: elegir «+» si $\sqrt n\,\bar y>\tau$, con $\tau\in[-\infty,\infty]$. En consecuencia, si $R_n^*(A),R_n^*(B)>0$,
> $$\inf_\pi\max_{P\in\{A,B\}}\frac{R_n(P,\pi)}{R_n^*(P)}=\min_\tau\max_{P\in\{A,B\}}\frac{R_P(\tau)}{R_n^*(P)}.$$

*Prueba.* La regla de Bayes elige «+» si $\mathbb E[\Delta\mid\bar y]>0$. Si el prior no es degenerado, $\frac{d}{d\bar y}\mathbb E[\Delta\mid\bar y]=n\,\mathrm{Var}(\Delta\mid\bar y)>0$; si es $\delta_a$ con $a\ne0$, la regla es constante. En ambos casos el conjunto de empate es nulo. El conjunto de pares $(R_A,R_B)$ de las reglas aleatorizadas es convexo y compacto (compacidad débil-* de los tests). El minimax de los cocientes lo alcanza un punto que es óptimo para alguna combinación $wR_A/R_A^*+(1-w)R_B/R_B^*$ con $w\in[0,1]$, es decir, la regla de Bayes de un prior proporcional a una mezcla de $A$ y $B$. Esa regla es única y de umbral. $\square$

$R_P(\tau)=\int_{\Delta>0}\Delta\,\Phi(\tau-\sqrt n\Delta)\,dP+\int_{\Delta<0}|\Delta|\,\Phi(-\tau-\sqrt n|\Delta|)\,dP$. El primer sumando crece en $\tau$ y el segundo decrece. Es la base del certificado con Arb: en $[\tau_i,\tau_{i+1}]$ se usa el segundo en $\tau_{i+1}$ y el primero en $\tau_i$.

### Lema 2.2 (integrales locales). `[DEM]`

> Sea $F$ con $F(t)=P(0<\Delta\le t)\sim c\,t^\alpha$, $\alpha>0$, y $J_\alpha(\tau)=\alpha\int_0^\infty v^\alpha\Phi(\tau-v)\,dv$. Uniformemente en $|\tau|\le C\sqrt{\log n}$,
> $$\int t\,\Phi(\tau-\sqrt n\,t)\,dF=(1+o(1))\,c\,n^{-(1+\alpha)/2}J_\alpha(\tau).$$
> Además $J_\alpha(\tau)\sim\frac{\alpha}{1+\alpha}\tau^{1+\alpha}$ si $\tau\to\infty$ y $J_\alpha(\tau)\sim\alpha\Gamma(1+\alpha)\,\phi(\tau)|\tau|^{-(2+\alpha)}$ si $\tau\to-\infty$.

*Prueba.* La parte $t>\delta$ es $\le\mathbb E|\Delta|\,\Phi(\tau-\sqrt n\delta)$, menor que cualquier potencia de $n$. En $(0,\delta)$, $|F(t)-ct^\alpha|\le\eta ct^\alpha$ con $\eta\to0$ cuando $\delta\to0$. Sea $g(t)=t\Phi(\tau-\sqrt nt)$, que es log-cóncava y por tanto unimodal. Por partes, el error es a lo sumo $\eta c\int t^\alpha|g'(t)|dt$ más un término de borde despreciable. En la variable $v=\sqrt n\,t$, con $\tilde g=v\Phi(\tau-v)$ y $v_\tau$ su moda, integrar por partes a cada lado de $v_\tau$ da $\int v^\alpha|\tilde g'|\le2v_\tau^\alpha\tilde g(v_\tau)+\alpha\int v^{\alpha-1}\tilde g$. El cociente $v_\tau^\alpha\tilde g(v_\tau)/\int v^{\alpha-1}\tilde g$ es continuo en $\tau$ y está acotado en ambos extremos: si $\tau\to\infty$, $v_\tau\le\tau+1$, $\tilde g(v_\tau)\le v_\tau$ y la integral es $\asymp\tau^{1+\alpha}$; si $\tau\to-\infty$, $v_\tau\asymp|\tau|^{-1}$ y numerador y denominador son $\asymp\phi(\tau)|\tau|^{-(2+\alpha)}$. El error es pues $O(\eta)$ relativo. Las dos asintóticas de $J_\alpha$ son directas. $\square$

### Teorema 2.3 (diagrama de fases). `[DEM]`

> Sean $A,B$ leyes fijas con $P(0<\Delta\le t)\sim c_+t^{\alpha_+}$ y $P(-t\le\Delta<0)\sim c_-t^{\alpha_-}$, exponentes positivos y finitos, y $d(P)=\frac{\alpha_-(P)-\alpha_+(P)}2$. Si $d(P)>0$, con $\bar\alpha=\alpha_-$ y $\bar c=c_-$ (y simétricamente si $d<0$),
> $$R_n^*(P)\sim\bar c\,\frac{\bar\alpha}{1+\bar\alpha}\Big(\frac{2|d|\log n}n\Big)^{(1+\bar\alpha)/2};\qquad\text{si }d(P)=0,\quad R_n^*(P)\sim\varrho_P\,n^{-(1+\alpha)/2},\ \ \varrho_P=\min_\tau[c_+J_\alpha(\tau)+c_-J_\alpha(-\tau)].$$
> El precio $\mathcal P_n(A,B)$ cumple:
>
> | Caso | Precio |
> |---|---|
> | **I.** $d(A)\,d(B)<0$ | $n^{\min(|d(A)|,|d(B)|)+o(1)}$ |
> | **II.** $d(A)=0\ne d(B)$ | $\sim\dfrac{\hat c}{\varrho_A}\dfrac{\alpha}{1+\alpha}\,(2|d(B)|\log n)^{(1+\alpha)/2}$, con $\alpha$ el exponente de A y $\hat c$ su constante del lado que la regla de B sacrifica |
> | **III.** $d(A)d(B)>0$, $|d(A)|\le|d(B)|$ | $\to\big(|d(B)|/|d(A)|\big)^{(1+\bar\alpha(A))/2}$ |
> | **IV.** $d(A)=d(B)=0$ | $\to\min_\tau\max_P\varrho_P^{-1}[c_+J_\alpha(\tau)+c_-J_\alpha(-\tau)]<\infty$ |
>
> En particular $\mathcal P_n\to1$ si y solo si $d(A)=d(B)\ne0$, o $d(A)=d(B)=0$ y ambos problemas límite tienen el mismo umbral óptimo. Lo segundo ocurre siempre que las dos leyes sean **localmente simétricas** ($\alpha_+=\alpha_-$, $c_+=c_-$), sean o no singulares y aunque sus exponentes difieran.

*Prueba.* Escribir $R_P(\tau)=(1+o(1))[c_+n^{-(1+\alpha_+)/2}J_{\alpha_+}(\tau)+c_-n^{-(1+\alpha_-)/2}J_{\alpha_-}(-\tau)]$ para $|\tau|\le C\sqrt{\log n}$; fuera de ese rango, por monotonía, un sumando supera a $R_n^*(P)$ por un factor que diverge si $d(P)=0$ y que es al menos $(C^2/(2|d|))^{(1+\bar\alpha)/2}(1-o(1))$ si $d(P)\ne0$. Como $C$ es arbitrario, esos umbrales se pueden descartar.

*Riesgo de Bayes, $d>0$.* Con $\tau=-\sqrt{2\theta\log n}$ el primer sumando es $n^{-(1+\alpha_+)/2-\theta+o(1)}$ y el segundo $\sim c_-\frac{\alpha_-}{1+\alpha_-}(2\theta\log n/n)^{(1+\alpha_-)/2}$. Si $\theta<d$ el primero domina por una potencia de $n$ al valor anunciado. Si $\theta=d(1+\eta)$ es despreciable y el segundo da el valor con $d(1+\eta)$. Hacer $\eta\downarrow0$. Si $d=0$, los dos sumandos tienen el mismo orden y se minimiza en $\tau$ acotado.

*Caso I.* Sea $d(A)>0>d(B)$. Si $\tau\ge0$, la monotonía da $R_A(\tau)\ge cn^{-(1+\alpha_+(A))/2}$ y $R_A/R_A^*\ge n^{d(A)-o(1)}$. Si $\tau\le0$, igual $R_B/R_B^*\ge n^{|d(B)|-o(1)}$. Para el techo, supóngase $|d(B)|\le d(A)$ y tómese $\tau=-\sqrt{2d(A)(1+\eta)\log n}$: el cociente de A queda acotado y el de B es $n^{|d(B)|+o(1)}$.

*Caso II.* Un umbral con cociente acotado en B cumple $|\tau|\ge(1-o(1))\sqrt{2|d(B)|\log n}$ con el signo de B. En A eso cuesta $\hat c\frac{\alpha}{1+\alpha}|\tau|^{1+\alpha}n^{-(1+\alpha)/2}$. La regla de Bayes de B, con $\eta\downarrow0$, lo alcanza. Si el cociente en B no está acotado pero es menor que una potencia de $\log n$, la misma cota $|\tau|\ge(1-o(1))\sqrt{2|d(B)|\log n}$ sigue valiendo, porque bajar $\theta$ de $|d(B)|$ cuesta una potencia de $n$.

*Caso III.* Lo mismo con ambos umbrales del mismo signo: el cociente de A en $\theta=|d(B)|$ es $(|d(B)|/|d(A)|)^{(1+\bar\alpha(A))/2}$, y ninguna regla puede usar un $\theta$ asintóticamente menor. Si $|d(A)|=|d(B)|$ vale 1.

*Caso IV.* Paso al límite con $\tau$ acotado. El valor es 1 si y solo si existe un $\tau$ óptimo común. Con simetría local, $\frac{d}{d\tau}[J_\alpha(\tau)+J_\alpha(-\tau)]=\alpha\int_0^\infty v^\alpha[\phi(\tau-v)-\phi(\tau+v)]\,dv$, que tiene el signo de $\tau$: el mínimo único es $\tau=0$ para todo $\alpha$. $\square$

### Corolario 2.4 (relación con Kato). `[DEM]`

> Si las dos leyes tienen densidad continua y **positiva** en el empate, están en el caso IV simétrico y el precio tiende a 1. Si la densidad es continua, acotada y de soporte compacto pero se anula en el empate, puede darse el caso I, y entonces el precio diverge como potencia de $n$.

*Prueba.* Lo primero es $\alpha_\pm=1$, $c_+=c_-=p(0)$. Lo segundo: densidades $\sim t$ a un lado y $\sim t^2$ al otro dan $(\alpha_+,\alpha_-)=(2,3)$ y $d=\frac12$. $\square$

No hay contradicción con el Corolario 7.3 de Kato: su constante de Bayes vale cero en ese caso y su conclusión es $R=o(1/n)$.

### Proposición 2.5 (todo se realiza dentro de la clase). `[DEM]`

> Para todo $m$, $z_0$ y toda ley $\nu$ en $\mathbb R$ de soporte compacto, existen $\eta,\delta>0$ y una ley $\rho$ sin masa en $(z_0-\delta,z_0+\delta)$ tales que $\eta\nu_\delta+(1-\eta)\rho\in\mathcal M_{2m}$, donde $\nu_\delta$ es la imagen de $\nu$ por una contracción a $(z_0-\delta,z_0+\delta)$. Con el Lema 1.1, los cuatro casos del Teorema 2.3 aparecen en $\mathcal M_{2m}(\mu,K)$ para todo $K$ no nulo, en el despliegue de un $x_0$ de varianza máxima.

*Prueba.* Sea $\phi_\delta=\phi\mathbf 1_{|z-z_0|\ge\delta}$. Se busca $(1-\eta)\rho=(1+q)\phi_\delta$ con $q=\sum_{j\le2m}a_jz^j\mathbf 1_{|z|\le R}$. Las ecuaciones de momentos son lineales en $a$ con matriz $\int_{|z|\le R}z^{i+j}\phi_\delta$, definida positiva y con inversa acotada uniformemente para $\delta$ pequeño. El término independiente es $O(\delta+\eta)$. Así $\|q\|_\infty\le\frac12$ si $\delta$ y $\eta$ son pequeños. $\square$

### Proposición 2.6 (el cociente sobre toda la clase es exponencial). `[DEM]`

> Para el despliegue de cualquier $x_0$ con $K(x_0,x_0)>0$ y cualquier umbral, existe $c>0$ con $\inf_\pi\sup_{P\in\mathcal M_{2m}(\mu,K)}R_n(P,\pi)/R_n^*(P)\ge e^{cn}$ para $n$ grande.

*Prueba.* Por 2.5, sea $A$ sin masa en $(z_0-\delta,z_0)$ y con densidad positiva en $(z_0,z_0+\delta)$, y $B$ al revés. Leyendo $x_0$ y desplazando el umbral a $z_0\mp\delta/2$, $R_n^*(A),R_n^*(B)\le Ce^{-cn}$. Para el riesgo conjunto se revela $w$ y se aplica el Lema 1.2: basta mirar umbrales $\tau$. Si $\tau\ge0$, el primer sumando de $R_A$ es al menos su valor en $\tau=0$, que es $\ge c/n$ porque $A$ tiene densidad positiva a la derecha de $z_0$; si $\tau\le0$, lo mismo para $R_B$. $\square$

Por eso el Teorema 1 se formula en riesgo absoluto.

---

## 3. Teorema 3: historial

Hay $T$ tareas pasadas independientes con márgenes $\Delta_i\sim P$ y $k$ lecturas de ruido $\sigma$ cada una; $s=k/\sigma^2$. $Q_P^s$ es la ley de la media de una tarea, $P*N(0,1/s)$.

### Teorema 3.1 (barrera, reparto y dilución). `[DEM]`

> **(a) Barrera.** Si $\mathcal P_{n,T}$ es el precio cuando la política ve además el historial,
> $$\mathcal P_{n,T}(A,B)\ge\big(1-\mathrm{TV}((Q_A^s)^{\otimes T},(Q_B^s)^{\otimes T})\big)\,\mathcal P_n(A,B)\ \ge\ \Big(1-\sqrt{T\chi^2_s/2}\Big)\mathcal P_n(A,B),$$
> y si $A,B$ comparten los momentos hasta orden $2m$, con varianza 1 y media 0, $\chi^2_s\le e^{s/2}\sum_{j>2m}\Delta_j^2s^j/j!$, con $\Delta_j$ la diferencia de momentos de orden $j$.
>
> **(b) Reparto.** Sean $A\ne B$ de $\mathcal M_{2m}$ con soportes a distancia cero. El exponente de Chernoff por tarea es una función $C(s)$ que solo depende de $s$. Para distinguir $A$ de $B$ con probabilidad de error $\epsilon\to0$ hacen falta $Tk=(1+o(1))\,\sigma^2\log(1/\epsilon)\,s/C(s)$ lecturas. El óptimo, ignorando que $k$ es entero, es
> $$k^*=\sigma^2s^*,\qquad s^*\in\arg\max_{s>0}C(s)/s,$$
> que existe y es finito y positivo. Con $k=1$ y $\sigma\to\infty$ el presupuesto es mayor por un factor $\sim\dfrac{8(2m+1)!\,\max_s C(s)/s}{\Delta_{2m+1}^2}\,\sigma^{4m}$ si $\Delta_{2m+1}\ne0$.
>
> **(c) Dilución dentro de la clase.** Sea $C\in\mathcal M_{2m}$ con $|\Delta|\ge g>0$ c.s. Entonces $A_\eta=\eta A+(1-\eta)C$ y $B_\eta$ análoga están en $\mathcal M_{2m}$, su información cumple $\chi^2(Q_{A_\eta}\|Q_{B_\eta})\le\eta\,\chi^2(Q_A\|Q_B)$, y para reglas con $|\tau|\le\sqrt n\,g/2$ se tiene $|R_{A_\eta}(\tau)-\eta R_A(\tau)|\le\mathbb E_C|\Delta|\,e^{-ng^2/8}$.

*Prueba de (a).* Para $w\in[0,1]$ y una política $\pi=(\pi_h)$, sean $\rho_P(h)$ sus cocientes de riesgo dado el historial $h$. Entonces
$$w\!\int\!\rho_AdQ_A+(1-w)\!\int\!\rho_BdQ_B\ge\int(w\rho_A+(1-w)\rho_B)\,d(Q_A\wedge Q_B)\ge\inf_\pi\{w\rho_A+(1-w)\rho_B\}\,(1-\mathrm{TV}).$$
Tomar el máximo en $w$ y usar el teorema minimax (convexidad del conjunto de riesgos). La segunda desigualdad es Pinsker con $KL\le\chi^2$. La cota de $\chi^2$ es el Lema 9 de Wu y Yang `[CONOCIDO]`: por Jensen, la densidad de $Q_B^s$, tipificada, es al menos $e^{-s/2}\phi$.

*Prueba de (b).* La media de la tarea es suficiente y, multiplicada por constantes, su ley solo depende de $s$. El teorema de Chernoff da $\epsilon=e^{-TC(s)(1+o(1))}$ `[CONOCIDO]`. Existencia: $C$ es continua; $C(s)/s\to0$ cuando $s\to0$ porque $C(s)=O(\chi^2_s)=O(s^{2m+1})$, que es donde se usa que $A,B\in\mathcal M_{2m}$; y $C(s)/s\to0$ cuando $s\to\infty$ si los soportes de $A$ y $B$ están a distancia cero, lo que se supone en (b). En efecto, dado $\epsilon>0$ hay un intervalo de longitud $\epsilon$ con masa $a>0$ de $A$ y $b>0$ de $B$; por la concavidad conjunta de $\int q_A^\lambda q_B^{1-\lambda}$, esta es $\ge\min(a,b)\,e^{-s\epsilon^2/8}$, luego $C(s)\le s\epsilon^2/8+\log(1/\min(a,b))$. Baja señal: $C(s)\sim\chi^2_s/8\sim\Delta_{2m+1}^2s^{2m+1}/(8(2m+1)!)$, por desarrollo de segundo orden y la expansión de $\chi^2$ en polinomios de Hermite.

*Prueba de (c).* Convexidad de la clase; convexidad conjunta de $\chi^2$, que da $\chi^2(\eta a+(1-\eta)c\,\|\,\eta b+(1-\eta)c)\le\eta\chi^2(a\|b)$; y la cota de cola gaussiana. $\square$

**La igualdad de medias es necesaria en (b).** Si las medias difieren, $C(s)/s\to\Delta_1^2/8>0$ cuando $s\to0$ y el máximo puede no alcanzarse: con $A=\{\pm1:\frac12,\frac12\}$ y $B=\{-1:\frac25,1:\frac35\}$, $C(s)/s$ es decreciente. `[NUM]`

**Lectura.** El exponente $\sigma^{2(2m+1)}$ de la complejidad muestral es de Bandeira et al. `[CONOCIDO]`. Lo que se añade es el efecto en pérdida de decisión y el reparto.

---

## 4. Teorema 4: ceguera de seguridad

### Teorema 4.1. `[DEM]`

> Sean $x^*\in\mathcal X$ y $S\subset\mathcal X$ finito, con $s_\perp^2=\mathrm{Var}_G(f(x^*)\mid f|_S)>0$. Sea $\delta\in(0,\frac12)$, $z_\delta=\Phi^{-1}(\delta)$ y $c^*(2m,\delta)=\Lambda_m(z_\delta)$.
>
> **(a) Sin datos.** $\sup_{P\in\mathcal M_{2m}(\mu,K)}P(f(x^*)\le\tau)=c^*(2m,\delta)$ si el modelo gaussiano asigna probabilidad $\delta$ a ese suceso. Se alcanza si $h_m(z_\delta)\ne0$.
>
> **(b) Con datos, todos a la vez.** Supóngase que $f(x^*)$ no es independiente de $f|_S$ bajo $G$ (si lo es, se aplica (a)). Existe **una sola** ley $P_{\rm fail}\in\mathcal M_{2m}(\mu,K)$ tal que, para toda política que observe solo puntos de $S$ y todo conjunto de datos $D_n$,
> $$P_{\rm fail}(f(x^*)\le\tau\mid D_n)=\mathbb E_G[\Lambda_m(\zeta)\mid D_n]\ \ge\ \mathbb E_G[\Phi(\zeta)\mid D_n]=P_G(f(x^*)\le\tau\mid D_n),\qquad\zeta=\frac{\tau-\mathbb E_G[f(x^*)\mid f|_S]}{s_\perp}.$$
> Si los datos fijan $f|_S$ sin error, el fallo real es exactamente $c^*(2m,\delta(D_n))$, con $\delta(D_n)$ la probabilidad que declara el GP.
>
> **(c) Margen que sí certifica.** Sea $z_{2m}(\delta)=-\sup\{z:\Lambda_m(z)\le\delta\}$. Si $\mu(x^*)-z_{2m}(\delta)\sqrt{K(x^*,x^*)}\ge\tau$, entonces $P(f(x^*)<\tau)\le\delta$ para toda $P\in\mathcal M_{2m}(\mu,K)$, y no hay un margen menor. Para $2m=2$ es Cantelli, $z_2(\delta)=\sqrt{(1-\delta)/\delta}$. Para $m$ fijo y $\delta\to0$, $z_{2m}(\delta)\sim(m!/\delta)^{1/(2m)}$, frente a $\sqrt{2\log(1/\delta)}$ del modelo gaussiano.
>
> **(d)** $0\le c^*(2m,\delta)-\delta\le\lambda_m(z_\delta)=O(m^{-1/2})$ para $\delta$ fijo.

*Prueba.* (a) y (c) son (CMS) para la marginal, que está en $\mathcal M_{2m}$ tras tipificar; el Lema 1.1 con $\ell(f)=f(x^*)$ da la realización en el proceso. En (c), $\Lambda_m(-z)$ es la masa del nodo menor cuando $-z$ está a la izquierda de las raíces de $h_m$, es decir, $\lambda_m(-z)\sim m!/z^{2m}$.
(b) Sea $Z=(f(x^*)-\mathbb E_G[f(x^*)\mid f|_S])/s_\perp$ y $e=\mathrm{Cov}_G(f(\cdot),Z)$. Como $Z$ es independiente de $f|_S$, $e=0$ en $S$. En la fibra $f=w+Ze$, $f|_S=w|_S$, así que los datos dependen solo de $w$ y del ruido. Se toma $\kappa(w,\cdot)=\mathrm{can}_{\zeta(w)}$, definida salvo para los $w$ con $h_m(\zeta(w))=0$, un conjunto nulo porque $\zeta$ es gaussiana no degenerada; en él se toma $\kappa(w,\cdot)=N(0,1)$. Dado $w$, $P(f(x^*)\le\tau)=P(Z\le\zeta(w))=\Lambda_m(\zeta(w))$. La ley de $w$ dado $D_n$ es la misma bajo $P_{\rm fail}$ y bajo $G$. (d) es (CMS)(iii) y la estimación de $\lambda_m$. $\square$

**Qué no dice.** No contradice el Teorema 1 de *SafeOpt*, que supone norma RKHS acotada. Tampoco es el supremo de la probabilidad a posteriori sobre toda la clase, que puede ser 1 para datos concretos (K10).

**Entrada incierta.** Dos leyes del ruido de entrada con los mismos momentos hasta orden $2m$ dan la misma transformada *unscented* de orden $\le2m$, porque esta es una cuadratura cuyos nodos y pesos son función de esos momentos. La probabilidad de que el ruido supere un umbral de deslizamiento puede diferir hasta $c^*(2m,\delta)$ frente a $\delta$.

---

## 5. Teorema 5: qué se puede hacer

### Teorema 5.1. `[DEM]`

> **(a) Sin historial.** En riesgo absoluto, la regla del signo es asintóticamente minimax sobre $\mathcal M_{2m}(\mu,K)$ para todo $m$ a la vez (Corolario 1.5).
>
> **(b) Con historial, para cualquier política.** Una política base produce en cada tarea dos candidatos y un estadístico $U$; se elige «+» si $U>\tau$. $R(\tau)$ es su arrepentimiento esperado. Cada tarea pasada $i\le T$ aporta $U_i$ y una medida $y'_i$ con $\mathbb E[y'_i\mid U_i,f_i]=f_i(\hat x_+)-f_i(\hat x_-)$. Para $L\in(0,\infty]$ y $g\ge0$ sea $\hat\tau$ un máximo en $[-L,L]$ de $\hat U(\tau)=\frac1T\sum_iy'_i\mathbf 1\{U_i>\tau\}$, sustituido por $0$ si la ganancia sobre $\tau=0$ no llega a $g$ errores típicos, es decir, a $\frac gT(\sum_iy_i'^2\mathbf 1\{U_i\in I\})^{1/2}$ con $I$ el intervalo entre $0$ y $\hat\tau$. Entonces
> $$\mathbb E\,R(\hat\tau)\ \le\ \min_{|\tau|\le L}R(\tau)+(8+g)\sqrt{v_L/T},\qquad v_L=\mathbb E\big[y'^2\,\mathbf 1\{|U|\le L\}\big].$$
> No se supone nada del prior, del kernel ni de la política. En particular, $\mathbb E R(\hat\tau)\le R(0)+(8+g)\sqrt{v_L/T}$: calibrar no empeora asintóticamente la política base.
>
> **(c) Óptimo asintótico en el juego del margen.** Sea $P$ como en el Teorema 2.3, con $\alpha_{\min}\le\bar\alpha$ sus exponentes. Cada tarea pasada tiene $2n$ lecturas: $n$ para $\bar y_i$ y otras $n$ para $y'_i$. Con $L=\sqrt{2\kappa\log n}$ y $\kappa>|d(P)|$, existe $c$ tal que si $T\ge n^{\bar\alpha-\alpha_{\min}/2}(\log n)^{c}$, entonces $\mathbb E R_P(\hat\tau)/R_n^*(P)\to1$.

*Prueba de (b).* $R(\tau)=\mathbb E[\max_{x}f-f(\hat x_-)]-U(\tau)$ con $U(\tau)=\mathbb E[(f(\hat x_+)-f(\hat x_-))\mathbf 1\{U>\tau\}]=\mathbb E\,\hat U(\tau)$. Para $|\tau|\le L$, los sumandos con $U_i>L$ cuentan siempre y los que tienen $U_i\le-L$ nunca, así que las diferencias de $\hat U$ en $[-L,L]$ solo dependen de $y'_i\mathbf 1\{|U_i|\le L\}$. Sin filtro, el exceso sobre el mejor umbral de $[-L,L]$ es a lo sumo $2\sup_{|\tau|\le L}|\hat U_L-U_L|$, con $\hat U_L(\tau)=\frac1T\sum y'_i\mathbf 1\{\tau<U_i\le L\}$. Por simetrización, su esperanza es $\le\frac4T\,\mathbb E\sup_\tau|\sum_i\epsilon_iy'_i\mathbf 1\{\tau<U_i\le L\}|$. Al ordenar por $U_i$ y condicionar en los datos, lo de dentro es el máximo de las sumas parciales de una martingala (los grupos empatados se recorren enteros, lo que solo reduce el supremo), y la desigualdad maximal de Doob en $L^2$ lo acota por $2(\sum_iy_i'^2\mathbf 1\{|U_i|\le L\})^{1/2}$. Por Jensen queda $8\sqrt{v_L/T}$. Si el filtro actúa, se renuncia a una ganancia empírica menor que $\frac gT(\sum_iy_i'^2\mathbf 1\{|U_i|\le L\})^{1/2}$, de esperanza $\le g\sqrt{v_L/T}$. $\square$

*Prueba de (c).* Por el Teorema 2.3 el umbral óptimo es $|\tau^*|\le(1+o(1))\sqrt{2|d|\log n}<L$. Si $|U|=\sqrt n|\bar y|\le L$, entonces $|\Delta|\le C\sqrt{\log n/n}$ salvo con probabilidad menor que cualquier potencia fijada de $n$ al agrandar $C$. Luego $v_L\le C'\frac{\log n}n\,P(|\Delta|\le C\sqrt{\log n/n})+o(n^{-A})\le n^{-1-\alpha_{\min}/2}(\log n)^{c'}$. Como $R_n^*(P)\ge c\,n^{-(1+\bar\alpha)/2}$, el exceso relativo es $\le(\log n)^{c''}\big(n^{\bar\alpha-\alpha_{\min}/2}/T\big)^{1/2}$. $\square$

Esta regla se llama `SING-EB-BO`. Es de la familia de Bayes empírico de Johns y Van Ryzin; la minimización empírica de un umbral también es estándar. Lo propio es la cota localizada $v_L$, sin la cual la garantía exigiría $T\gg n^{1+\bar\alpha}$, y su uso como capa sobre una política de BO cualquiera.

**Qué no da.** Para distinguir dos poblaciones **conocidas** basta $T\asymp\log n/C(s)$ (Teorema 3.1), mucho menos que en (c). El coste de no conocerlas es real, pero no se demuestra que el exponente $\bar\alpha-\alpha_{\min}/2$ sea óptimo. Con menos de $n+1$ lecturas por tarea la regla no se puede aplicar tal cual.

---

## 6. Qué queda abierto

1. Tasa óptima del exceso con historial para clases no paramétricas de leyes locales, y si el exponente del Teorema 5.1(c) se puede mejorar.
2. Constante exacta del Teorema 1.4 en arrepentimiento simple con $\mathcal X$ general.
3. Comportamiento de $R_n^*(G)$ para el arrepentimiento simple en $\mathcal X$ infinito, necesario para un cociente exacto fuera de los conjuntos finitos.
4. Necesidad del quiebro más allá de familias de un parámetro.

# Fase 1: descubrimiento, falsación y certificación

Todas las tablas se generan con `experiments/render_docs.py` a partir de `results/*.json`. Para repetirlo todo: `PY=.venv/bin/python experiments/run_phase1.sh`.

## Dictamen: Go, con otro teorema central

1. **El fenómeno existe y es más limpio de lo previsto.** Fijar todos los momentos conjuntos hasta orden $2m$ deja el peor riesgo de Bayes en $n^{-1/2}$. El prior gaussiano da $n^{-1}$. En esta pérdida el gaussiano no es el menos favorable: se aleja de serlo por un factor $\asymp\sqrt{n/m}$.
2. **Vale para el arrepentimiento simple estándar**, para toda política adaptativa y con el kernel exacto, siempre que el argmax pueda saltar.
3. **La frontera con Kato no es «acotada frente a singular».** Lo que decide es la simetría de signo junto al empate.
4. **Doce afirmaciones de la especificación cayeron o se acotaron en esta fase.** Están en [ERRATA_AND_KILLS.md](ERRATA_AND_KILLS.md).
5. **Límite principal.** El adversario elige el prior en cada $n$. Para un prior fijo la tasa es algo mejor que $n^{-1/2}$.

## 1. El resultado central

En el juego del margen, $\lambda_m(z)=1/\sum_{j\le m}h_j(z)^2$ es el número de Christoffel de la gaussiana. La predicción es que el peor riesgo, multiplicado por $\sqrt n$ y dividido por $c_*=\max_t t\Phi(-t)=0{,}16997$, tiende a $\lambda_m(0)$. `[NUM]`, por programación lineal:

<!-- tabla:worst -->
| $2m$ | $\lambda_m(0)$ | normalizado, $n=100$ | 1 000 | 10 000 | cociente con el GP, $n=100$ | 1 000 | 10 000 |
|---|---|---|---|---|---|---|---|
| 2 | 1,0000 | 0,9949 | 0,9949 | 0,9949 | 8,5 | 26,8 | 84,8 |
| 4 | 0,6667 | 0,6692 | 0,6669 | 0,6667 | 5,7 | 18,0 | 56,8 |
| 6 | 0,6667 | 0,6664 | 0,6642 | 0,6639 | 5,7 | 17,9 | 56,6 |
| 10 | 0,5333 | 0,5355 | 0,5318 | 0,5315 | 4,6 | 14,3 | 45,3 |
| 20 | 0,3694 | 0,3765 | 0,3701 | 0,3695 | 3,2 | 10,0 | 31,5 |
| 40 | 0,2703 | 0,2810 | 0,2712 | 0,2702 | 2,4 | 7,3 | 23,0 |
<!-- /tabla -->

- **Los momentos solo compran un factor $m^{-1/2}$.** Para que sirvan de algo hacen falta $m\gtrsim n$.
- Para $2m=2$, 6 y 10 el supremo no se alcanza (K12), y la malla finita se queda un poco por debajo.

## 2. Optimización bayesiana con arrepentimiento simple

Ocho candidatos, media y kernel exactos, ruido 0,5. Valores en milésimas. «Suelo» es una cota inferior para toda política adaptativa bajo una ley de $\mathcal M_{2m}(\mu,K)$. «Mejor BO» es la mejor de UCB, KG y muestreo de EI. `[NUM]`

<!-- tabla:bo -->
| Kernel | $n$ | Prior GP | $2m=2$: suelo | mejor BO | 4: suelo | mejor BO | 6: suelo | mejor BO |
|---|---|---|---|---|---|---|---|---|
| Matérn-5/2 | 25 | 37,5 | 17,9 | 52,5 | 14 | 45,1 | 12,1 | 44,2 |
|  | 100 | 8,85 | 9,28 | 21 | 7,15 | 16 | 6,31 | 14,5 |
|  | 400 | 1,91 | 4,71 | 8,05 | 3,59 | 6,04 | 3,18 | 5,8 |
|  | 1600 | 0,404 | 2,37 | 3,45 | 1,8 | 2,66 | 1,61 | 2,26 |
| Matérn-5/2 *warped* | 25 | 32 | 16,6 | 49,1 | 12,8 | 40,7 | 11,3 | 40,4 |
|  | 100 | 10,4 | 8,68 | 20,5 | 6,55 | 16,6 | 5,9 | 16,4 |
|  | 400 | 2,44 | 4,45 | 8,55 | 3,34 | 6,96 | 3,01 | 6,37 |
|  | 1600 | 0,761 | 2,24 | 4,8 | 1,67 | 2,77 | 1,51 | 2,61 |
<!-- /tabla -->

- **Con $n=1600$ el suelo supera entre 2 y 6 veces el riesgo bajo el prior GP.** La brecha crece al cuadruplicar $n$.
- **Cambiar el kernel no ayuda:** el estacionario y el *warped* se comportan igual.
- **La BO con GP está cerca del suelo,** a un factor menor que 2,2 con $n=1600$. No es un mal algoritmo: nadie puede hacerlo mucho mejor sin conocer el prior.

### Cuándo desaparece

<!-- tabla:kink -->
| Familia | $2m$ | $n=100$ | $10^3$ | $10^4$ | $10^5$ | Pendiente |
|---|---|---|---|---|---|---|
| dos picos | 2 | 0,0338 | 0,0107 | 0,00338 | 0,00107 | -0,500 |
| dos picos | 4 | 0,0227 | 0,00717 | 0,00227 | 0,000717 | -0,500 |
| dos picos | 6 | 0,0226 | 0,00713 | 0,00225 | 0,000713 | -0,500 |
| unimodal | 2 | 0,0025 | 0,00025 | 2,5e-05 | 2,5e-06 | -1,000 |
| unimodal | 4 | 0,0025 | 0,00025 | 2,5e-05 | 2,5e-06 | -1,000 |
| unimodal | 6 | 0,0025 | 0,00025 | 2,5e-05 | 2,5e-06 | -1,000 |
<!-- /tabla -->

Con dos picos la pendiente es $-1/2$. En la familia unimodal es $-1$.

## 3. Precio en cociente: parejas racionales exactas

Cota inferior certificada con Arb, válida para toda política adaptativa. `[ARB]`

<!-- tabla:pairs -->
| Pareja | $2m$ | $n=100$ | 300 | 1 000 | 3 000 | 10 000 | Regla GP, $n=10^4$ |
|---|---|---|---|---|---|---|---|
| O, signos opuestos puros | 2 | $10^{5,4}$ | $10^{16,5}$ | $10^{54,7}$ | $10^{163,5}$ | $10^{543,8}$ | $10^{543,8}$ |
|  | 4 | $10^{6,0}$ | $10^{17,1}$ | $10^{55,3}$ | $10^{164,1}$ | $10^{544,4}$ | $10^{544,4}$ |
|  | 6 | 1549,988 | $10^{9,5}$ | $10^{31,1}$ | $10^{92,4}$ | $10^{306,4}$ | $10^{306,4}$ |
| P, exponentes (½, 3/2) y su espejo | 2 | 1,591 | 2,098 | 2,962 | 4,180 | 6,248 | 6,311 |
|  | 4 | 1,591 | 2,098 | 2,962 | 4,180 | 6,248 | 6,311 |
|  | 6 | 1,591 | 2,098 | 2,962 | 4,180 | 6,248 | 6,311 |
| K, densidad continua (Hip. 7.1 de Kato) | 2 | 1,595 | 1,998 | 2,686 | 3,622 | 5,144 | 5,196 |
|  | 4 | 1,595 | 1,998 | 2,686 | 3,622 | 5,144 | 5,196 |
|  | 6 | 1,595 | 1,998 | 2,686 | 3,622 | 5,144 | 5,196 |
| S, equilibrada y sesgada | 2 | 1,108 | 1,190 | 1,305 | 1,432 | 1,598 | 6,311 |
|  | 4 | 1,108 | 1,190 | 1,305 | 1,432 | 1,598 | 6,311 |
|  | 6 | 1,108 | 1,190 | 1,305 | 1,432 | 1,598 | 6,311 |
<!-- /tabla -->

- **El precio no baja al pasar de 2 a 4 y a 6 momentos** en P, K y S. Es la respuesta a la pregunta clave de falsación.
- En la pareja O cambia porque cambia la distancia al átomo más cercano, no por el número de momentos.

## 4. Diagrama de fases

Modelo local con $P(0<\Delta\le t)\sim c_+t^{\alpha_+}$ y $P(-t\le\Delta<0)\sim c_-t^{\alpha_-}$. `[NUM]`

<!-- tabla:phase -->
| Exponentes $(\alpha_+,\alpha_-)$ de A / B | Exponente teórico | Medido, $n=10^{1000}$ | Precio, $n=10^4$ | $10^{30}$ | $10^{1000}$ |
|---|---|---|---|---|---|
| opuestos (1/2,3/2) / (3/2,1/2) | 0,50 | 0,4952 | 3,981 | $10^{12,2}$ | $10^{495,2}$ |
| opuestos continuos (2,3) / (3,2) | 0,50 | 0,4931 | 4,051 | $10^{11,5}$ | $10^{493,1}$ |
| opuestos desiguales (1/2,3/2) / (1,1/2) | 0,25 | 0,2491 | 2,276 | $10^{6,9}$ | $10^{249,1}$ |
| equilibrada / sesgada (1/2,1/2) / (3/2,1/2) | 0,00 | 0,0026 | 1,424 | 19,096 | 379,873 |
| mismo signo (1/2,1) / (1/2,3/2) | 0,00 | 0,0003 | 1,098 | 1,843 | 1,996 |
| simétricas de exponente distinto (0.3,0.3) / (1,1) | 0,00 | 0,0000 | 1,000 | 1,000 | 1,000 |
| salto 1:1 / 4:1 | 0,00 | 0,0000 | 1,077 | 1,077 | 1,077 |
| salto 4:1 / 1:4 | 0,00 | 0,0001 | 1,334 | 1,334 | 1,334 |
| salto 100:1 / 1:100 | 0,00 | 0,0010 | 9,671 | 9,671 | 9,671 |
<!-- /tabla -->

Las tres últimas filas son el salto en el empate: el precio es finito y constante en $n$, y crece con la razón entre ambos lados. La penúltima hipótesis de la especificación, dos exponentes distintos pero simétricos, da precio 1.

## 5. Seguridad

Probabilidad máxima de fallo cuando el modelo gaussiano declara $\delta$. Tres cálculos independientes (forma cerrada, programa lineal y semidefinido) coinciden. `[NUM]`

<!-- tabla:safety -->
| $\delta$ nominal | $2m$ | $c^*(2m,\delta)$ | Veces $\delta$ | $z$ gaussiano | $z$ que sí certifica |
|---|---|---|---|---|---|
| 0,050 | 2 | 0,2699 | 5,4 | 1,64 | 4,36 |
| 0,050 | 4 | 0,1938 | 3,9 | 1,64 | 2,47 |
| 0,050 | 6 | 0,1923 | 3,8 | 1,64 | 2,30 |
| 0,010 | 2 | 0,1560 | 15,6 | 2,33 | 9,95 |
| 0,010 | 4 | 0,0619 | 6,2 | 2,33 | 3,75 |
| 0,010 | 6 | 0,0467 | 4,7 | 2,33 | 3,02 |
| 0,001 | 2 | 0,0948 | 94,8 | 3,09 | 31,61 |
| 0,001 | 4 | 0,0212 | 21,2 | 3,09 | 6,68 |
| 0,001 | 6 | 0,0087 | 8,7 | 3,09 | 4,36 |
<!-- /tabla -->

Un certificado gaussiano del 0,1 % puede esconder un 9,5 % de fallo con dos momentos y un 0,87 % con seis.

## 6. Historial

Información de Chernoff por lectura. `[NUM]`

<!-- tabla:hist -->
| Pareja | $2m$ | $k^*/\sigma^2$ | Ventaja de $k^*$ sobre $k=1$: $\sigma=1$ | $\sigma=2$ | $\sigma=4$ | $\sigma=8$ | Pendiente en $\sigma$ (teoría $4m$) |
|---|---|---|---|---|---|---|---|
| O | 2 | 47,7 | 14 | 94 | 1e+03 | 1.5e+04 | 3,8 (4) |
| O | 4 | 13,3 | 3.2 | 24 | 1.8e+03 | 3.6e+05 | 7,7 (8) |
| O | 6 | 20,1 | 1.6e+02 | 9e+04 | 1.6e+08 | 4.8e+11 | 11,6 (12) |
| S | 2 | 18,1 | 30 | 8.1e+02 | 2.9e+04 | 9.4e+05 | 5,0 (4) |
| S | 4 | 16,5 | 6.9 | 56 | 4.7e+03 | 9.8e+05 | 7,7 (8) |
| S | 6 | 33,6 | 2e+03 | 4.6e+06 | 2.3e+10 | 1.3e+14 | 12,5 (12) |
<!-- /tabla -->

- $k^*$ es proporcional a $\sigma^2$ de forma exacta, porque la información solo depende de $k/\sigma^2$.
- Una lectura por tarea cuesta del orden de $\sigma^{4m}$ veces más presupuesto.
- En S con $2m=2$ la pendiente aún no ha llegado al límite: su tercer momento difiere muy poco y domina el cuarto.

## 7. Teoremas seleccionados para la Fase 2

| | Enunciado breve | Estado |
|---|---|---|
| **T1** | Peor riesgo de Bayes $\sim c_*\sigma\lambda_m(z_0)n^{-1/2}$; ley $n^{-1/2}(n^{-1/2}+m^{-1/2})$; criterio del quiebro para arrepentimiento simple | Por demostrar |
| **T2** | Clasificación completa del precio por exponentes laterales; reverso exacto de Kato | Por demostrar |
| **T3** | Barrera con historial, reparto $k^*=\sigma^2s^*$ y dilución convexa | Por demostrar |
| **T4** | Fallo oculto máximo, alcanzado a la vez para todos los datos | Por demostrar |
| **T5** | La regla del signo es minimax sin historial; umbral aprendido por riesgo insesgado con historial | Por demostrar |

# Auditoría como Revisor 2

Revisión hostil del manuscrito antes de enviarlo. Primero las cuatro preguntas del encargo, después las debilidades encontradas y qué se hizo con cada una.

## 1. ¿Las parejas son patológicas o reales?

**Son construcciones de peor caso. No hay prueba de que aparezcan en problemas reales.**

- El adversario del Teorema 3.4 coloca dos átomos a distancia del orden de $n^{-1/2}$ del empate y cambia con $n$.
- La pareja K muestra que no hacen falta átomos ni densidades no acotadas, pero su densidad se anula justo en el empate.
- Con densidad continua y positiva en el empate, el precio tiende a 1 (Corolario 4.3). Es el caso que uno esperaría por defecto.
- En el agarre, los miembros genéricos de la clase fallan como mucho un 1,1 % con un 1 % declarado.
- En TabRepo no se confirmó la asimetría (H7) ni hubo ganancia (H6).

El artículo lo dice en el resumen, en §1.3, en §8 y en la discusión.

## 2. ¿Sobrevive al arrepentimiento simple estándar?

**Sí, con alcance limitado.**

| Caso | Qué se demuestra |
|---|---|
| Dos candidatos de igual varianza | Constante exacta |
| Cualquier conjunto finito, $K$ definida positiva | Brecha al menos de orden $\sqrt n$ (Corolario 3.9) |
| $\mathcal X$ infinito, soporte total | Solo la cota inferior $n^{-1/2}$. **No se demuestra que haya brecha** |
| Familias suaves de un parámetro | El fenómeno desaparece (Proposición 3.7) |

## 3. ¿Está delimitado de los precedentes?

**Sí, en la Tabla 1 y en §1.2.** Se atribuyen el método de dos puntos (Brown–Low, Duchi–Ruan), la igualación de momentos en la recta (Lepski et al., Cai–Low, Diakonikolas et al.), el exponente $\sigma^{2d}$ (Bandeira et al.), la cota de $\chi^2$ (Wu–Yang), la cota marginal de seguridad (Krein–Nudel'man) y el marco Γ-minimax.

**Riesgo que queda:** la búsqueda no fue sistemática y hay originales sin leer. Están en `SUBMISSION_CHECKLIST.md`.

## 4. ¿Es justa la comparación con GP, Student-t, funneled y unscented?

- **Todas reciben la media, el kernel y el ruido exactos.** Es la situación más favorable para ellas.
- ***Unscented BO*: la primera versión era injusta.** El error era mío, se corrigió y se repitió la suite. Su arrepentimiento robusto bajó unas 7 veces.
- ***SafeOpt* no se ejecuta como algoritmo.** Solo se evalúa un cuantil gaussiano, y así se llama en el artículo. Su teorema no se contradice.
- ***Funneled BO* no se ejecuta.** Aprende un kernel que aquí se da exacto. No se afirma nada sobre su rendimiento.
- **`SING-EB-BO` usa más información que las demás:** un archivo con el doble de lecturas por tarea. El artículo lo dice en la Observación 7.2.

## 5. Debilidades encontradas y qué se hizo

| # | Objeción | Validez | Acción |
|---|---|---|---|
| R1 | En dominios continuos no se comparaba con la tasa bajo el GP, que con kernels rugosos podría ser tan lenta como $n^{-1/2}$ | **Válida** | Corolario 3.9 para conjuntos finitos y límite explícito en §1.3, §3.3 y §9 |
| R2 | «Anti-Pinsker» sugiere refutar a Pinsker | Válida | Se aclara que los marcos son distintos |
| R3 | «Los experimentos se ejecutaron una vez» era inexacto | **Válida** | Se citan las tres correcciones (Apéndice D) |
| R4 | *Unscented BO* mal implementado | **Válida** | Corregido, repetido y documentado |
| R5 | Se decía que *Funneled BO* coincide con un kernel deformado | Válida | Frase corregida |
| R6 | El 3 % con adherencia y salto está puesto a mano en la ley | Válida | Se dice que H5 es una comprobación |
| R7 | Un punto de la Figura 5 era el tope de la simulación y no un valor | **Válida** | Marcado como cota inferior en texto y figura |
| R8 | La cota $8\sqrt{v/T}$ no servía de nada en la práctica | Válida | Versión localizada (Teorema 7.1) |
| R9 | Ventanas de 0,02 y 0,05 en H7: ¿elección a posteriori? | Válida | Marcadas como exploratorias |
| R10 | Con archivo pequeño `SING-EB-BO` empeora | Válida | Tablas 7 y 8, y lista de hallazgos de §8.1 |
| R11 | Lean solo cubre $2m=6$ y el empate en 0 | Cierta | Alcance detallado en el Apéndice C |
| R12 | Un solo repositorio real y ningún robot | Cierta, sin arreglo aquí | Limitaciones 5 y 6 |
| R13 | El exponente del Teorema 7.1(c) podría no ser óptimo | Cierta | Problema abierto (i) |
| R14 | El Teorema 5.1(b) admitía dos leyes cualesquiera. Con medias distintas es **falso**: no hay reparto óptimo positivo | **Válida, error matemático** | Hipótesis $A,B\in\mathcal M_{2m}$, contraejemplo y prueba automática. Las cifras no cambian |
| R15 | «En todo conjunto finito» olvidaba que la covarianza debe ser no singular | Válida | Añadido en el resumen y en §1.1 |
| R16 | La introducción decía que una sola ley alcanza $c^*$ con todos los datos. Con datos ruidosos solo se demuestra que el fallo real no es menor que el declarado | **Válida** | Frase corregida según el Teorema 6.1(b) |
| R17 | «Tan bueno como conocer el prior» sin decir que hace falta un archivo que crezca con $n$ | Válida | Condición añadida en §1.1 |

## 6. Control automático

`quality/gate.py` vuelve a comprobar esta tabla antes de cada subida. Cada objeción R1–R17 tiene al menos una regla; si se añade una fila sin regla, el control falla.

**Lo que no puede hacer:** juzgar si una demostración es correcta o si el resultado interesa. R14 la encontró una lectura, no el programa. Por eso, si cambia el enunciado de un teorema, el control se detiene hasta que alguien lo repase y lo selle.

## 7. Dictamen

**Lo más sólido** es el Teorema 3.4 con su constante exacta, la clasificación del Teorema 4.2 y el fallo oculto con todos los datos a la vez.

**Lo más débil** es la relevancia práctica: la única prueba con datos reales salió negativa. El artículo se defiende como teoría de lo que los momentos no determinan, y **no** como un método que mejore la optimización bayesiana. Un revisor de una revista aplicada probablemente lo rechazaría por esto.

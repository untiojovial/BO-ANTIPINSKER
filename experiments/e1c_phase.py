"""Exp. 1C-bis: diagrama de fases del precio según los exponentes laterales, hasta log10 n = 1000."""
from common import save
import numpy as np
from antipinsker.phase import *

CASES = [
    ("opuestos (1/2,3/2)|(3/2,1/2)", Local(.5, 1.5), Local(1.5, .5)),
    ("opuestos continuos (2,3)|(3,2)", Local(2, 3), Local(3, 2)),
    ("opuestos desiguales (1/2,3/2)|(1,1/2)", Local(.5, 1.5), Local(1, .5)),
    ("equilibrada|sesgada (1/2,1/2)|(3/2,1/2)", Local(.5, .5), Local(1.5, .5)),
    ("mismo signo (1/2,1)|(1/2,3/2)", Local(.5, 1.), Local(.5, 1.5)),
    ("simétricas de exponente distinto (0.3,0.3)|(1,1)", Local(.3, .3), Local(1, 1)),
    ("salto 1:1|4:1", Local(1, 1), Local(1, 1, 4, 1)),
    ("salto 4:1|1:4", Local(1, 1, 4, 1), Local(1, 1, 1, 4)),
    ("salto 100:1|1:100", Local(1, 1, 100, 1), Local(1, 1, 1, 100)),
]
out = []
for name, A, B in CASES:
    r = []
    for l10 in (2, 4, 10, 30, 100, 300, 1000):
        lp, t = log_price(A, B, l10 * np.log(10))
        r.append(dict(log10_n=l10, log10_precio=lp / np.log(10), precio=float(np.exp(lp)) if lp < 300 else None, exponente=lp / (l10 * np.log(10))))
    out.append(dict(caso=name, exponente_teorico=predicted_exponent(A, B), filas=r)); print(name, r[-1])
# forma exacta del régimen equilibrada|sesgada: [a/(1+a)] (2|d|L)^{(1+a)/2} / rho_A
A, B = CASES[3][1:]
L = np.array([10, 100, 1000, 10000]) * np.log(10)
eq = [float(np.exp(log_price(A, B, l)[0]) / (.5 / 1.5 * (2 * abs(B.d) * l) ** .75 / np.exp(A.bayes(0)[0]))) for l in L]
print("cociente con la fórmula", eq)
save("e1c_phase", dict(casos=out, log10_n_eq=[10, 100, 1000, 10000], equivalente=eq))

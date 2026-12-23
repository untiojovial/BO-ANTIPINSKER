"""Exp. 1D: fallo oculto máximo c*(2m,delta), tres cálculos independientes, y margen que sí certifica."""
from common import save
from scipy.stats import norm
from antipinsker.safety import *

rows = []
for d in (0.05, 0.01, 0.001):
    z = norm.ppf(d)
    for m in (1, 2, 3):
        rows.append(dict(delta=d, orden=2 * m, cms=hidden_failure(m, d), lp=hidden_failure_lp(m, z), sdp=hidden_failure_sdp(m, z),
                         factor=hidden_failure(m, d) / d, z_gauss=-z, z_seguro=safe_quantile(m, d)))
        print(rows[-1])
dec = [dict(orden=2 * m, **{f"c_{d}": hidden_failure(m, d) for d in (0.05, 0.01, 0.001)}) for m in (1, 2, 3, 5, 10, 20, 50, 100, 300)]
for r in dec: print(r)
save("e1d_safety", dict(tabla=rows, decaimiento=dec))

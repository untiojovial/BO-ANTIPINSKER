"""Exp. 1F: sup sobre M_2m del riesgo de Bayes en el juego del margen, frente al prior gaussiano (LP)."""
from common import save
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
from scipy.stats import norm
from antipinsker.hermite import h_all, lam

CMM = max(t * norm.cdf(-t) for t in np.linspace(0.7, 0.8, 100001))


def worst(m, n, z0=0.0, N=2400):
    """max_P E|Z-z0| Phi(-sqrt(n)|Z-z0|): riesgo máximo de la regla del signo.  Con z0=0 es sup_P R*_n(P)."""
    R = 2 * np.sqrt(2 * m + 2) + 10
    g = np.unique(np.r_[np.linspace(-R, R, N), z0 + np.linspace(-6, 6, 961) / np.sqrt(n)])
    H = h_all(2 * m, g); c = 1 / np.sqrt((H**2).sum(0)); u = np.abs(g - z0)
    r = linprog(-u * norm.cdf(-np.sqrt(n) * u) * c, A_eq=H * c, b_eq=np.eye(2 * m + 1)[0], method="highs")
    return -r.fun if r.status == 0 else None


gauss = lambda n, z0=0.0: sum(quad(lambda s: s * norm.cdf(-s) * norm.pdf(z0 + e * s / np.sqrt(n)), 0, 12)[0] for e in (1, -1)) / n
out = []
for z0 in (0.0, 1.0):
    for n in (100, 1000, 10000):
        G = gauss(n, z0)
        for m in (1, 2, 3, 5, 10, 20):
            v = worst(m, n, z0)
            out.append(dict(z0=z0, n=n, orden=2 * m, peor=v, gauss=G, cociente=v and v / G, normalizado=v and v * np.sqrt(n) / CMM, lam=float(lam(m, z0)[0])))
            print(out[-1])
# ley conjunta en (m,n): peor*n^{1/2} / (n^{-1/2}+m^{-1/2})
two = []
for n in (25, 100, 400):
    for m in (1, 2, 4, 8, 16, 32, 48):
        v = worst(m, n)
        two.append(dict(n=n, m=m, razon=v and v * np.sqrt(n) / (n**-0.5 + m**-0.5), cociente=v and v / gauss(n)))
print([(t["n"], t["m"], t["razon"] and round(t["razon"], 4), t["cociente"] and round(t["cociente"], 2)) for t in two])
save("e1f_worst", dict(c_mm=CMM, tabla=out, conjunta=two))

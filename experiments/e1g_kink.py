"""Exp. 1G: el quiebro de M_w(z)=max_x f(x) decide.  Dos GP de rango finito en [-1,1], peor caso sobre M_2m por LP.

 dos picos : f = z*(b1-b2)      -> M(z)=|z|,    quiebro; una lectura de b1 o b2 da N(z,sigma^2)
 unimodal  : f = z*x - x^2      -> M(z)=z^2/4 (|z|<=2), sin quiebro; se lee en x=1: N(z-1,sigma^2)
Se mide sup_P del riesgo de la regla de sustitución; en el caso unimodal es un techo para toda P."""
from common import save
import numpy as np
from scipy.optimize import linprog
from scipy.stats import norm
from antipinsker.hermite import h_all

x, q = np.polynomial.hermite_e.hermegauss(80); q = q / q.sum()


def plug(kind, z, n):
    if kind == "dos picos":
        return 2 * np.abs(z) * norm.cdf(-np.sqrt(n) * np.abs(z))
    zh = z[:, None] + x / np.sqrt(n)
    best = np.where(np.abs(z) <= 2, z**2 / 4, np.abs(z) - 1)
    d = np.clip(zh / 2, -1, 1)
    return ((best[:, None] - (z[:, None] * d - d**2)) * q).sum(1)


out = []
for kind in ("dos picos", "unimodal"):
    for m in (1, 2, 3):
        r = []
        for n in (100, 1000, 10000, 100000):
            g = np.unique(np.r_[np.linspace(-14, 14, 2801), np.linspace(-6, 6, 961) / np.sqrt(n)])
            H = h_all(2 * m, g); c = 1 / np.sqrt((H**2).sum(0))
            s = linprog(-plug(kind, g, n) * c, A_eq=H * c, b_eq=np.eye(2 * m + 1)[0], method="highs")
            r.append(-s.fun)
        p = np.diff(np.log(r)) / np.log(10)
        out.append(dict(familia=kind, orden=2 * m, n=[100, 1000, 10000, 100000], peor=r, pendientes=p.tolist())); print(kind, 2 * m, ["%.3g" % v for v in r], np.round(p, 3))
save("e1g_kink", out)

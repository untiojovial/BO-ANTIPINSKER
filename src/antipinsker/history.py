"""Información por tarea pasada con k lecturas de ruido sigma: solo cuenta s = k/sigma^2.

q_P = P * N(0, 1/s).  Se calculan chi2, KL y Chernoff por cuadratura.
"""
import numpy as np
from math import factorial
from scipy.special import logsumexp


def nodes(law, npt=60):
    """Átomos (x, w) de la ley exacta; las piezas locales con Gauss-Legendre en u, t=delta*u^2."""
    x, w = [float(a) for a, _ in law.atoms], [float(b) for _, b in law.atoms]
    u, c = np.polynomial.legendre.leggauss(npt)
    u, c = (u + 1) / 2, c / 2
    for sd, m, a, d in law.pieces:
        x += list(sd * float(d) * u**2)
        w += list(float(m) * 2 * float(a) * u ** (2 * float(a) - 1) * c)
    return np.array(x), np.array(w)


def densities(P, Q, s, npt=6001):
    (x, w), (y, v) = P, Q
    r = 1 / np.sqrt(s)
    lo, hi = min(x.min(), y.min()) - 12 * r, max(x.max(), y.max()) + 12 * r
    n = max(npt, int((hi - lo) / r * 12) | 1)
    z = np.linspace(lo, hi, n)
    lg = lambda a, b: logsumexp(-0.5 * s * (z[:, None] - a) ** 2, b=np.maximum(b, 0), axis=1) + 0.5 * np.log(s / (2 * np.pi))
    return z, lg(x, w), lg(y, v)


def info(P, Q, s):
    """(chi2(P||Q), KL(P||Q), Chernoff, Bhattacharyya) por tarea, sin cancelación a baja señal.

    1 - int p^l q^(1-l) se escribe como int q [1 + l(r-1) - r^l], r=p/q, cuyo integrando es >= 0.
    """
    z, p, q = densities(P, Q, s)
    h, d = z[1] - z[0], p - q
    u = np.expm1(d)

    def ch(l):
        small = np.abs(d) < 1e-3
        e = np.where(small, l * (1 - l) * d**2 / 2 * (1 + (1 + l) * d / 3), l * u - np.expm1(l * d))
        return -np.log1p(-h * (np.exp(q) * e).sum())
    g = np.linspace(0.05, 0.95, 19)
    kl = h * (np.exp(q) * np.where(np.abs(d) < 1e-3, d**2 / 2 * (1 + 2 * d / 3), np.exp(d) * d - u)).sum()
    return h * (np.exp(q) * u**2).sum(), kl, max(ch(l) for l in g), ch(0.5)


def leading_chi2(delta, j, s):
    """Primer término: Delta_j^2 s^j / j! con referencia N(0,1/s) (j = primer momento distinto)."""
    return delta**2 * s**j / factorial(j)

"""BO bayesiana en una malla finita con media y kernel EXACTOS, y leyes por fibras en M_2m(mu,K).

f = w + s Z h con Z ~ N(0,1) independiente de w bajo el GP.  Sustituir Z|w por cualquier ley con
los mismos momentos 0..2m conserva todos los momentos conjuntos de f hasta orden 2m (Lema 1).
"""
import numpy as np
from scipy.special import ndtr
from .hermite import canonical, lam


def matern52(X, l, warp=None):
    x = X if warp is None else warp(X)
    r = np.abs(x[:, None] - x[None]) / l * np.sqrt(5)
    return (1 + r + r**2 / 3) * np.exp(-r)


class Fibre:
    """Dirección que separa los puntos i1 (sube con Z) e i2 (baja con Z)."""

    def __init__(self, K, i1, i2):
        c = K[:, i1] - K[:, i2]
        self.s = np.sqrt(c[i1] - c[i2]); self.h = c / self.s**2; self.K = K
        self.Kw = K - self.s**2 * np.outer(self.h, self.h)
        e, V = np.linalg.eigh(self.Kw); self.root = V * np.sqrt(np.maximum(e, 0))
        self.up, self.dn = self.h > 1e-12, self.h < -1e-12

    def sample_w(self, N, rng):
        return rng.standard_normal((N, len(self.h))) @ self.root.T

    def tie(self, w):
        """z*(w): único cero de max_{h>0}(w+szh) - max_{h<0}(w+szh), creciente en z."""
        lo, hi = np.full(len(w), -60.0), np.full(len(w), 60.0)
        for _ in range(60):
            z = (lo + hi) / 2; f = w + self.s * z[:, None] * self.h
            g = f[:, self.up].max(1) - f[:, self.dn].max(1)
            lo, hi = np.where(g < 0, z, lo), np.where(g < 0, hi, z)
        return (lo + hi) / 2

    def draw(self, N, rng, law="GP", m=1, eps=0.0):
        """law: 'GP', 'A' (empate +eps), 'B' (empate -eps) o 'M' (mitad y mitad; también en M_2m)."""
        w = self.sample_w(N, rng)
        if law == "GP":
            z = rng.standard_normal(N)
        else:
            z0 = self.tie(w)
            sg = np.ones(N) if law == "A" else -np.ones(N) if law == "B" else rng.choice([-1.0, 1.0], N)
            z = np.empty(N); u = rng.random(N)
            for i in range(N):
                x, p = canonical(m, z0[i] + sg[i] * eps)
                z[i] = x[min(np.searchsorted(np.cumsum(p), u[i]), len(x) - 1)]
        return w + self.s * z[:, None] * self.h

    def floor(self, N, rng, m, n, sigma, eps):
        """Suelo para TODA política adaptativa bajo la ley 'M': dos puntos por fibra + Neyman-Pearson."""
        w = self.sample_w(N, rng); z0 = self.tie(w)
        l = np.minimum(lam(m, z0 + eps), lam(m, z0 - eps))
        g = []
        for e in (eps, -eps):
            f = w + self.s * (z0 + e)[:, None] * self.h
            a, b = f[:, self.up].max(1), f[:, self.dn].max(1)
            g.append(np.abs(a - b))
        v = 0.5 * l * np.minimum(*g) * 2 * ndtr(-np.sqrt(n) * eps * self.s * np.abs(self.h).max() / sigma)
        return v.mean(), v.std() / np.sqrt(N)


phi = lambda x: np.exp(-0.5 * x * x) / np.sqrt(2 * np.pi)


def acquire(name, M, C, sigma2, t, rng, best):
    sd = np.sqrt(np.maximum(np.einsum("nii->ni", C), 1e-300))
    N, d = M.shape
    if name == "UNIF":
        return np.full(N, t % d)
    if name == "UCB":
        return (M + np.sqrt(2 * np.log(d * (t + 1.0) ** 2)) * sd).argmax(1)
    if name in ("EI", "EI-MC"):
        u = (M - best[:, None]) / sd; ei = sd * (u * ndtr(u) + phi(u))
        if name == "EI":
            return ei.argmax(1)
        p = np.cumsum(ei + 1e-300, 1)                 # muestreo exacto proporcional a EI
        return (p < rng.random((N, 1)) * p[:, -1:]).sum(1)
    if name == "TS":
        L = np.linalg.cholesky(C + 1e-10 * np.eye(d))
        return (M + np.einsum("nij,nj->ni", L, rng.standard_normal((N, d)))).argmax(1)
    if name == "TOP2":                                 # reparte entre los dos mejores
        o = np.argsort(-M, 1)[:, :2]; v = np.take_along_axis(sd, o, 1)
        return np.take_along_axis(o, v.argmax(1)[:, None], 1)[:, 0]
    if name == "KG":                                   # gradiente de conocimiento por cuadratura
        x, q = np.polynomial.hermite_e.hermegauss(8); q = q / q.sum()
        den = np.sqrt(np.einsum("nii->ni", C) + sigma2)
        val = np.zeros((N, d))
        for xx, qq in zip(x, q):
            val += qq * (M[:, None, :] + C / den[:, :, None] * xx).max(2)
        return val.argmax(1)
    raise ValueError(name)


def _nbr(d):
    i = np.arange(d)
    return np.maximum(i - 1, 0), np.minimum(i + 1, d - 1)


def ubo_ei(M, C):
    """Unscented EI (Nogueira et al., 2016, ec. 6): media de EI en los puntos sigma x, x-1, x+1 (pesos 2/3, 1/6, 1/6).

    El EI de cada punto usa el incumbente ordinario; el criterio unscented (ec. 7-8) solo decide la recomendacion final."""
    lo, hi = _nbr(M.shape[1])
    ut = lambda A: 2 / 3 * A + (A[:, lo] + A[:, hi]) / 6
    sd = np.sqrt(np.maximum(np.einsum("nii->ni", C), 1e-300))
    u = (M - M.max(1)[:, None]) / sd
    return ut(sd * (u * ndtr(u) + phi(u))).argmax(1)


def tp_ei(M, C, best, nu, t, beta):
    """EI del proceso Student-t (Shah et al., 2014): misma media, varianza reescalada y colas t con nu+t grados."""
    from scipy.stats import t as tdist
    df = nu + t
    sd = np.sqrt(np.maximum(np.einsum("nii->ni", C), 1e-300)) * np.sqrt((nu + beta - 2) / df)[:, None]
    u = (M - best[:, None]) / sd
    return (sd * (u * tdist.cdf(u, df) + (df + u * u) / (df - 1) * tdist.pdf(u, df))).argmax(1)


def ut_matrix(d):
    """Media sobre puntos sigma en la malla: (Af)(x) = 2/3 f(x) + 1/6 f(x-1) + 1/6 f(x+1)."""
    lo, hi = _nbr(d); A = 2 / 3 * np.eye(d)
    for i in range(d):
        A[i, lo[i]] += 1 / 6; A[i, hi[i]] += 1 / 6
    return A


def run_post(f, K, sigma, n, name, rng, nu=5.0):
    """Ejecuta la política y devuelve la media y la covarianza a posteriori de cada tarea.

    UBO ejecuta con ruido de entrada: elige x y lee en x, x-1 o x+1 (2/3, 1/6, 1/6), posición conocida.
    """
    N, d = f.shape; s2 = sigma**2
    M, C, beta = np.zeros((N, d)), np.repeat(K[None], N, 0), np.zeros(N)
    ix, nb = np.arange(N), np.array([np.arange(d), *_nbr(d)])
    for t in range(n):
        if name == "UBO":
            a = nb[rng.choice(3, N, p=[2 / 3, 1 / 6, 1 / 6]), ubo_ei(M, C)]
        elif name == "TP-EI":
            a = tp_ei(M, C, M.max(1), nu, t, beta)
        else:
            a = acquire(name, M, C, s2, t, rng, M.max(1))
        y = f[ix, a] + sigma * rng.standard_normal(N)
        c = C[ix, a]; v = c[ix, a] + s2; r = y - M[ix, a]
        beta += r * r / v
        M = M + c * (r / v)[:, None]
        C = C - c[:, :, None] * (c / v[:, None])[:, None, :]
    return M, C


def two_groups(M, C, up, dn):
    """(U, i+, i-): estadístico tipificado de la diferencia entre los mejores candidatos de cada grupo."""
    ix, U, D = np.arange(len(M)), np.flatnonzero(up), np.flatnonzero(dn)
    p, q = U[M[:, U].argmax(1)], D[M[:, D].argmax(1)]
    var = C[ix, p, p] + C[ix, q, q] - 2 * C[ix, p, q]
    return (M[ix, p] - M[ix, q]) / np.sqrt(np.maximum(var, 1e-300)), p, q

"""Fallo oculto máximo con momentos fijados: forma cerrada (CMS), programa lineal y programa semidefinido."""
import numpy as np
from scipy.optimize import brentq, linprog
from scipy.stats import norm
from .hermite import cms, h_all


def hidden_failure(m, delta):
    """c*(2m,delta) = sup P(Z <= z_delta) con los momentos 0..2m de N(0,1) y Phi(z_delta)=delta."""
    return cms(m, norm.ppf(delta))


def hidden_failure_lp(m, z, step=0.002, R=12.0):
    """Cota inferior por programa lineal en malla que contiene z."""
    g = np.unique(np.r_[np.arange(z, R, step), np.arange(z, -R, -step)])
    H = h_all(2 * m, g)
    c = 1 / np.sqrt((H**2).sum(0))
    r = linprog(-1.0 * (g <= z + 1e-12) * c, A_eq=H * c, b_eq=np.eye(2 * m + 1)[0], method="highs")
    return -r.fun


def hidden_failure_sdp(m, z):
    """Dual: min E_G[p] con p>=1 en (-inf,z], p>=0 en R, grado 2m.  Cota superior certificada por SOS."""
    import cvxpy as cp
    from math import comb
    n = 2 * m
    g = [0.0 if j % 2 else float(np.prod(np.arange(1, j, 2.0))) for j in range(n + 1)]
    mom = [sum(comb(j, i) * (-z) ** (j - i) * g[i] for i in range(j + 1)) for j in range(n + 1)]  # de t=x-z
    Q, S0, S1 = cp.Variable((m + 1, m + 1), PSD=True), cp.Variable((m + 1, m + 1), PSD=True), cp.Variable((m, m), PSD=True)
    diag = lambda M, k: sum(M[i, k - i] for i in range(M.shape[0]) if 0 <= k - i < M.shape[0])
    p = [diag(Q, k) for k in range(n + 1)]
    cons = []
    for k in range(n + 1):           # p(t)-1 = S0(t) - t*S1(t),  t<=0
        rhs = diag(S0, k) - (diag(S1, k - 1) if k >= 1 and m >= 1 else 0)
        cons.append(p[k] - (1 if k == 0 else 0) == rhs)
    pr = cp.Problem(cp.Minimize(sum(p[k] * mom[k] for k in range(n + 1))), cons)
    pr.solve(solver=cp.CLARABEL)
    return float(pr.value)


def safe_quantile(m, delta):
    """z tal que sup_{M_2m} P(Z <= -z) = delta: margen que sí certifica con solo 2m momentos."""
    return brentq(lambda z: np.log(cms(m, -z) / delta), 1e-3, 5 / np.sqrt(delta))

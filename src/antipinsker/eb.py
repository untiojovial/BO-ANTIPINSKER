"""SING-EB-BO: umbral de decisión aprendido del archivo de tareas (docs/THEORY.md, Teorema 5.1).

La regla no usa momentos, kernel ni forma del prior.  Necesita, por tarea pasada, el estadístico U que
la política calcula y una lectura independiente e insesgada y' de la ganancia de elegir "+".
"""
import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta as beta_dist
from .hermite import h_all


def fit_threshold(U, y, L=np.inf, gate=0.0):
    """argmax en [-L,L] de sum y_i 1{U_i>tau}; entre los óptimos, el más cercano a 0 (la regla del GP).

    Con gate>0 solo se aparta de 0 si la ganancia empírica supera `gate` errores típicos.
    """
    k = np.abs(U) <= L
    U, y = U[k], y[k]
    o = np.argsort(-U); u, S = U[o], np.r_[0.0, np.cumsum(y[o])]
    best = None
    for k in np.flatnonzero(S >= S.max() - 1e-12):    # aceptar los k mayores: u[k] <= tau < u[k-1]
        lo, hi = (u[k] if k < len(u) else -L), (u[k - 1] if k else L)
        t = 0.0 if lo <= 0 < hi else hi - 1 if lo == -np.inf else lo + 1 if hi == np.inf else (lo + hi) / 2
        if best is None or abs(t) < abs(best):
            best = t
    if gate and best:
        g = np.where((U > min(best, 0)) & (U <= max(best, 0)), y if best < 0 else -y, 0.0)
        if g.sum() < gate * np.sqrt((g * g).sum()):
            return 0.0
    return float(best)


def safe_margin(S, delta, conf=0.95):
    """Menor beta de la lista de márgenes tipificados tal que la cota de Clopper-Pearson del fallo es <= delta.

    S_i = error de ejecución tipificado de la tarea i; hay fallo si S_i > beta.  inf si el archivo no basta.
    """
    s, T = np.sort(S)[::-1], len(S)
    ub = beta_dist.ppf(conf, np.arange(T) + 1, T - np.arange(T))     # con k fallos, k=0..T-1
    ok = np.flatnonzero(ub <= delta)
    return np.inf if len(ok) == 0 else float(s[ok[-1]]) + 1e-6       # deja k=ok[-1] valores por encima


OFF = np.r_[-np.arange(3, 25)[::-1] / 4, np.arange(3, 25) / 4]        # átomos a |x-z0| >= 3/4


def local_law(z0, kind, m, eta=0.25, delta=0.5):
    """Piezas junto al empate z0 y átomos lejos, con los momentos 0..2m de N(0,1) (coma flotante).

    Devuelve (piezas, nodos, pesos).  La masa local es eta*exp(-z0^2/2), a la mitad mientras no sea factible.
    """
    side = {"SA": ((1, 0.5, 0.5), (-1, 0.5, 0.5)), "SB": ((-1, 0.5, 0.5), (1, 0.125, 1.5)),
            "PA": ((1, 1.0, 0.5), (-1, 0.25, 1.5)), "PB": ((-1, 1.0, 0.5), (1, 0.25, 1.5))}[kind]
    x, w = np.polynomial.legendre.leggauss(20); u = (x + 1) / 2; w = w / 2
    H = h_all(2 * m, z0 + OFF)
    H_loc = sum(ms * _piece_h(z0, sg, a, delta, 2 * m, u, w) for sg, ms, a in side)
    sc = 1 / np.sqrt((H**2).sum(0))
    e = eta * np.exp(-z0 * z0 / 2)
    for _ in range(12):
        r = linprog(np.exp(-np.abs(OFF)) * sc, A_eq=H * sc, b_eq=np.eye(2 * m + 1)[0] - e * H_loc, method="highs-ds")
        if r.status == 0:
            return [(sg, e * ms, a) for sg, ms, a in side], z0 + OFF, r.x * sc
        e /= 2
    raise ValueError(f"sin ley factible en z0={z0}")


def _piece_h(z0, sg, a, delta, deg, u, w):
    """E h_j(z0 + sg*delta*V^(1/a)), V uniforme; con V=v^(2a) el integrando es polinómico en v."""
    p = round(2 * a)                                  # V^(1/a)=v^2, dV = p v^(p-1) dv
    return (h_all(deg, z0 + sg * delta * u**2) * (w * p * u ** (p - 1))).sum(1)


def draw_local(z0, kind, m, rng, delta=0.5):
    """Una muestra de local_law por cada z0."""
    out, half = np.empty(len(z0)), 0
    for i, z in enumerate(z0):
        P, x, w = local_law(z, kind, m)
        half += P[0][1] < 0.24 * np.exp(-z * z / 2) * (0.5 if kind[0] == "S" else 1)
        p = np.r_[[q[1] for q in P], w]; k = rng.choice(len(p), p=p / p.sum())
        out[i] = z + P[k][0] * delta * rng.random() ** (1 / P[k][2]) if k < len(P) else x[k - len(P)]
    return out, half / len(z0)

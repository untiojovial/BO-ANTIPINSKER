"""Modelo local del margen: P(0<D<=t) ~ cp t^ap,  P(-t<=D<0) ~ cm t^am.  Todo depende de L=log n.

Riesgo de la regla tau (en escala sqrt(n)*media):
  R(tau) = cp n^{-(1+ap)/2} J(ap,tau) + cm n^{-(1+am)/2} J(am,-tau),   J(a,t)=a int_0^inf s^a Phi(t-s) ds.
"""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import log_ndtr, logsumexp

_X, _W = np.polynomial.legendre.leggauss(40)


def logJ(a, t):
    """log J(a,t), estable para t muy negativo o muy positivo."""
    hi = max(t, 0) + 12.0
    if t < -1:                       # la masa está en s <~ 1/|t|
        hi = 60.0 / abs(t)
    e = np.r_[0, hi * np.geomspace(1e-6, 1, 40)]
    s = ((e[1:] - e[:-1])[:, None] / 2 * _X + (e[1:] + e[:-1])[:, None] / 2).ravel()
    w = ((e[1:] - e[:-1])[:, None] / 2 * _W).ravel()
    return np.log(a) + logsumexp(a * np.log(s) + log_ndtr(t - s) + np.log(w))


class Local:
    def __init__(self, ap, am, cp=1.0, cm=1.0):
        self.ap, self.am, self.cp, self.cm = ap, am, cp, cm
        self.d = (am - ap) / 2       # >0: dominan los positivos, conviene tau<0

    def logR(self, L, tau):
        return np.logaddexp(np.log(self.cp) - (1 + self.ap) / 2 * L + logJ(self.ap, tau),
                            np.log(self.cm) - (1 + self.am) / 2 * L + logJ(self.am, -tau))

    def bayes(self, L):
        b = np.sqrt(2 * abs(self.d) * L + 60)
        g = np.linspace(-b, b, 241)
        i = int(np.argmin([self.logR(L, t) for t in g]))
        r = minimize_scalar(lambda t: self.logR(L, t), bounds=(g[max(i - 1, 0)], g[min(i + 1, 240)]),
                            method="bounded", options=dict(xatol=1e-9))
        return r.fun, r.x


def log_price(A, B, L):
    (ra, ta), (rb, tb) = A.bayes(L), B.bayes(L)
    f = lambda t: (A.logR(L, t) - ra, B.logR(L, t) - rb)
    lo, hi = min(ta, tb), max(ta, tb)
    s = 1 if ta <= tb else -1
    for _ in range(60):
        t = (lo + hi) / 2
        a, b = f(t)
        if s * (a - b) > 0:
            hi = t
        else:
            lo = t
    return max(f(t)), t


def predicted_exponent(A, B):
    """Exponente polinómico límite del precio: min(|dA|,|dB|) si los signos son opuestos, 0 si no."""
    return min(abs(A.d), abs(B.d)) if A.d * B.d < 0 else 0.0

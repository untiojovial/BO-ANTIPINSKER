"""Juego del margen: n observaciones de N(Delta,1), decidir el signo, pérdida |Delta| si se falla.

Las reglas de umbral 'elegir + si sqrt(n)*media > tau' son clase completa (docs/THEORY.md, Lema 2).
Todas las integrales se encierran con aritmética de bolas (Arb).
"""
from functools import lru_cache
from flint import acb, arb, ctx, fmpq


def q(f):
    return arb(fmpq(f.numerator, f.denominator)) if hasattr(f, "numerator") else arb(f)


def Phi(z):
    return (-z / acb(2).sqrt()).erfc() / 2


@lru_cache(maxsize=200000)
def _piece(a, delta, n, tau, prec):
    """int_0^delta t * a t^(a-1)/delta^a * Phi(tau - sqrt(n) t) dt, con t=delta*u^2."""
    p = int(2 * a + 1)
    assert p == 2 * a + 1
    R, d, t = arb(n).sqrt(), q(delta), arb(tau)
    c = R * d
    return 2 * q(a) * d * acb.integral(lambda u, _: u**p * Phi(t - c * u * u), 0, 1,
                                       rel_tol=arb(2) ** (-30), abs_tol=arb(2) ** (-6000)).real


@lru_cache(maxsize=200000)
def _bump(x, h, n, tau, prec):
    """E[(x+hT) Phi(tau - sqrt(n)(x+hT))], T triangular, x>h>0."""
    R, t, xx, hh = arb(n).sqrt(), arb(tau), q(x), q(h)
    f = lambda sg: acb.integral(lambda u, _: (1 - u) * (xx + sg * hh * u) * Phi(t - R * (xx + sg * hh * u)), 0, 1,
                                rel_tol=arb(2) ** (-30), abs_tol=arb(2) ** (-6000)).real
    return f(1) + f(-1)


def loss_side(law, n, tau, side):
    """Pérdida por márgenes del lado dado.  Con side=+1 crece en tau; con side=-1 decrece."""
    R, s = arb(n).sqrt(), arb(0)
    for sd, w, a, d in law.pieces:
        if sd == side:
            s += q(w) * _piece(a, d, n, side * tau, ctx.prec)
    for x, w in law.atoms:
        if x * side > 0:
            s += q(w) * (_bump(abs(x), law.width, n, side * tau, ctx.prec) if law.width
                         else q(abs(x)) * Phi(arb(side * tau) - R * q(abs(x))).real)
    return s


def risk(law, n, tau):
    return loss_side(law, n, tau, 1) + loss_side(law, n, tau, -1)


def bayes(law, n, lo=None, hi=None, it=60):
    """(U, tau): techo certificado del riesgo de Bayes (riesgo de una regla explícita casi óptima)."""
    import math
    b = 0.75 * math.sqrt(n) + 2
    lo, hi = -b if lo is None else lo, b if hi is None else hi
    val = lambda t: float(risk(law, n, t).log().mid())
    grid = [lo + (hi - lo) * i / 24 for i in range(25)]
    v = [val(t) for t in grid]
    i = min(range(25), key=v.__getitem__)
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, 24)]
    g = (math.sqrt(5) - 1) / 2
    x, y = hi - g * (hi - lo), lo + g * (hi - lo)
    fx, fy = val(x), val(y)
    for _ in range(it):
        if hi - lo < 1e-6:
            break
        if fx < fy:
            hi, y, fy = y, x, fx
            x = hi - g * (hi - lo); fx = val(x)
        else:
            lo, x, fx = x, y, fy
            y = lo + g * (hi - lo); fy = val(y)
    t = round((lo + hi) / 2, 6)
    return risk(law, n, t), t


def price(A, B, n, UA=None, UB=None, it=50):
    """(techo, suelo, tau) del precio minimax min_tau max_P R_P(tau)/R*_P frente a techos U_P.

    Techo: valor en un tau concreto (aproximado: usa U_P en lugar de R*_P).
    Suelo certificado: en [x,y], max_P (neg_P(y)+pos_P(x))/U_P, válido para todo tau.
    """
    (UA, ta), (UB, tb) = UA or bayes(A, n), UB or bayes(B, n)
    lo, hi = sorted((ta, tb))
    f = lambda t: (risk(A, n, t) / UA, risk(B, n, t) / UB)
    up = 1 if ta < tb else -1          # al subir tau empeora A si ta<tb
    for _ in range(it):
        t = (lo + hi) / 2
        a, b = f(t)
        if (float((a / b).log().mid()) > 0) == (up > 0):
            hi = t
        else:
            lo = t
        if hi - lo < 1e-7:
            break
    a, b = f(t)
    return max(a, b, key=lambda z: float(z.mid())), t, (UA, ta), (UB, tb)


def floor_certificate(A, B, n, UA, UB, target, depth=16, span=None):
    """Demuestra que min_tau max_P R_P(tau)/U_P >= target para TODO tau real."""
    import math
    T = target if isinstance(target, arb) else arb(str(target))
    s = span or (0.75 * math.sqrt(n) + 6)
    side = {}

    def part(name, law, t, sd):
        k = (name, t, sd)
        if k not in side:
            side[k] = loss_side(law, n, t, sd)
        return side[k]
    laws = (("A", A, UA), ("B", B, UB))
    # colas: tau<=-s usa neg(-s); tau>=s usa pos(s)
    if not any(bool(part(k, L, -s, -1) / U >= T) for k, L, U in laws):
        return False, 0
    if not any(bool(part(k, L, s, 1) / U >= T) for k, L, U in laws):
        return False, 0
    stack, cells = [(-s, s, 0)], 0
    while stack:
        x, y, d = stack.pop()
        if any(bool((part(k, L, y, -1) + part(k, L, x, 1)) / U >= T) for k, L, U in laws):
            cells += 1
        elif d == depth:
            return False, cells
        else:
            m = (x + y) / 2
            stack += [(x, m, d + 1), (m, y, d + 1)]
    return True, cells

"""Leyes exactas del margen con los mismos momentos 0..2m que N(0,1).  Todo en Fraction.

Una ley = piezas locales junto al empate (Delta=0) + átomos racionales lejos de él.
Pieza (lado, masa, a, delta): densidad masa*a*t^(a-1)/delta^a para t=|Delta| en (0,delta).
Una masa puede ser negativa si la densidad total de ese lado es >= 0: C t^j (delta-t) usa dos piezas.
Con width=h>0 cada átomo x se sustituye por la densidad triangular continua en [x-h, x+h].
"""
from dataclasses import dataclass, field
from fractions import Fraction as F
from math import comb
import numpy as np


def gauss_moment(j):
    if j % 2:
        return F(0)
    r = 1
    for i in range(1, j, 2):
        r *= i
    return F(r)


def bump_moment(x, h, j):
    """E (x+hT)^j con T triangular en (-1,1); con h=0 es x^j."""
    return sum((comb(j, i) * x ** (j - i) * h**i * F(2, (i + 1) * (i + 2)) for i in range(0, j + 1, 2)), F(0)) if h else x**j


@dataclass(frozen=True)
class Law:
    pieces: tuple            # ((lado +1/-1, masa, a, delta), ...)
    atoms: tuple             # ((x, peso), ...)
    name: str = ""
    width: F = F(0)

    def moment(self, j):
        s = sum((w * bump_moment(x, self.width, j) for x, w in self.atoms), F(0))
        return s + sum((sd**j * w * d**j * a / (a + j) for sd, w, a, d in self.pieces), F(0))

    def mirror(self, name=""):
        return Law(tuple((-s, w, a, d) for s, w, a, d in self.pieces),
                   tuple((-x, w) for x, w in self.atoms), name, self.width)


def _solve(M, y):
    M = [list(r) + [z] for r, z in zip(M, y)]
    n = len(M)
    for i in range(n):
        p = next(j for j in range(i, n) if M[j][i] != 0)
        M[i], M[p] = M[p], M[i]
        M[i] = [v / M[i][i] for v in M[i]]
        for j in range(n):
            if j != i and M[j][i] != 0:
                M[j] = [u - M[j][i] * v for u, v in zip(M[j], M[i])]
    return [r[-1] for r in M]


def complete(pieces, order, gap, step=F(1, 4), xmax=6, name="", width=F(0)):
    """Añade átomos en |x|>=gap para igualar los momentos 0..order de N(0,1) (order par).

    Un programa lineal elige el soporte; los pesos se resuelven después en aritmética exacta.
    """
    from scipy.optimize import linprog
    grid = [k * step for k in range(int(-xmax / step), int(xmax / step) + 1) if abs(k * step) >= gap]
    loc = Law(tuple(pieces), ())
    rhs = [gauss_moment(j) - loc.moment(j) for j in range(order + 1)]
    x = np.array([float(g) for g in grid])
    A = np.array([[float(bump_moment(g, width, j)) for g in grid] for j in range(order + 1)])
    sc = np.abs(A).max(1)
    # objetivo: preferir átomos lejos del empate
    r = linprog(np.exp(-np.abs(x)), A_eq=A / sc[:, None], b_eq=np.array([float(b) for b in rhs]) / sc, method="highs-ds")
    if r.status != 0:
        raise ValueError(f"sin solución: {name or pieces}")
    sup = [g for g, w in zip(grid, r.x) if w > 1e-12]
    k = order + 1
    if len(sup) < k:  # vértice degenerado: completar con nodos y comprobar signo
        sup += [g for g in grid if g not in sup][: k - len(sup)]
    w = _solve([[bump_moment(g, width, j) for g in sup] for j in range(k)], rhs)
    if any(v < 0 for v in w):
        raise ValueError("peso negativo")
    law = Law(tuple(pieces), tuple((g, v) for g, v in sorted(zip(sup, w)) if v > 0), name, width)
    assert all(law.moment(j) == gauss_moment(j) for j in range(order + 1))
    return law


H = F(1, 2)
DELTA, ETA, GAP = F(1, 2), F(1, 4), F(3, 4)


def pair_O(order):
    """Signos opuestos: junto al empate A solo tiene márgenes positivos (densidad ~ t^(-1/2)); B=-A."""
    A = complete([(1, ETA, H, DELTA)], order, GAP, name=f"A_O{order}")
    return A, A.mirror(f"B_O{order}")


def pair_S(order):
    """Equilibrada frente a sesgada: A tiene a+=a-=1/2; B tiene a-=1/2 y a+=3/2 (masa menor)."""
    A = complete([(1, ETA / 2, H, DELTA), (-1, ETA / 2, H, DELTA)], order, GAP, name=f"A_S{order}")
    B = complete([(-1, ETA / 2, H, DELTA), (1, ETA / 8, F(3, 2), DELTA)], order, GAP, name=f"B_S{order}")
    return A, B


def pair_P(order):
    """Signos opuestos con ambos lados presentes: A tiene a+=1/2, a-=3/2; B=-A.  Precio polinómico."""
    A = complete([(1, ETA, H, DELTA), (-1, ETA / 4, F(3, 2), DELTA)], order, GAP, name=f"A_P{order}")
    return A, A.mirror(f"B_P{order}")


def pair_K(order):
    """Densidad continua, acotada y de soporte compacto (Hipótesis 7.1 de Kato), nula en el empate.

    Junto a 0: C t(delta-t) para Delta>0 y C' t^2(delta-t) para Delta<0; lejos, picos triangulares.  B=-A.
    """
    d, c, e = DELTA, F(6), F(6)
    P = [(1, c * d**3 / 2, F(2), d), (1, -c * d**3 / 3, F(3), d),
         (-1, e * d**4 / 3, F(3), d), (-1, -e * d**4 / 4, F(4), d)]
    A = complete(P, order, GAP, name=f"A_K{order}", width=F(1, 4))
    return A, A.mirror(f"B_K{order}")

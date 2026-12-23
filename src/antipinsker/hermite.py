"""Hermite ortonormal, número de Christoffel y cota de Chebyshev-Markov-Stieltjes para N(0,1).

lam(m, z)  = 1 / sum_{j<=m} h_j(z)^2 = máxima masa en {z} de una ley con los momentos 0..2m de N(0,1).
cms(m, z)  = sup P(X <= z) sobre la misma clase = masa hasta z (incluido) de la representación canónica.
"""
import numpy as np
from numpy.polynomial import hermite_e as He
from scipy.linalg import eigh_tridiagonal


def h_all(m, z):
    """Matriz [h_0(z),...,h_m(z)] de polinomios de Hermite ortonormales."""
    z = np.atleast_1d(np.asarray(z, float))
    H = np.empty((m + 1, z.size))
    H[0] = 1.0
    if m >= 1:
        H[1] = z
    for j in range(1, m):
        H[j + 1] = (z * H[j] - np.sqrt(j) * H[j - 1]) / np.sqrt(j + 1)
    return H


def lam(m, z):
    return 1.0 / (h_all(m, z) ** 2).sum(0)


def canonical(m, z):
    """(nodos, pesos) de la representación canónica con un nodo en z (matriz de Jacobi modificada).

    Tiene m+1 nodos e iguala los momentos 0..2m.  Si h_m(z)=0 un nodo se va a infinito y quedan m.
    """
    h = h_all(m, z)[:, 0]
    if m == 0:
        return np.array([z]), np.array([1.0])
    if abs(h[m]) < 1e-12:
        x, w = He.hermegauss(m)
        return x, w / w.sum()
    # último coeficiente diagonal b: z h_m - sqrt(m) h_{m-1} - b h_m = 0
    b = z - np.sqrt(m) * h[m - 1] / h[m]
    d = np.zeros(m + 1); d[m] = b
    x, V = eigh_tridiagonal(d, np.sqrt(np.arange(1, m + 1)))
    return x, V[0] ** 2


def cms(m, z):
    x, w = canonical(m, z)
    return float(w[x <= z + 1e-9 * (1 + abs(z))].sum())

"""Exp. 1B/1C: arrepentimiento simple estándar.  Bayes bajo el GP frente a leyes de M_2m(mu,K) con igual kernel.

Uso: e1b_simple_regret.py {est|warp} n orden   (orden 0 = el propio GP; un proceso por caso)
"""
import sys
from common import save
import numpy as np
from antipinsker.bo import *

kern, n, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) // 2
warp = None if kern == "est" else (lambda x: x**0.35)      # comprime la zona izquierda: no estacionario
X = np.linspace(0.02, 1, 8); K = matern52(X, 0.25, warp)
F = Fibre(K, 1, 6); sigma, N = 0.5, 3000 if n <= 400 else 2000
eps = 0.75 * sigma / (np.sqrt(n) * F.s * np.abs(F.h).max())
pol = ("EI", "UCB", "TS", "KG", "EI-MC", "TOP2") if n <= 100 else ("UCB", "KG", "EI-MC")
rng = np.random.default_rng([11, n, m, kern == "warp"])
f = F.draw(N, rng, "GP" if m == 0 else "M", m, eps)
row = dict(kernel=kern, n=n, sigma=sigma, eps=eps, N=N, orden=2 * m)
if m:
    row["suelo"] = F.floor(20000, rng, m, n, sigma, eps)
for a in pol:
    row[a] = run(f, K, sigma, n, a, rng, {n})[n]
print(row)
save(f"e1b_{kern}_n{n}_o{2 * m}", row)

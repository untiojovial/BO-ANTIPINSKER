"""Fase 4, exp. 1 (cont.): valor del historial en el juego del margen y reparto tareas x lecturas.

Uso: e4b_history.py {P|S|K} {1000|10000}  |  e4b_history.py k {2|4|6}   [piloto]
"""
import sys
from common import save
import numpy as np
from scipy.special import ndtr
from antipinsker.eb import fit_threshold
from antipinsker.history import nodes, info
from antipinsker.pairs import *

SEED = 2718281
w, v = sys.argv[1], int(sys.argv[2]); pilot = len(sys.argv) > 3
rng = np.random.default_rng([1 if pilot else SEED, ord(w), v])


def risk_curve(L, n, grid):
    x, p = nodes(L, 200)
    return np.array([(p * np.abs(x) * ndtr(np.sign(x) * t - np.sqrt(n) * np.abs(x))).sum() for t in grid])


def sample(L, N):
    x, p = nodes(L, 200) if L.width else (None, None)
    pr = np.array([float(q[1]) for q in L.pieces] + [float(b) for _, b in L.atoms])
    k = rng.choice(len(pr), size=N, p=pr / pr.sum()); u, out = rng.random(N), np.empty(N)
    for i, (sd, _, a, d) in enumerate(L.pieces):
        j = k == i; out[j] = sd * float(d) * u[j] ** (1 / float(a))
    for i, (z, _) in enumerate(L.atoms):
        out[k == i + len(L.pieces)] = float(z)
    return out


if w == "k":                                            # reparto óptimo con la pareja O de orden v
    A, B = pair_O(v); reps = 400 if pilot else 4000
    P, Q = nodes(A), nodes(B); out = []
    for s in (1, 2, 4, 8, 16, 32, 64, 128):
        from scipy.special import logsumexp
        ld = lambda y, N: logsumexp(-0.5 * s * (y[:, None] - N[0]) ** 2, b=N[1], axis=1)
        D = np.concatenate([sample(A, 100000) + rng.standard_normal(100000) / np.sqrt(s)])
        l = ld(D, P) - ld(D, Q)                        # cociente de verosimilitudes de una tarea bajo A
        err = lambda T: float((rng.choice(l, size=(reps, T)).sum(1) < 0).mean())   # por simetría, igual bajo B
        hi = 1
        while err(hi) > 0.05 and hi < 40000 and hi * reps < 4e7:
            hi *= 2
        lo = hi // 2
        for _ in range(9):
            if hi - lo <= max(1, hi // 100):
                break
            mid = (lo + hi) // 2
            lo, hi = (mid, hi) if err(mid) > 0.05 else (lo, mid)
        out.append(dict(s=s, T=hi, producto=hi * s, chernoff=info(P, Q, s)[2]))
        print(v, out[-1], flush=True)
    if not pilot:
        save(f"e4b_k_o{v}", dict(orden=v, error=0.05, filas=out))
else:
    n = v; grid = np.linspace(-12, 12, 4801); out = []
    for name, L in zip("AB", dict(P=pair_P, S=pair_S, K=pair_K)[w](4)):
        if L.width:
            break
        R = risk_curve(L, n, grid); best = R.min()
        row = dict(ley=name, GP=float(np.interp(0, grid, R) / best), tau=float(grid[R.argmin()]), EB={})
        for T in (100, 1000, 10000, 100000):
            reps = (200 if T < 1e5 else 60) if not pilot else 10
            q = []
            for _ in range(reps):
                D = sample(L, T); yb = D * np.sqrt(n) + rng.standard_normal(T); y = D + rng.standard_normal(T) / np.sqrt(n)
                q.append([np.interp(fit_threshold(yb, y, np.sqrt(6 * np.log(n)), g), grid, R) / best for g in (1.5, 0.0)])
            q = np.array(q)
            row["EB"][T] = dict(media=q.mean(0).tolist(), ee=(q.std(0) / np.sqrt(reps)).tolist(), q90=np.quantile(q, 0.9, axis=0).tolist())
        out.append(row); print(w, n, row, flush=True)
    if not pilot:
        save(f"e4b_{w}_n{n}", dict(pareja=w, n=n, filas=out))

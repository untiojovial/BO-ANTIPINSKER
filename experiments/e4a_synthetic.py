"""Fase 4, exp. 1: arrepentimiento simple en 8 puntos con media y kernel exactos (ver PROTOCOL_EXPERIMENTS.md).

Uso: e4a_synthetic.py {est|warp} {GP|SA|SB|PA|PB|M} orden [piloto]
"""
import sys
from common import save
import numpy as np
from antipinsker.bo import *
from antipinsker.eb import *

SEED = 48151623
kern, law, o = sys.argv[1], sys.argv[2], int(sys.argv[3])
pilot = len(sys.argv) > 4
m, n, sigma = o // 2, 100, 0.1
NA, NE = (3200, 1600) if pilot else (12800, 6400)
LIM, GATE = np.sqrt(6 * np.log(n)), 1.5
warp = None if kern == "est" else (lambda x: x**0.35)
X = np.linspace(0.02, 1, 8); K = matern52(X, 0.25, warp); F = Fibre(K, 1, 6)
eps = 0.7517915 * sigma / (np.sqrt(n) * F.s * np.abs(F.h).max())
key = [1 if pilot else SEED, int(kern == "warp"), ("GP", "SA", "SB", "PA", "PB", "M").index(law), o]
rng = np.random.default_rng(key)
half = 0.0
if law in ("GP", "M"):
    f = F.draw(NA + NE, rng, law, m, eps)
else:
    w = F.sample_w(NA + NE, rng)
    z, half = draw_local(F.tie(w), law, m, rng)
    f = w + F.s * z[:, None] * F.h
row = dict(kernel=kern, ley=law, orden=o, n=n, sigma=sigma, NA=NA, NE=NE, reducidas=half, politicas={})
if law == "M":
    row["suelo"] = F.floor(40000, rng, m, n, sigma, eps)
ix, ev, A = np.arange(NA + NE), slice(NA, None), ut_matrix(len(X))
se = lambda v: float(v.std() / np.sqrt(len(v)))


def evaluate(name, M, C, f):
    U, p, q = two_groups(M, C, F.up, F.dn)
    fp, fq, best = f[ix, p], f[ix, q], f.max(1)
    y = fp - fq + sigma * np.sqrt(4 / n) * rng.standard_normal(len(U))    # n/2 lecturas extra de cada candidato
    R = lambda t: np.where(U[ev] > t, (best - fp)[ev], (best - fq)[ev])
    r0 = R(0.0); dec = (np.abs(fp - fq) * ((U > 0) != (fp > fq)))[ev]
    grid = np.linspace(-6, 6, 241); g = [R(t).mean() for t in grid]
    res = dict(GP=(float(r0.mean()), se(r0)), decision=float(dec.mean()), oraculo=(float(min(g)), float(grid[int(np.argmin(g))])), EB={})
    for T in (400, 1600, 6400) if not pilot else (400, 1600):
        ts = [fit_threshold(U[i:i + T], y[i:i + T], LIM, GATE) for i in range(0, NA - T + 1, T)]
        D = np.array([R(t) - r0 for t in ts])
        res["EB"][T] = dict(media=float(D.mean() + r0.mean()), dif=float(D.mean()), reps=len(ts), tau=float(np.median(ts)),
                            ee=float(np.hypot(se(D.mean(0)), D.mean(1).std(ddof=1) / np.sqrt(len(ts)))))
    row["politicas"][name] = res
    print(kern, law, o, name, [round(1e4 * x, 2) for x in (res["GP"][0], res["GP"][1], res["decision"], res["oraculo"][0])], res["oraculo"][1],
          {T: (round(1e4 * x["dif"], 2), round(1e4 * x["ee"], 2), round(x["tau"], 2)) for T, x in res["EB"].items()}, flush=True)


for a in ("EI", "UCB", "KG", "EI-MC", "TP-EI", "UBO"):
    M, C = run_post(f, K, sigma, n, a, np.random.default_rng(key + [len(a) * 31 + ord(a[0])]))
    if a != "UBO":
        evaluate(a, M, C, f)
    if a in ("UBO", "EI-MC"):                                   # objetivo robusto: media sobre el ruido de entrada
        evaluate(a + "/robusto", M @ A.T, A @ C @ A.T, f @ A.T)
if not pilot:
    save(f"e4a_{kern}_{law}_o{o}", row)

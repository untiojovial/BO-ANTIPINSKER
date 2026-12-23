"""Fase 4, exp. 3: ajuste de hiperparámetros con archivo de tareas (TabRepo vía Syne Tune; ver PROTOCOL_EXPERIMENTS.md).

Tarea = (conjunto de datos, familia de modelos).  Titular = mejor configuración media del archivo.  Aspirante =
la que recomienda un GP con media y covarianza estimadas en el archivo tras 10 lecturas del pliegue 0.  Pago =
mejora relativa y=(e0-e1)/max(e0,e1) medida en los pliegues 1 y 2, que la política no ve.
Uso: e4d_hpo.py FAMILIA [piloto]      (piloto = datos simulados, no toca los reales)
"""
import os, sys
from common import save, ROOT
import numpy as np
from antipinsker.bo import acquire
from antipinsker.eb import fit_threshold

SEED, R, NEV = 16180339, 20, 10
fam = sys.argv[1]; pilot = len(sys.argv) > 2
if pilot:
    g = np.random.default_rng(0); D0, C0 = 240, 60
    base = g.normal(size=(D0, 1)) + g.normal(size=(D0, 5)) @ g.normal(size=(5, C0)) * 0.05
    E = 0.2 * np.exp(0.3 * base[:, :, None] + 0.02 * g.normal(size=(D0, C0, 3)))
else:
    E = np.load(os.path.join(os.environ["TABREPO"], fam, "objectives_evaluations.npy"))[:, :, :, 0, 0].astype(float)
bad = ~np.isfinite(E)                                   # configuración que falló: el peor error de su tarea y pliegue
E = np.where(bad, np.max(np.where(bad, -np.inf, E), 1, keepdims=True), E); assert np.isfinite(E).all()
nD, nC, _ = E.shape
imp = lambda e0, e1: (e0 - e1) / np.maximum(np.maximum(e0, e1), 1e-12)


def bo(Y, mu, K, s2, rng):
    """EI con 10 lecturas del pliegue 0; Y[d,c] = mejora frente al titular.  Devuelve (aspirante, U)."""
    N, d = Y.shape
    M, C = np.repeat(mu[None], N, 0), np.repeat(K[None], N, 0); ix = np.arange(N)
    for t in range(NEV):
        a = acquire("EI", M, C, s2, t, rng, np.maximum(M.max(1), 0.0))
        c = C[ix, a]; v = c[ix, a] + s2
        M = M + c * ((Y[ix, a] - M[ix, a]) / v)[:, None]
        C = C - c[:, :, None] * (c / v[:, None])[:, None, :]
    j = M.argmax(1)
    return j, M[ix, j] / np.sqrt(np.maximum(C[ix, j, j], 1e-12))


def moments(tr, c0):
    """Media, covarianza (contraída un 10 % a la diagonal) y varianza de ruido estimadas en las tareas `tr`."""
    Y = np.stack([imp(E[tr][:, [c0], k], E[tr][:, :, k]) for k in range(3)], 2)
    A = Y.mean(2); K = np.cov(A.T); K = 0.9 * K + 0.1 * np.diag(np.diag(K)) + 1e-8 * np.eye(nC)
    return A.mean(0), K, float(Y.var(2, ddof=1).mean()) + 1e-8


def tasks(te, tr, rng):
    c0 = int(E[tr].mean(2).argsort(1).argsort(1).mean(0).argmin())       # mejor rango medio en el archivo
    mu, K, s2 = moments(tr, c0)
    j, U = bo(imp(E[te][:, [c0], 0], E[te][:, :, 0]), mu, K, s2, rng)
    ix = np.arange(len(te))
    y = np.stack([imp(E[te][:, c0, k], E[te][ix, j, k]) for k in (1, 2)], 1)
    return U, y


rows, scat = [], []
for r in range(R):
    rng = np.random.default_rng([SEED, r]); P = rng.permutation(nD); nA = 2 * nD // 3
    ar, te = P[:nA], P[nA:]; h = [ar[: nA // 2], ar[nA // 2:]]
    U1, y1 = tasks(h[1], h[0], rng); U2, y2 = tasks(h[0], h[1], rng)     # ajuste cruzado dentro del archivo
    Ua, ya = np.r_[U1, U2], np.r_[y1, y2]
    Ut, yt = tasks(te, ar, rng); v = yt.mean(1)
    V = lambda t: float((v * (Ut > t)).mean())
    p = rng.permutation(len(Ua)); half = p[: len(p) // 2]
    taus = dict(EB=fit_threshold(Ua, ya.mean(1), 4.0, 1.5), EB_sin_filtro=fit_threshold(Ua, ya.mean(1), 4.0),
                EB_1pliegue=fit_threshold(Ua, ya[:, 0], 4.0, 1.5), EB_mitad_2pliegues=fit_threshold(Ua[half], ya[half].mean(1), 4.0, 1.5))
    rows.append(dict(nunca=0.0, siempre=float(v.mean()), GP=V(0.0), un_ee=V(1.0), oraculo=max(V(t) for t in np.linspace(-6, 6, 241)),
                     **{k: V(t) for k, t in taus.items()}, taus=taus))
# simetría local: una pasada cruzada sobre todos los conjuntos
rng = np.random.default_rng([SEED, 999]); P = rng.permutation(nD); a, b = P[: nD // 2], P[nD // 2:]
Ua, ya = tasks(b, a, rng); Ub, yb = tasks(a, b, rng)
loc = dict(dataset=[int(i) for i in np.r_[b, a]], U=np.r_[Ua, Ub].tolist(), y=np.r_[ya, yb].tolist())
m = lambda k: float(np.mean([q[k] for q in rows]))
print(fam, {k: round(1e3 * m(k), 2) for k in rows[0] if k != "taus"}, "tau", np.round([q["taus"]["EB"] for q in rows], 2)[:8], flush=True)
if not pilot:
    save(f"e4d_{fam}", dict(familia=fam, nD=nD, nC=nC, repeticiones=rows, local=loc))

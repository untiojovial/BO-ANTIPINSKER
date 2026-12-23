"""Pruebas de estrés de los enunciados de docs/THEORY.md (Fase 2).  Buscan contraejemplos, no ilustran."""
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import gamma
from scipy.stats import norm
from antipinsker.hermite import canonical, cms, lam
from antipinsker.eb import fit_threshold
from antipinsker.pairs import pair_P, pair_S

CS, TS = 0.16997120747, 0.7517915247
rng = np.random.default_rng(20260201)


def risk_atoms(x, w, n, tau, sig=1.0):
    r = np.sqrt(n) / sig
    return sum(p * abs(d) * norm.cdf(np.sign(d) * tau - r * abs(d)) for d, p in zip(x, w))


def bayes_atoms(x, w, n, sig=1.0):
    g = np.linspace(-12, 12, 2401)
    v = risk_atoms(x, w, n, g, sig)
    i = int(np.argmin(v)); a, b = g[max(i - 1, 0)], g[min(i + 1, 2400)]
    return min(v[i], minimize_scalar(lambda t: risk_atoms(x, w, n, t, sig), bounds=(a, b), method="bounded", options=dict(xatol=1e-10)).fun)


def test_lema_1_2_trayectoria_adaptativa():
    """La trayectoria simulada con n normales iid tiene la misma ley que la directa, con política adaptativa."""
    N, n, s = 200000, 4, 0.7
    w, e = np.array([0.3, -0.2, 0.1]), np.array([1.0, -0.6, 0.0])
    def run(z, reduc):
        x, S = np.zeros(N, int), np.zeros(N)
        ys = []
        for _ in range(n):
            if reduc:
                r = e[x] / np.abs(e).max()
                y = w[x] + r * (z * np.abs(e).max() + s * rng.standard_normal(N)) + np.sqrt(1 - r**2) * s * rng.standard_normal(N)
            else:
                y = w[x] + z * e[x] + s * rng.standard_normal(N)
            S += y * (x + 1); x = (np.floor(3 * norm.cdf(S)) % 3).astype(int)    # diseño que depende del pasado
            ys.append(y)
        Y = np.array(ys)
        return np.r_[Y.mean(1), (Y @ Y.T / N).ravel(), [np.mean(x == k) for k in range(3)], np.mean(np.cos(S))]
    for z in (-1.1, 0.8):
        assert np.abs(run(z, True) - run(z, False)).max() < 0.03


def test_lema_1_3_segunda_diferencia():
    for _ in range(300):
        w, e = rng.normal(size=6), rng.normal(size=6)
        M = lambda z: (w + z * e).max()
        z, h = rng.normal(), rng.uniform(0.01, 2)
        D = M(z + h) + M(z - h) - 2 * M(z)
        r = (M(z + h) - (w + (z + h) * e)) + (M(z - h) - (w + (z - h) * e))
        J = (M(z + 1e-7) + M(z - 1e-7) - 2 * M(z)) / 1e-7
        assert r.min() >= D - 1e-12 and D >= J * h - 1e-5


@pytest.mark.parametrize("m", [1, 2, 3, 6, 11])
@pytest.mark.parametrize("z0", [0.3, -1.2])
def test_teorema_1_4_y_1_5(m, z0):
    """Riesgo de Bayes exacto del prior de la prueba: por encima de la cota y casi igual a la constante."""
    for n in (4, 100, 10**4, 10**6):
        h = TS / np.sqrt(n)
        x, w = zip(*(canonical(m, z0 + sg * h) for sg in (1, -1)))
        x, w = np.concatenate(x) - z0, np.concatenate(w) / 2
        low = CS / np.sqrt(n) * min(lam(m, z0 + h)[0], lam(m, z0 - h)[0])
        R = bayes_atoms(x, w, n)
        assert R >= low * (1 - 1e-9)
    assert abs(R * np.sqrt(n) / (CS * lam(m, z0)[0]) - 1) < 0.02


def test_proposicion_1_6_sin_quiebro():
    """f=zx-x^2 en [-1,1]: R <= sigma^2/(4n) para cualquier z."""
    g, wt = np.polynomial.hermite_e.hermegauss(80); wt = wt / wt.sum()
    M = lambda z: np.where(abs(z) <= 2, z * z / 4, abs(z) - 1)
    for n in (4, 50, 1000):
        for z in np.linspace(-3, 3, 41):
            zh = z + g / np.sqrt(n); d = np.clip(zh / 2, -1, 1)
            assert ((M(z) - (z * d - d * d)) * wt).sum() <= 1 / (4 * n) + 1e-12


def J(a, t):
    return a * quad(lambda v: v**a * norm.cdf(t - v), 0, max(t, 0) + 12, limit=400, epsabs=0, epsrel=1e-10)[0]


@pytest.mark.parametrize("a", [0.5, 1.0, 1.5, 3.0])
def test_lema_2_2_asintoticas(a):
    assert abs(J(a, 60.0) / (a / (1 + a) * 60 ** (1 + a)) - 1) < 0.01
    t = 30.0
    assert abs(J(a, -t) / (a * gamma(1 + a) * norm.pdf(t) * t ** -(2 + a)) - 1) < 0.03


@pytest.mark.parametrize("a", [0.3, 1.0, 4.0])
def test_simetria_local_umbral_cero(a):
    f = [J(a, t) + J(a, -t) for t in (0, 0.2, 0.5, 1, 2)]
    assert all(x < y for x, y in zip(f, f[1:]))


def test_teorema_3_1_a_barrera():
    """El cociente con historial no baja de (1-TV)*precio en un caso discreto resuelto por programación lineal."""
    from scipy.optimize import linprog
    n = 40
    A = (np.array([.3, -.05, -1.]), np.array([.3, .4, .3])); B = (-A[0], A[1])
    RA, RB = bayes_atoms(*A, n), bayes_atoms(*B, n)
    taus = np.linspace(-8, 8, 801)
    rA, rB = risk_atoms(*A, n, taus) / RA, risk_atoms(*B, n, taus) / RB
    C = np.maximum(rA, rB).min()
    for qa in (0.5, 0.6, 0.8, 0.95):              # historial binario con TV = 2qa-1
        K = len(taus); c = np.r_[np.zeros(2 * K), 1]
        Aub = np.array([np.r_[qa * rA, (1 - qa) * rA, -1], np.r_[(1 - qa) * rB, qa * rB, -1]])
        Aeq = np.array([np.r_[np.ones(K), np.zeros(K), 0], np.r_[np.zeros(K), np.ones(K), 0]])
        v = linprog(c, A_ub=Aub, b_ub=[0, 0], A_eq=Aeq, b_eq=[1, 1]).fun
        assert v >= (1 - (2 * qa - 1)) * C - 1e-9


@pytest.mark.parametrize("m", [1, 2, 3])
def test_teorema_4_1_b_una_sola_ley(m):
    """f=(f1,f2,f*): la ley por fibras conserva los momentos y su fallo dado D_n es E[Lambda_m(zeta)|D_n]."""
    from itertools import combinations_with_replacement as cwr
    K = np.array([[1, .5, .4], [.5, 1, .7], [.4, .7, 1.]]); b = np.linalg.solve(K[:2, :2], K[:2, 2])
    s = np.sqrt(K[2, 2] - K[2, :2] @ b); tau = -1.1
    g, wg = np.polynomial.hermite_e.hermegauss(60); wg = wg / wg.sum()
    L = np.linalg.cholesky(K[:2, :2])
    rows, ps = [], []
    for i in range(60):
        for j in range(60):
            f12 = L @ np.array([g[i], g[j]]); mean = b @ f12
            x, w = canonical(m, (tau - mean) / s)
            for u, p in zip(x, w):
                rows.append([*f12, mean + s * u]); ps.append(wg[i] * wg[j] * p)
    F, P = np.array(rows), np.array(ps)
    iss = lambda idx: (1 if not idx else sum(K[idx[0], idx[k]] * iss(idx[1:k] + idx[k + 1:]) for k in range(1, len(idx))) if len(idx) % 2 == 0 else 0)
    for r in range(1, 2 * m + 1):
        for idx in cwr(range(3), r):
            assert abs((P * np.prod(F[:, idx], axis=1)).sum() - iss(idx)) < 2e-6
    # dos lecturas ruidosas: posterior directa frente a la fórmula
    y, sn = np.array([-1.5, -1.0]), 0.6
    lk = np.exp(-((F[:, :2] - y) ** 2).sum(1) / (2 * sn**2)) * P
    fail = lk[F[:, 2] <= tau + 1e-7].sum() / lk.sum()
    G = np.array([[g[i], g[j]] for i in range(60) for j in range(60)]) @ L.T; WG = np.outer(wg, wg).ravel()
    lg = np.exp(-((G - y) ** 2).sum(1) / (2 * sn**2)) * WG; ze = (tau - G @ b) / s
    form = (lg * [cms(m, z) for z in ze]).sum() / lg.sum(); gp = (lg * norm.cdf(ze)).sum() / lg.sum()
    assert abs(fail - form) < 1e-6 and form > gp


def sample(L, N):
    ps = np.array([float(p[1]) for p in L.pieces] + [float(w) for _, w in L.atoms])
    k = rng.choice(len(ps), size=N, p=ps / ps.sum()); u = rng.random(N); out = np.empty(N)
    for i, (sd, _, a, d) in enumerate(L.pieces):
        out[k == i] = sd * float(d) * u[k == i] ** (1 / float(a))
    for i, (x, _) in enumerate(L.atoms):
        out[k == i + len(L.pieces)] = float(x)
    return out


@pytest.mark.parametrize("pair", [pair_P, pair_S])
def test_teorema_5_1_b(pair):
    """Exceso medio de la regla con historial: por debajo de (8+g) sqrt(v_L/T), y decreciente con T."""
    n = 30
    for L in pair(4):
        big = sample(L, 400000); g = np.linspace(-6, 6, 241)
        R = np.array([(np.abs(big) * norm.cdf(np.sign(big) * t - np.sqrt(n) * np.abs(big))).mean() for t in g])
        U = np.sqrt(n) * big + rng.standard_normal(len(big))
        for lim, gate in ((np.inf, 0.0), (3.0, 0.0), (3.0, 1.5)):
            vL = ((big**2 + 1 / n) * (np.abs(U) <= lim)).mean(); best = R[np.abs(g) <= lim].min(); ex = []
            for T in (100, 3000):
                e = []
                for _ in range(60):
                    D = sample(L, T)
                    t = fit_threshold(np.sqrt(n) * D + rng.standard_normal(T), D + rng.standard_normal(T) / np.sqrt(n), lim, gate)
                    assert abs(t) <= lim
                    e.append(np.interp(t, g, R) - best)
                ex.append(np.mean(e)); assert ex[-1] <= (8 + gate) * np.sqrt(vL / T)
            assert ex[1] < ex[0] + 1e-4


def test_umbral_optimo_por_fuerza_bruta():
    for _ in range(200):
        T = rng.integers(1, 12); U, y = rng.normal(size=T) * 2, rng.normal(size=T)
        t = fit_threshold(U, y); val = lambda s: y[U > s].sum()
        cand = np.r_[U, U - 1e-9, -1e9, 1e9]
        assert val(t) >= max(val(s) for s in cand) - 1e-9


def test_corolario_1_8_conjuntos_finitos():
    """Riesgo bajo el GP con reparto uniforme en 5 puntos: por debajo de la cota D sigma^2/(2n') por pareja, y de orden 1/n."""
    x = np.linspace(0, 1, 5); K = np.exp(-np.abs(x[:, None] - x[None]) / 0.4); f = rng.standard_normal((400000, 5)) @ np.linalg.cholesky(K).T
    v = K.diagonal()[:, None] + K.diagonal()[None] - 2 * K; D = 1 / np.sqrt(2 * np.pi * v[~np.eye(5, dtype=bool)]); R = []
    for k in (20, 80, 320):
        j = (f + rng.standard_normal(f.shape) / np.sqrt(k)).argmax(1); R.append((f.max(1) - f[np.arange(len(f)), j]).mean())
        assert R[-1] <= (D / (2 * k)).sum()
    assert 3.2 < R[0] / R[1] < 4.8 and 3.2 < R[1] / R[2] < 4.8


def test_teorema_3_1_b_el_reparto_necesita_medias_iguales():
    """Con medias distintas C(s)/s decrece desde Delta_1^2/8 y no hay s* positivo; con media y varianza iguales el maximo es interior."""
    def C(s, A, B):
        x = np.linspace(-12 - 4 * np.sqrt(s), 12 + 4 * np.sqrt(s), 20001); q = [sum(p * np.exp(-((x - np.sqrt(s) * t) ** 2) / 2) for t, p in L.items()) / np.sqrt(2 * np.pi) for L in (A, B)]
        return -min(np.log((q[0] ** l * q[1] ** (1 - l)).sum() * (x[1] - x[0])) for l in np.linspace(0.02, 0.98, 97))
    S = np.array([1e-2, 0.1, 0.3, 1, 3, 10, 30, 100])
    r = np.array([C(s, {-1: 0.5, 1: 0.5}, {-1: 0.4, 1: 0.6}) / s for s in S])
    assert (np.diff(r) < 0).all() and abs(r[0] / (0.2**2 / 8) - 1) < 0.02
    A = {-0.5: 0.8, 2: 0.2}; B = {0.5: 0.8, -2: 0.2, }  # media 0 y varianza 1; soportes a distancia 1, asi que solo se mira s pequeno
    assert abs(sum(t * p for t, p in A.items())) < 1e-12 and abs(sum(t * t * p for t, p in A.items()) - 1) < 1e-12
    q = np.array([C(s, A, B) / s for s in (1e-2, 0.03, 0.1, 0.3)]); assert (np.diff(q) > 0).all() and q[0] < 0.05 * q[-1]

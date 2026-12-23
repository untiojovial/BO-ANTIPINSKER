"""Exactitud de momentos, invariancias y cotas.  Se ejecuta en menos de un minuto."""
from fractions import Fraction as F
import numpy as np
import pytest
from flint import arb, ctx
from scipy.integrate import quad
from scipy.stats import norm

from antipinsker import bo, hermite, history, margin, pairs, phase, safety

ORD = (2, 4, 6)
FAM = dict(O=pairs.pair_O, P=pairs.pair_P, S=pairs.pair_S, K=pairs.pair_K)


@pytest.mark.parametrize("o", ORD)
@pytest.mark.parametrize("f", FAM)
def test_momentos_exactos(f, o):
    for L in FAM[f](o):
        assert [L.moment(j) for j in range(o + 1)] == [pairs.gauss_moment(j) for j in range(o + 1)]
        assert all(w > 0 for _, w in L.atoms) and all(abs(x) - L.width >= pairs.DELTA for x, _ in L.atoms)


@pytest.mark.parametrize("o", ORD)
def test_K_densidad_no_negativa_y_continua(o):
    A, _ = FAM["K"](o)
    t = np.linspace(0, float(pairs.DELTA), 2001)
    for side in (1, -1):
        d = sum(float(m * a / dl**a) * t ** float(a - 1) for s, m, a, dl in A.pieces if s == side)
        assert d.min() > -1e-12 and abs(d[0]) < 1e-12 and abs(d[-1]) < 1e-12 and d.max() > 0.05


def _risk_num(L, n, tau):
    R = np.sqrt(n); r = 0.0
    for sd, m, a, d in L.pieces:
        a, d = float(a), float(d)
        r += float(m) * quad(lambda u: 2 * a * d * u ** (2 * a + 1) * norm.cdf(sd * tau - R * d * u * u), 0, 1, epsabs=1e-14, limit=200)[0]
    h = float(L.width)
    for x, w in L.atoms:
        x, w = float(x), float(w)
        g = lambda y: abs(y) * norm.cdf(np.sign(x) * tau - R * abs(y))
        r += w * (g(x) if h == 0 else sum(quad(lambda u: (1 - u) * g(x + s * h * u), 0, 1, epsabs=1e-14)[0] for s in (1, -1)))
    return r


@pytest.mark.parametrize("f", ("P", "S", "K"))
def test_riesgo_arb_contra_scipy(f):
    ctx.prec = 80
    for L in FAM[f](2):
        for tau in (-1.0, 0.0, 0.7):
            assert float(margin.risk(L, 300, tau).mid()) == pytest.approx(_risk_num(L, 300, tau), rel=1e-7)


def test_precio_no_depende_del_orden():
    """El precio de la pareja S con 2, 4 y 6 momentos coincide en 5 cifras: igualar más no ayuda."""
    ctx.prec = 80
    v = [float(margin.price(*pairs.pair_S(o), 1000)[0].mid()) for o in ORD]
    assert max(v) - min(v) < 1e-5 and v[0] == pytest.approx(1.31771, abs=2e-5)


def test_christoffel_y_cms():
    for m in (1, 2, 3, 6):
        for z in (-3.1, -1.6, 0.3, 1.0):
            x, w = hermite.canonical(m, z)
            degenerado = len(x) == m          # h_m(z)=0: el supremo no se alcanza, un nodo va a infinito
            assert degenerado == (abs(hermite.h_all(m, z)[m, 0]) < 1e-12)
            for j in range(2 * m + 1 - degenerado):
                assert (w * x**j).sum() == pytest.approx(float(pairs.gauss_moment(j)), abs=1e-7 * (1 + float(pairs.gauss_moment(j + j % 2))))
            if not degenerado:
                assert w[np.abs(x - z).argmin()] == pytest.approx(hermite.lam(m, z)[0], rel=1e-9)
    assert hermite.cms(1, -2.0) == pytest.approx(1 / 5)          # Cantelli


def test_caso_degenerado_se_aproxima():
    """En z=1, m=2 no hay ley que alcance lam=1/2, pero en z=1+e sí hay una con masa lam(1+e) -> 1/2."""
    x, w = hermite.canonical(2, 1.0)
    assert len(x) == 2 and (w * x**4).sum() == pytest.approx(1.0)      # el momento 4 no es 3
    x, w = hermite.canonical(2, 1.0 + 1e-4)
    assert (w * x**4).sum() == pytest.approx(3.0, abs=1e-6) and w[np.abs(x - 1).argmin()] == pytest.approx(0.5, abs=1e-3)


@pytest.mark.parametrize("m", (1, 2, 3))
def test_fallo_oculto_tres_metodos(m):
    c = safety.hidden_failure(m, 0.01)
    z = norm.ppf(0.01)
    assert safety.hidden_failure_sdp(m, z) == pytest.approx(c, rel=1e-5)
    assert c * (1 - 5e-3) < safety.hidden_failure_lp(m, z, step=0.004) <= c * (1 + 1e-9)


@pytest.mark.parametrize("w", (None, lambda x: x**0.35))
def test_fibras_conservan_momentos_conjuntos(w):
    """Momentos conjuntos de orden <=2m por enumeración exacta en Z y fórmula de Isserlis en w."""
    X = np.linspace(0.02, 1, 5); K = bo.matern52(X, 0.25, w); Fb = bo.Fibre(K, 1, 3)
    assert np.allclose(Fb.Kw + Fb.s**2 * np.outer(Fb.h, Fb.h), K)
    for m in (1, 2, 3):
        z, p = hermite.canonical(m, 0.4)
        ez = [(p * z**j).sum() for j in range(2 * m + 1)]
        assert np.allclose(ez, [float(pairs.gauss_moment(j)) for j in range(2 * m + 1)], atol=1e-8)
    z0 = Fb.tie(Fb.sample_w(50, np.random.default_rng(0)))
    assert np.all(np.isfinite(z0))


def test_warping_invariancia():
    """K_phi evaluado en X es K_0 evaluado en phi(X): mismas matrices, mismo juego."""
    X = np.linspace(0.02, 1, 7); g = lambda x: x**0.35
    assert np.array_equal(bo.matern52(X, 0.25, g), bo.matern52(g(X), 0.25))


def test_fases():
    L = 1000 * np.log(10)
    A, B = phase.Local(.5, 1.5), phase.Local(1.5, .5)
    assert phase.log_price(A, B, L)[0] / L == pytest.approx(0.5, abs=0.01)
    assert phase.log_price(phase.Local(.3, .3), phase.Local(1, 1), L)[0] == pytest.approx(0, abs=1e-6)


def test_chi2_baja_senal():
    A, B = pairs.pair_O(4); P, Q = history.nodes(A), history.nodes(B)
    D = float(A.moment(5) - B.moment(5))
    assert history.info(P, Q, 1e-3)[0] / history.leading_chi2(D, 5, 1e-3) == pytest.approx(1, abs=0.01)

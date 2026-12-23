"""Fase 4: piezas nuevas (políticas, margen aprendido, leyes locales) y coherencia de los resultados guardados."""
import json, hashlib
from math import comb
from pathlib import Path
import numpy as np
import pytest
from scipy.stats import binom, norm
from antipinsker.bo import matern52, run_post, tp_ei, ubo_ei, ut_matrix
from antipinsker.eb import draw_local, local_law, safe_margin

ROOT = Path(__file__).resolve().parents[1]
J = lambda n: json.loads((ROOT / f"results/{n}.json").read_text())
rng = np.random.default_rng(5)


def ei(m, s, b):
    u = (m - b) / s; return s * (u * norm.cdf(u) + norm.pdf(u))


def test_ubo_usa_el_incumbente_ordinario():
    """Ec. 6 de Nogueira et al.: media del EI ordinario en los puntos sigma, calculada aquí punto a punto."""
    for _ in range(50):
        M = rng.normal(size=(1, 8)); B = rng.normal(size=(8, 8)); C = (B @ B.T / 8 + 0.1 * np.eye(8))[None]
        e = ei(M[0], np.sqrt(np.diag(C[0])), M.max())
        v = [2 / 3 * e[i] + (e[max(i - 1, 0)] + e[min(i + 1, 7)]) / 6 for i in range(8)]
        assert ubo_ei(M, C)[0] == int(np.argmax(v))


def test_matriz_unscented():
    A = ut_matrix(8); assert np.allclose(A.sum(1), 1) and np.allclose(A[3, 2:5], [1 / 6, 2 / 3, 1 / 6])


def test_student_t_tiende_al_gp():
    M = rng.normal(size=(30, 6)); C = np.repeat(np.diag(rng.uniform(0.1, 1, 6))[None], 30, 0)
    e = ei(M, np.sqrt(np.einsum("nii->ni", C)), M.max(1)[:, None])
    assert (tp_ei(M, C, M.max(1), 1e7, 0, np.zeros(30)) == e.argmax(1)).all()


def test_posterior_secuencial_coincide_con_la_formula_cerrada():
    K = matern52(np.linspace(0, 1, 5), 0.3); f = np.linalg.cholesky(K) @ rng.normal(size=5)
    _, C = run_post(f[None], K, 0.3, 40, "UCB", np.random.default_rng(1))
    lam = np.linalg.inv(C[0]) - np.linalg.inv(K)                            # precision aportada = diag(lecturas)/sigma^2
    cnt = np.diag(lam) * 0.09
    assert np.allclose(lam, np.diag(np.diag(lam)), atol=1e-6) and np.allclose(cnt, np.round(cnt), atol=1e-6) and round(cnt.sum()) == 40


def test_margen_aprendido_cumple_su_nivel():
    """Clopper-Pearson: el margen supera delta en como mucho el 5 % de los archivos, y se abstiene si T es pequeño."""
    assert np.isinf(safe_margin(np.abs(rng.normal(size=100)), 0.01))
    bad = np.mean([2 * norm.sf(safe_margin(np.abs(rng.normal(size=1000)), 0.05)) > 0.05 for _ in range(1000)])
    assert bad <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 1000)
    assert binom.pmf(0, 298, 0.01) > 0.05 > binom.pmf(0, 299, 0.01)


@pytest.mark.parametrize("kind", ["SA", "SB", "PA", "PB"])
@pytest.mark.parametrize("m", [1, 2, 3])
def test_leyes_locales_tienen_los_momentos(kind, m):
    """Momentos exactos: una pieza (signo, masa q, exponente a) es z0 + sg*V^(1/a)/2 con V uniforme, y E V^(i/a) = a/(a+i)."""
    G = [1, 0, 1, 0, 3, 0, 15]
    for z0 in (-1.7, -0.4, 0.0, 0.3, 1.1, 2.2):
        P, x, w = local_law(z0, kind, m)
        assert (w >= -1e-12).all() and (np.abs(x - z0) >= 0.75 - 1e-12).all()
        for j in range(2 * m + 1):
            v = sum(q * comb(j, i) * z0 ** (j - i) * (sg / 2) ** i * a / (a + i) for sg, q, a in P for i in range(j + 1)) + (w * x**j).sum()
            assert abs(v - G[j]) < 1e-7, (kind, m, z0, j, v)


def test_muestreo_local():
    """La muestra respeta la masa a cada lado del empate y no deja nada entre 1/2 y 3/4."""
    z0 = np.full(4000, 0.3); z, _ = draw_local(z0, "PA", 2, np.random.default_rng(3)); d = z - z0
    P, _, _ = local_law(0.3, "PA", 2)
    for sg, q, _ in P:
        assert abs(((sg * d > 0) & (sg * d <= 0.5)).mean() - q) < 5 * np.sqrt(q / 4000)
    assert not ((np.abs(d) > 0.5 + 1e-9) & (np.abs(d) < 0.75 - 1e-9)).any()


def test_hashes_del_protocolo():
    for l in (ROOT / "docs/PROTOCOL_EXPERIMENTS.sha256").read_text().splitlines():
        h, f = l.split(); assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == h, f


def test_desviaciones_solo_afectan_a_unscented():
    v1 = J("e4a_v1_ubo")["filas"]; assert len(v1) == 32
    for k, r in v1.items():
        n = J(k)["politicas"]
        assert all(n[a]["GP"] == r[a] for a in ("EI", "EI-MC", "EI-MC/robusto")) and n["UBO/robusto"]["GP"] != r["UBO/robusto"], k

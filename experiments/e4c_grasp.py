"""Fase 4, exp. 2: agarre planar con error de ejecución y fallo asimétrico (ver PROTOCOL_EXPERIMENTS.md).

Objeto: elipse de semiejes a, b con un borde recto en x=c.  La pinza cierra en dirección y con desplazamiento
lateral x.  Hay deslizamiento si el ángulo de contacto supera el cono de fricción, |tan th(x)| > mu, y pérdida de
contacto si x >= c.  La utilidad de un agarre con éxito crece hacia el borde: r(x) = (x + a) / (2a).
La ejecución ocurre en x + s*xi.  Uso: e4c_grasp.py [piloto]
"""
import sys
from common import save
import numpy as np
from scipy.stats import norm
from antipinsker.eb import safe_margin
from antipinsker.hermite import canonical
from antipinsker.safety import safe_quantile

pilot = len(sys.argv) > 1
rng = np.random.default_rng([1 if pilot else 31415926])
NOBJ, NX = 200, 4001


def objects(N):
    a, b = rng.uniform(3, 6, N), rng.uniform(1.5, 3, N)                  # cm
    mu, c = rng.uniform(0.4, 0.9, N), rng.uniform(0.3, 0.8, N) * a
    # tan th = (b/a) (x/a) / sqrt(1-(x/a)^2) = mu  =>  x_mu = a t / sqrt(1+t^2), t = mu a / b
    t = mu * a / b; xm = a * t / np.sqrt(1 + t * t)
    return a, -xm, np.minimum(xm, c)                                     # intervalo de agarre estable (lo, hi)


def gauss(npt=10001):
    return norm.ppf((np.arange(npt) + 0.5) / npt), np.full(npt, 1 / npt)     # cuantiles: error de masa < 1/npt


def stickslip(p=0.03, r=0.35, npt=4001):
    """Avance con adherencia: con prob. p salto unilateral +J, si no, jitter gaussiano; media 0 y varianza 1."""
    J = np.sqrt((1 - r * r) / (p * (1 - p)))
    x, w = gauss(npt)
    return np.r_[-p * J + r * x, (1 - p) * J + r * x], np.r_[(1 - p) * w, p * w]


def worst(m, z):
    """Ley de M_2m con fallo máximo si el margen es z: representación canónica reflejada."""
    x, w = canonical(m, -z); return -x, w


def spread(m, npt=400):
    """Miembro genérico de M_2m: mezcla de representaciones canónicas con el nodo libre ~ N(0,1)."""
    g = norm.ppf((np.arange(npt) + 0.5) / npt); X, W = [], []
    for z in g:
        x, w = canonical(m, z); X.append(x); W.append(w / npt)
    return np.concatenate(X), np.concatenate(W)


a, lo, hi = objects(NOBJ); s = 0.25                                       # cm, desviación de la ejecución
G = np.linspace(0, 1, NX)[None] * (hi - lo)[:, None] + lo[:, None]        # agarres candidatos por objeto
r = lambda x: (x + a[:, None]) / (2 * a[:, None])


def outcome(x, law):
    """(fallo, utilidad) exactos del agarre nominal x (uno por objeto) bajo la ley del error."""
    xi, w = law
    y = x[:, None] + s * xi[None]
    ok = (y > lo[:, None]) & (y < hi[:, None] - 1e-9)
    return (w * ~ok).sum(1), (w * np.where(ok, r(y), 0.0)).sum(1)


def choose(z):
    """Agarre más cercano al borde con margen z a ambos lados; nan si no cabe (se abstiene)."""
    x = hi - z * s
    return np.where(x - lo >= z * s, x, np.nan)


def ubo():
    """Unscented: maximiza la media de la utilidad en los puntos sigma 0, +-sqrt(3)."""
    v = 0
    for u, p in ((0.0, 2 / 3), (np.sqrt(3), 1 / 6), (-np.sqrt(3), 1 / 6)):
        y = G + s * u; v = v + p * np.where((y > lo[:, None]) & (y < hi[:, None] - 1e-9), r(y), 0.0)
    return G[np.arange(NOBJ), v.argmax(1)]


def report(x, law):
    k = ~np.isnan(x); f, u = outcome(np.where(k, x, 0.0), law)
    u = np.where(k, u, 0.0)
    return dict(fallo=float(f[k].mean()) if k.any() else 0.0, peor_objeto=float(f[k].max()) if k.any() else 0.0,
                utilidad=float(u.mean()), abstencion=float(1 - k.mean()))


out = []
for delta in (0.05, 0.01):
    zg = norm.ppf(1 - delta)
    laws = {"gaussiana": gauss(), "adherencia (2 momentos)": stickslip()}
    laws |= {f"genérica 2m={2*m}": spread(m) for m in (1, 2, 3)}
    laws |= {f"peor para SafeOpt 2m={2*m}": worst(m, zg) for m in (1, 2, 3)}
    x_ubo = ubo()
    laws |= {f"peor para Unscented 2m={2*m}": worst(m, float(np.max((hi - x_ubo) / s)) + 1e-6) for m in (1, 2, 3)}
    zu = (hi - x_ubo) / s                                                 # margen que deja UBO
    for name, law in laws.items():
        rows = {"SafeOpt-GP": report(choose(zg), law), "Unscented BO": report(x_ubo, law)}
        rows["Unscented BO"]["declarado_gauss"] = float((norm.cdf(-zu) + norm.cdf(-(x_ubo - lo) / s)).mean())
        for m in (1, 2, 3):
            rows[f"certificada 2m={2*m}"] = report(choose(safe_quantile(m, delta)), law)
        for T in (100, 1000):                                            # SING-EB: archivo de T errores pasados
            R = []
            for _ in range(100):
                xi = rng.choice(law[0], size=T, p=np.maximum(law[1], 0) / np.maximum(law[1], 0).sum())
                R.append(report(choose(safe_margin(np.abs(xi), delta)), law))
            rows[f"SING-EB T={T}"] = {k: float(np.mean([q[k] for q in R])) for k in R[0]} | dict(
                viola=float(np.mean([q["fallo"] > delta + 1e-12 for q in R])))
        out.append(dict(delta=delta, ley=name, politicas=rows))
        print(delta, name, {k: (round(v["fallo"], 4), round(v["utilidad"], 3), round(v["abstencion"], 2)) for k, v in rows.items()}, flush=True)
if not pilot:
    save("e4c_grasp", dict(s=s, NOBJ=NOBJ, filas=out))

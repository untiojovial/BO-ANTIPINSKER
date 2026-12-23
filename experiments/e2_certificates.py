"""Fase 2/3: constantes de la teoría encerradas con Arb y resumen de todos los certificados.

Escribe results/arb_certificates.json.  Cada intervalo es [centro +/- radio] y contiene el valor exacto.
"""
import json
from math import factorial
from common import ROOT, save
from flint import acb, acb_poly, arb, arb_poly, ctx

ctx.prec = 160
Phi = lambda z: ((-z / arb(2).sqrt()).erfc() / 2)
phi = lambda z: (-z * z / 2).exp() / (2 * arb.pi()).sqrt()
show = lambda x: x.str(15, radius=True)


def root(f, a, b, it=150):
    """Encierro de la raíz única de f creciente en [a,b]; el signo en los extremos queda certificado."""
    a, b = arb(a), arb(b)
    assert f(a) < 0 and f(b) > 0
    for _ in range(it):
        m = arb(((a + b) / 2).mid())
        v = f(m)
        if v < 0: a = m
        elif v > 0: b = m
        else: break
    return a.union(b)


def h_poly(m):
    """Coeficientes (arb) de h_0..h_m ortonormales."""
    H = [arb_poly([1]), arb_poly([0, 1])]
    x = arb_poly([0, 1])
    for j in range(1, m):
        H.append((x * H[j] - arb(j).sqrt() * H[j - 1]) * (1 / arb(j + 1).sqrt()))
    return H[: m + 1]


def cms(m, z):
    """Lambda_m(z): masa hasta z de la ley canónica.  Los otros nodos son las raíces de sum h_j(z)h_j(x)."""
    H = h_poly(m)
    lam = lambda x: 1 / sum((p(x) ** 2 for p in H), arb(0))
    K = sum((p * p(z) for p in H), arb_poly([0]))
    s = lam(z)
    for r in acb_poly([acb(c) for c in K.coeffs()]).roots():
        r = r.real            # raíces reales simples (polinomio cuasi-ortogonal)
        assert (r < z) or (r > z)
        if r < z: s += lam(r)
    return s, lam(z)


out = {}
t = root(lambda t: t * phi(t) - Phi(-t), "0.1", 3)      # derivada de -t Phi(-t)
out["c_estrella"] = dict(def_="max_t t*Phi(-t)", t=show(t), valor=show(t * Phi(-t)), dos_candidatos=show(2 * t * Phi(-t)))
q = acb.integral(lambda v, _: v * (v / acb(2).sqrt()).erfc() / 2, 0, 20).real
out["riesgo_gaussiano"] = dict(def_="int_0^20 v*Phi(-v) dv (=1/4 menos una cola < 1e-80)", valor=show(q), ok=bool(abs(q - arb("0.25")) < arb("1e-30")))
fr = []
for m in (1, 2, 3):
    for d in ("0.05", "0.01", "0.001"):
        z = root(lambda x: Phi(x) - arb(d), -6, 0)
        c, l = cms(m, z)
        fr.append(dict(momentos=2 * m, delta=d, z=show(z), fallo_maximo=show(c), lambda_m=show(l), veces=show(c / arb(d)), cms_ok=bool(c - arb(d) <= l) and bool(c >= arb(d))))
out["fallo_oculto"] = fr
out["lambda_en_0"] = [dict(momentos=2 * m, valor=show(1 / sum((p(arb(0)) ** 2 for p in h_poly(m)), arb(0)))) for m in (1, 2, 3, 5, 10, 20)]
# razón Teorema 1.5(c): 2 c* lambda_m(0)/phi(0)
out["pendiente_razon"] = [dict(momentos=r["momentos"], valor=show(2 * t * Phi(-t) * arb(r["valor"]) / phi(arb(0)))) for r in out["lambda_en_0"]]
fl = []
for w in "OPSK":
    for o in (2, 4, 6):
        d = json.loads((ROOT / f"results/e1a_{w}{o}.json").read_text())
        fl += [dict(pareja=w, momentos=o, n=r["n"], suelo=r["suelo_certificado"], celdas=r["celdas"], ok=r["certificado"] and d["A"]["momentos_ok"] and d["B"]["momentos_ok"]) for r in d["filas"]]
out["suelos_precio"] = fl
out["resumen"] = dict(suelos=len(fl), suelos_validos=sum(r["ok"] for r in fl), fallos_cms=sum(not r["cms_ok"] for r in fr))
print(json.dumps({k: v for k, v in out.items() if k != "suelos_precio"}, indent=1, ensure_ascii=False))
save("arb_certificates", out)

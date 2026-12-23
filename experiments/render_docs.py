"""Rellena las tablas de docs/*.md entre <!-- tabla:X --> y <!-- /tabla --> a partir de results/*.json."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
J = lambda n: json.loads((R / "results" / f"{n}.json").read_text())
f3 = lambda x: f"{x:.3g}".replace(".", ",") if abs(x) < 1000 else f"{x:.0f}"
fx = lambda x, d: f"{x:.{d}f}".replace(".", ",")


def md(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def ball(s, l10):
    return fx(10**l10, 3) if l10 < 4 else "$10^{%s}$" % fx(l10, 1)


def pairs():
    rows = []
    for w, t in (("O", "O, signos opuestos puros"), ("P", "P, exponentes (½, 3/2) y su espejo"), ("K", "K, densidad continua (Hip. 7.1 de Kato)"), ("S", "S, equilibrada y sesgada")):
        for o in (2, 4, 6):
            d = J(f"e1a_{w}{o}")
            assert all(r["certificado"] for r in d["filas"]) and d["A"]["momentos_ok"] and d["B"]["momentos_ok"]
            rows.append([t if o == 2 else "", o] + [ball("", r["log10_suelo"]) for r in d["filas"]] + [ball("", d["filas"][-1]["log10_GP"])])
    return md(["Pareja", "$2m$", "$n=100$", "300", "1 000", "3 000", "10 000", "Regla GP, $n=10^4$"], rows)


def bo():
    rows = []
    for k, t in (("est", "Matérn-5/2"), ("warp", "Matérn-5/2 *warped*")):
        for n in (25, 100, 400, 1600):
            g = J(f"e1b_{k}_n{n}_o0")
            pol = [p for p in ("UCB", "KG", "EI-MC") if p in g]
            G = min(g[p][0] for p in pol)
            row = [t if n == 25 else "", n, f3(1000 * G)]
            for o in (2, 4, 6):
                r = J(f"e1b_{k}_n{n}_o{o}")
                row += [f3(1000 * r["suelo"][0]), f3(1000 * min(r[p][0] for p in pol))]
            rows.append(row)
    return md(["Kernel", "$n$", "Prior GP", "$2m=2$: suelo", "mejor BO", "4: suelo", "mejor BO", "6: suelo", "mejor BO"], rows)


def worst():
    d = J("e1f_worst"); rows = []
    for m in (1, 2, 3, 5, 10, 20):
        r = {(x["z0"], x["n"]): x for x in d["tabla"] if x["orden"] == 2 * m}
        rows.append([2 * m, fx(r[0.0, 100]["lam"], 4)] + [fx(r[0.0, n]["normalizado"], 4) for n in (100, 1000, 10000)] + [fx(r[0.0, n]["cociente"], 1) for n in (100, 1000, 10000)])
    return md(["$2m$", r"$\lambda_m(0)$", "normalizado, $n=100$", "1 000", "10 000", "cociente con el GP, $n=100$", "1 000", "10 000"], rows)


def phase():
    d = J("e1c_phase"); rows = []
    for c in d["casos"]:
        r = {x["log10_n"]: x for x in c["filas"]}
        v = lambda l: fx(r[l]["precio"], 3) if r[l]["precio"] and r[l]["precio"] < 1e4 else "$10^{%s}$" % fx(r[l]["log10_precio"], 1)
        rows.append([c["caso"].replace("|", " / "), fx(c["exponente_teorico"], 2), fx(r[1000]["exponente"], 4), v(4), v(30), v(1000)])
    return md(["Exponentes $(\\alpha_+,\\alpha_-)$ de A / B", "Exponente teórico", "Medido, $n=10^{1000}$", "Precio, $n=10^4$", "$10^{30}$", "$10^{1000}$"], rows)


def safety():
    d = J("e1d_safety")
    return md(["$\\delta$ nominal", "$2m$", "$c^*(2m,\\delta)$", "Veces $\\delta$", "$z$ gaussiano", "$z$ que sí certifica"],
              [[fx(r["delta"], 3), r["orden"], fx(r["cms"], 4), fx(r["factor"], 1), fx(r["z_gauss"], 2), fx(r["z_seguro"], 2)] for r in d["tabla"]])


def hist():
    return md(["Pareja", "$2m$", "$k^*/\\sigma^2$", "Ventaja de $k^*$ sobre $k=1$: $\\sigma=1$", "$\\sigma=2$", "$\\sigma=4$", "$\\sigma=8$", "Pendiente en $\\sigma$ (teoría $4m$)"],
              [[r["pareja"], r["orden"], fx(r["s_opt"], 1)] + [f"{r['ganancia'][s]:.2g}" for s in ("1", "2", "4", "8")] + [f"{fx(r['pendiente'], 1)} ({2 * r['orden']})"] for r in J("e1e_history")])


def kink():
    return md(["Familia", "$2m$", "$n=100$", "$10^3$", "$10^4$", "$10^5$", "Pendiente"], [[r["familia"], r["orden"]] + [f"{v:.3g}".replace(".", ",") for v in r["peor"]] + [fx(r["pendientes"][-1], 3)] for r in J("e1g_kink")])


if __name__ == "__main__":
    T = dict(pairs=pairs, bo=bo, worst=worst, phase=phase, safety=safety, hist=hist, kink=kink)
    for p in (R / "docs").glob("*.md"):
        s = p.read_text()
        t = re.sub(r"(<!-- tabla:(\w+) -->).*?(<!-- /tabla -->)", lambda m: f"{m[1]}\n{T[m[2]]()}\n{m[3]}", s, flags=re.S)
        if t != s:
            p.write_text(t); print("actualizado", p.name)

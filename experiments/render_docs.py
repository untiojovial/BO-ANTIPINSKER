"""Rellena las tablas de docs/*.md entre <!-- tabla:X --> y <!-- /tabla --> a partir de results/*.json. Con --check solo compara."""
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


def si(b):
    return "sí" if b else "**no**"


ic = lambda x, e=1, d=2: f"[{fx(e * x['ic'][0], d)}; {fx(e * x['ic'][1], d)}]"


def hipotesis():
    q = J("e4_summary"); g = q["H6"]["global_"]; a = q["H7"]["global_"][0]; b = q["H3"]["EI-MC"]["6400"]
    B = [r for r in q["H2"]["filas"] if r["n"] == 10000 and r["GP"] > 1.01]
    ss = q["H5"]["0.01"]["SafeOpt-GP"][0]
    return md(["#", "¿Se cumple?", "Medido"], [
        ["H1", si(q["H1"]["ok"]), f"El menor cociente entre arrepentimiento y suelo es {fx(q['H1']['razon_min'], 2)} en {q['H1']['casos']} casos"],
        ["H2", si(q["H2"]["ok"]), f"Con $n=10^4$: de {fx(min(r['EB10000'] for r in B), 2)} a {fx(max(r['EB10000'] for r in B), 2)} veces el oráculo, frente a {fx(B[0]['GP'], 2)} de la regla GP"],
        ["H3a", si(q["H3"]["ok_ganancia"]), f"{fx(100 * b['sesgadas']['rel'], 1)} % de arrepentimiento, IC {ic(b['sesgadas'], 100, 1)}"],
        ["H3b", si(q["H3"]["ok_no_inferior"]), f"IC {ic(b['equilibradas'], 100, 1)} %"],
        ["H4", si(q["H4"]["ok_certificado"] and q["H4"]["ok_gp"]), f"{q['H4']['casos']} combinaciones, ninguna por encima de $\\delta$; el fallo del GP coincide con $c^*$"],
        ["H5", si(q["H5"]["ok"]), f"{fx(100 * ss, 1)} % de fallo con un 1 % declarado"],
        ["H6", si(q["H6"]["ok"]), f"Diferencia ${fx(1e3 * g['media'], 2)}\\cdot10^{{-3}}$, IC {ic(g, 1e3)}"],
        ["H7", si(q["H7"]["ok"]), f"{a['mas']} positivos y {a['menos']} negativos; IC de $\\log(N_+/N_-)$ {ic(a)}"],
        ["H8", si(q["H8"]["ok"]), f"El coste en $s^*$ es como mucho {fx(max(r['coste_en_teoria'] / r['coste_min'] for r in q['H8']['sintetico']), 2)} veces el mejor de la rejilla"]])


def margen():
    n_ = {"PA": "P, sesgada", "PB": "P, espejo", "SA": "S, equilibrada", "SB": "S, sesgada"}
    return md(["Ley", "$n$", "Regla GP", "$T=10^2$", "$10^3$", "$10^4$", "$10^5$"], [[n_[w + r["ley"]], n, fx(r["GP"], 2)] + [fx(r["EB"][str(t)]["media"][0], 2) for t in (100, 1000, 10000, 100000)]
              for w in "PS" for n in (1000, 10000) for r in J(f"e4b_{w}_n{n}")["filas"]])


def suite():
    q = J("e4_summary")["H3"]; n_ = {"EI": "GP-EI", "TP-EI": "Student-t EI", "KG": "GP-KG", "EI-MC": "GP-MCMC", "UCB": "GP-UCB"}
    return md(["Política base", "$T$", "Leyes sesgadas", "IC 95 %", "Equilibradas y GP", "IC 95 %"], [[n_[a] if t == "400" else "", t] + [c for k in ("sesgadas", "equilibradas") for c in (fx(100 * q[a][t][k]["rel"], 1), ic(q[a][t][k], 100, 1))]
              for a in n_ for t in ("400", "1600", "6400")])


def politicas():
    q = J("e4_summary")["H3"]["ranking"]; c = ("EI", "TP-EI", "KG", "EI-MC", "UCB", "EI-MC/robusto", "UBO/robusto")
    return md(["Población", "GP-EI", "Student-t EI", "GP-KG", "GP-MCMC", "GP-UCB", "GP-MCMC, robusto", "Unscented BO, robusto"], [[l] + [fx(1e4 * q[l][k], 1) for k in c] for l in q])


def agarre():
    c = ("SafeOpt-GP", "Unscented BO", "certificada 2m=2", "certificada 2m=4", "certificada 2m=6", "SING-EB T=100", "SING-EB T=1000")
    G = [g for g in J("e4c_grasp")["filas"] if g["delta"] == 0.01]
    return md(["Ley del error", "Cuantil gaussiano", "Unscented BO", "Certificado $2m=2$", "4", "6", "Archivo $T=100$", "1000"], [[g["ley"]] + [fx(100 * g["politicas"][k]["fallo"], 1) for k in c] for g in G]
              + [["*utilidad, error gaussiano*"] + [fx(G[0]["politicas"][k]["utilidad"], 2) for k in c], ["*abstención, error gaussiano*"] + [fx(G[0]["politicas"][k]["abstencion"], 2) for k in c]])


def hpo():
    q = J("e4_summary"); F = q["H6"]["familias"]; A = q["H7"]["familias"]
    return md(["Familia", "Regla GP", "SING-EB", "Mejor $\\tau$ a posteriori", "Diferencia", "IC 95 %", "$N_+/N_-$"], [[f, fx(1e3 * v["GP"], 1), fx(1e3 * v["EB"], 1), fx(1e3 * v["oraculo"], 1), fx(1e3 * v["dif"]["media"], 2), ic(v["dif"], 1e3), f"{A[f]['mas']}/{A[f]['menos']}"] for f, v in F.items()])


if __name__ == "__main__":
    T = dict(hipotesis=hipotesis, margen=margen, suite=suite, politicas=politicas, agarre=agarre, hpo=hpo, pairs=pairs, bo=bo, worst=worst, phase=phase, safety=safety, hist=hist, kink=kink)
    mal = False
    for p in (R / "docs").glob("*.md"):
        s = p.read_text()
        t = re.sub(r"(<!-- tabla:(\w+) -->).*?(<!-- /tabla -->)", lambda m: f"{m[1]}\n{T[m[2]]()}\n{m[3]}", s, flags=re.S)
        if t != s:
            mal = True; print("desfasado" if "--check" in sys.argv else "actualizado", p.name)
            if "--check" not in sys.argv: p.write_text(t)
    sys.exit("--check" in sys.argv and mal)

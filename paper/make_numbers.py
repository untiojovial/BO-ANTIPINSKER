"""Macros (numbers.tex) y tablas (tables/*.tex) del artículo, a partir de results/*.json.  Ninguna cifra se escribe a mano.

Uso: make_numbers.py            escribe los ficheros
     build() -> {ruta: texto}   lo usa check_numbers.py para comparar sin escribir
"""
import json, re
from fractions import Fraction
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
J = lambda n: json.loads((ROOT / f"results/{n}.json").read_text())
FAM = ("CatBoost", "ExtraTrees", "KNeighbors", "LightGBM", "LinearModel", "NeuralNetTorch", "RandomForest", "XGBoost")
W = {2: "Two", 4: "Four", 6: "Six"}
mid = lambda s: float(re.match(r"\[?([-+0-9.e]+)", s)[1])
pc = lambda x, d=1: f"{100*x:.{d}f}\\%"
sg = lambda x, d=1: f"${x:+.{d}f}$".replace("+", "+").replace("$-0.0$", "$0.0$")
g3 = lambda x: f"{x:.3g}"


def pw(l10, d=3):
    return f"{10**l10:.{d}f}" if l10 < 4 else "$10^{%.1f}$" % l10


def sci(x):
    e = int(np.floor(np.log10(x))); return f"${x/10**e:.1f}\\times10^{{{e}}}$" if e >= 3 else (f"{x:.0f}" if x >= 10 else f"{x:.1f}")


def table(spec, head, rows, cap, lab, size="\\footnotesize", pos="t", mid_=()):
    L = [f"\\begin{{table}}[{pos}]", "\\centering" + size, f"\\begin{{tabular}}{{{spec}}}", "\\toprule"] + [h + "\\\\" if not h.startswith("\\cmid") else h for h in head] + ["\\midrule"]
    for i, r in enumerate(rows):
        if i in mid_: L.append("\\midrule")
        L.append(" & ".join(map(str, r)) + "\\\\")
    return "\n".join(["% generado por make_numbers.py"] + L + ["\\bottomrule", "\\end{tabular}", f"\\caption{{{cap}}}", f"\\label{{tab:{lab}}}", "\\end{table}", ""])


def build():
    N, T = {}, {}
    # --- constantes certificadas
    A = J("arb_certificates")
    trunc = lambda x, d: f"{np.floor(x*10**d)/10**d:.{d}f}"
    N["cstar"], N["tstar"] = trunc(mid(A["c_estrella"]["valor"]), 5), trunc(mid(A["c_estrella"]["t"]), 4)
    N["nFloors"] = A["resumen"]["suelos_validos"]; assert A["resumen"]["suelos"] == A["resumen"]["suelos_validos"] and A["resumen"]["fallos_cms"] == 0
    HF = {(r["momentos"], r["delta"]): mid(r["fallo_maximo"]) for r in A["fallo_oculto"]}
    for o in W:
        N[f"hf{W[o]}One"] = pc(HF[o, "0.01"]); N[f"hf{W[o]}Five"] = pc(HF[o, "0.05"]); N[f"hf{W[o]}Tenth"] = pc(HF[o, "0.001"], 2)
    N["nLean"] = (ROOT / "results/lean_axioms.txt").read_text().count("depends on axioms: [propext, Classical.choice, Quot.sound]")
    # --- seguridad
    S = {(r["delta"], r["orden"]): r for r in J("e1d_safety")["tabla"]}
    for (d, o), r in S.items():
        if (o, str(d)) in HF: assert abs(r["cms"] - HF[o, str(d)]) < 1e-9
    rows = [[f"{d:g}" if o == 2 else "", o, f"{S[d,o]['cms']:.4f}", f"{S[d,o]['factor']:.1f}", f"{S[d,o]['z_gauss']:.2f}", f"{S[d,o]['z_seguro']:.2f}"] for d in (0.05, 0.01, 0.001) for o in (2, 4, 6)]
    T["safety"] = table("rrrrrr", ["Declared $\\delta$ & $2m$ & $c^*(2m,\\delta)$ & ratio to $\\delta$ & Gaussian margin & certifying margin $z_{2m}(\\delta)$"], rows,
                        "Largest failure probability hidden behind a declared $\\delta$, and margins in prior standard deviations.", "safety", mid_=(3, 6))
    # --- parejas
    lab = dict(O="O: one-sided, opposite", P="P: $(\\frac12,\\frac32)$ and mirror", K="K: $(2,3)$ and mirror", S="S: balanced, biased"); rows = []
    for w in "OPKS":
        for o in (2, 4, 6):
            d = J(f"e1a_{w}{o}"); assert all(r["certificado"] for r in d["filas"]) and d["A"]["momentos_ok"] and d["B"]["momentos_ok"]
            rows.append([lab[w] if o == 2 else "", o] + [pw(r["log10_suelo"]) for r in d["filas"]] + [pw(d["filas"][-1]["log10_GP"])])
            if o == 4 and w != "O": N[f"price{w}"] = f"{10**d['filas'][-1]['log10_suelo']:.2f}"; N[f"priceGP{w}"] = f"{10**d['filas'][-1]['log10_GP']:.2f}"
    ns = [r["n"] for r in J("e1a_P4")["filas"]]
    T["pairs"] = table("llrrrrrr", ["Pair, exponents $(\\alpha_+,\\alpha_-)$ & $2m$ & " + " & ".join(f"$n={n:,}$".replace(",", "\\,") for n in ns) + " & sign rule"], rows,
                       "Certified lower bounds on the price $\\Price_n(A,B)$ for every adaptive policy. Last column: price of the sign rule (the GP rule) at the largest $n$.", "pairs", "\\scriptsize\\setlength{\\tabcolsep}{3.6pt}", mid_=(3, 6, 9))
    q = lambda s: (lambda f: str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}")(Fraction(s)); rows = []
    for w in "OPKS":
        d = J(f"e1a_{w}4")
        for s in ("A", "B") if w == "S" else ("A",):
            P = "; ".join(f"$({'+' if a > 0 else '-'},{q(b)},{q(c)},{q(e)})$" for a, b, c, e in d[s]["piezas"]); X = "; ".join(f"${q(x)}$: {q(v)}" for x, v in d[s]["atomos"])
            rows.append([f"{w}, {s}", P, X])
    T["laws"] = table("l>{\\raggedright}p{0.30\\linewidth}>{\\raggedright\\arraybackslash}p{0.56\\linewidth}", ["Law & Pieces $(\\pm,q,\\alpha,b)$ & Atoms (location: mass)"], rows,
                      "Laws with the moments of $N(0,1)$ up to order four. In O, P and K, $B$ is the mirror image of $A$. In K each atom is replaced by a triangular density of half-width $1/4$ centred at it, so the law has a continuous density.", "laws", "\\scriptsize")
    # --- peor riesgo
    D = {(r["orden"], r["n"]): r for r in J("e1f_worst")["tabla"] if r["z0"] == 0}
    rows = [[o, f"{D[o,100]['lam']:.4f}"] + [f"{D[o,n]['normalizado']:.4f}" for n in (100, 1000, 10000)] + [f"{D[o,n]['cociente']:.1f}" for n in (100, 1000, 10000)] for o in (2, 4, 6, 10, 20, 40)]
    T["worst"] = table("rrrrrrrr", ["& & \\multicolumn{3}{c}{normalised worst risk, $n=$} & \\multicolumn{3}{c}{ratio to Gaussian prior, $n=$}", "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}", "$2m$ & $\\lambda_m(0)$ & $10^2$ & $10^3$ & $10^4$ & $10^2$ & $10^3$ & $10^4$"], rows,
                       "Largest Bayes risk over $\\Mtm$ at $z_0=0$, computed by linear programming, multiplied by $\\sqrt n/c_*$, and its ratio to the Bayes risk of the Gaussian prior.", "worst")
    # --- arrepentimiento simple
    pol = ("UCB", "KG", "EI-MC"); best = lambda d: min(d[p][0] for p in pol if p in d); rows, gap, near = [], [], []
    for k, t in (("est", "stationary"), ("warp", "warped")):
        for n in (25, 100, 400, 1600):
            g = best(J(f"e1b_{k}_n{n}_o0")); row = [t if n == 25 else "", n, g3(1e3 * g)]
            for o in (2, 4, 6):
                r = J(f"e1b_{k}_n{n}_o{o}"); row += [g3(1e3 * r["suelo"][0]), g3(1e3 * best(r))]
                if n == 1600: gap.append(r["suelo"][0] / g); near.append(best(r) / r["suelo"][0])
            rows.append(row)
    N["regretGapMin"], N["regretGapMax"], N["regretNear"] = f"{min(gap):.1f}", f"{max(gap):.1f}", f"{np.ceil(max(near)*10)/10:.1f}"
    T["regret"] = table("llrrrrrrr", ["& & & \\multicolumn{2}{c}{$2m=2$} & \\multicolumn{2}{c}{$2m=4$} & \\multicolumn{2}{c}{$2m=6$}", "\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}",
                        "Kernel & $n$ & GP prior & bound & best GP policy & bound & best GP policy & bound & best GP policy"], rows,
                        "Simple regret ($\\times10^{-3}$) with eight designs. ``GP prior'': best of UCB, KG and GP-MCMC when the prior is the GP. ``Bound'': lower bound for every adaptive policy under the matched-moment law.", "regret", mid_=(4,))
    # --- historial
    H = {(x["pareja"], x["orden"]): x for x in J("e1e_history")}
    N["sOfour"], N["sSfour"] = f"{H['O',4]['s_opt']:.1f}", f"{H['S',4]['s_opt']:.1f}"
    rows = [[w if o == 2 else "", o, f"{H[w,o]['s_opt']:.1f}"] + [sci(H[w, o]["ganancia"][str(s)]) for s in (1, 2, 4, 8)] + [f"{H[w,o]['pendiente']:.1f}", 2 * o] for w in "OS" for o in (2, 4, 6)]
    T["history"] = table("lrrrrrrrr", ["& & & \\multicolumn{4}{c}{budget at $k=1$ over budget at $k^*$, $\\sigma=$} & \\multicolumn{2}{c}{growth in $\\sigma$}", "\\cmidrule(lr){4-7}\\cmidrule(lr){8-9}", "Pair & $2m$ & $s^*=k^*/\\sigma^2$ & 1 & 2 & 4 & 8 & slope & $4m$"], rows,
                         "Optimal repetitions per past task and cost of reading each task once. The slope is measured between the two largest $\\sigma$. For S with $2m=2$ the limit is not yet reached, since its third moments differ by little and the fourth dominates.", "history", mid_=(3,))
    # --- Fase 4
    Q = J("e4_summary"); law = {("P", "A"): "P, biased", ("P", "B"): "P, mirror", ("S", "A"): "S, balanced", ("S", "B"): "S, biased"}; rows = []
    for w in "PS":
        for n in (1000, 10000):
            for r in J(f"e4b_{w}_n{n}")["filas"]:
                rows.append([law[w, r["ley"]], f"$10^{int(np.log10(n))}$", f"{r['GP']:.2f}"] + [f"{r['EB'][str(t)]['media'][0]:.2f} ({r['EB'][str(t)]['ee'][0]:.2f})" for t in (100, 1000, 10000, 100000)])
    T["margin"] = table("llrrrrr", ["Law & $n$ & sign rule & \\multicolumn{4}{c}{\\sing\\ with $T$ past tasks (s.e.)}", "\\cmidrule(lr){4-7}", " & & & $10^2$ & $10^3$ & $10^4$ & $10^5$"], rows,
                        "Margin game: risk divided by the risk of the policy that knows the prior.", "margin", mid_=(4,))
    P = {(r["pareja"], r["n"], r["ley"]): r for r in Q["H2"]["filas"]}
    N["mgGP"] = f"{P['P',10000,'A']['GP']:.2f}"; bi = [P[k] for k in P if P[k]["GP"] > 1.01]; ba = [P[k] for k in P if P[k]["GP"] <= 1.01]
    big = [r for r in bi if r["n"] == 10000]
    N["mgFourMin"], N["mgFourMax"] = f"{min(r['EB10000'] for r in big):.2f}", f"{max(r['EB10000'] for r in big):.2f}"; N["mgFiveMax"] = f"{max(r['EB100000'] for r in big):.2f}"
    N["mgHundMax"] = f"{max(r['EB100'] for r in ba):.2f}"
    h1 = Q["H1"]; N["hOneCases"], N["hOneMin"] = h1["casos"], f"{h1['razon_min']:.2f}"
    ci = lambda x, s=100, d=1: f"$[{s*x['ic'][0]:.{d}f},\\ {s*x['ic'][1]:.{d}f}]$"
    rows = []
    for a, t in (("EI", "GP-EI"), ("TP-EI", "Student-$t$ EI"), ("KG", "GP-KG"), ("EI-MC", "GP-MCMC"), ("UCB", "GP-UCB")):
        for i, T_ in enumerate(("400", "1600", "6400")):
            x = Q["H3"][a][T_]; rows.append([t if i == 0 else "", T_, sg(100 * x["sesgadas"]["rel"]), ci(x["sesgadas"]), sg(100 * x["equilibradas"]["rel"]), ci(x["equilibradas"])])
    T["bo"] = table("lrrrrr", ["& & \\multicolumn{2}{c}{biased laws} & \\multicolumn{2}{c}{balanced laws and GP}", "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}", "Base policy & $T$ & change & 95\\% CI & change & 95\\% CI"], rows,
                    "Eight-point BO, $n=100$, $\\sigma=0.1$: change (\\%) in simple regret when \\sing\\ is added to a base policy, pooled over two kernels and $2m=2,4,6$. Negative is better.", "bo", mid_=(3, 6, 9, 12))
    x = Q["H3"]["EI-MC"]; N["boGain"] = f"{-100*x['6400']['sesgadas']['rel']:.1f}\\%"; N["boGainCI"] = f"{-100*x['6400']['sesgadas']['ic'][1]:.1f}--{-100*x['6400']['sesgadas']['ic'][0]:.1f}\\%"
    N["boBal"] = f"{100*x['6400']['equilibradas']['ic'][1]:.1f}\\%"; N["boHarm"] = f"{100*x['400']['equilibradas']['rel']:.1f}\\%"
    N["boOracle"] = f"{-100*Q['H3']['oraculo_EI-MC']:.0f}\\%"; N["boShare"] = f"{100*Q['H3']['parte_decision_EI-MC']:.0f}\\%"
    R = Q["H3"]["ranking"]; nm = dict(GP="GP", SA="SA (balanced)", SB="SB (biased)", PA="PA (biased)", PB="PB (biased)", M="M (least favourable)"); cols = ("EI", "TP-EI", "KG", "EI-MC", "UCB", "EI-MC/robusto", "UBO/robusto")
    T["ranking"] = table("lrrrrrrr", ["& \\multicolumn{5}{c}{simple regret} & \\multicolumn{2}{c}{robust objective}", "\\cmidrule(lr){2-6}\\cmidrule(lr){7-8}", "Population & GP-EI & Student-$t$ EI & GP-KG & GP-MCMC & GP-UCB & GP-MCMC & Unscented BO"],
                         [[nm[l]] + [f"{1e4*R[l][c]:.1f}" for c in cols] for l in nm], "Mean regret ($\\times10^{-4}$) of the base policies, averaged over kernels and moment orders. The two right columns use the average payoff over the input noise and are not comparable with the others, nor strictly with each other: Unscented BO reads at perturbed positions and GP-MCMC does not.", "ranking", "\\scriptsize\\setlength{\\tabcolsep}{5pt}")
    old = J("e4a_v1_ubo")["filas"]; N["uboOld"] = f"{np.mean([r['UBO/robusto'][0] for r in old.values()]) / np.mean([J(k)['politicas']['UBO/robusto']['GP'][0] for k in old]):.0f}"
    N["ranFactor"] = f"{R['GP']['EI']/R['GP']['UCB']:.0f}"
    G = {(g["delta"], g["ley"]): g["politicas"] for g in J("e4c_grasp")["filas"]}
    pol = (("SafeOpt-GP", "Gaussian"), ("Unscented BO", "UBO"), ("certificada 2m=2", ""), ("certificada 2m=4", ""), ("certificada 2m=6", ""), ("SING-EB T=100", ""), ("SING-EB T=1000", ""))
    nl = [("gaussiana", "Gaussian"), ("adherencia (2 momentos)", "stick--slip (2 moments)")] + [(f"genérica 2m={o}", f"generic, $2m={o}$") for o in (2, 4, 6)] + [(f"peor para SafeOpt 2m={o}", f"worst for Gaussian, $2m={o}$") for o in (2, 4, 6)] + [(f"peor para Unscented 2m={o}", f"worst for UBO, $2m={o}$") for o in (2, 4, 6)]
    rows = [[b] + [f"{100*G[0.01,a][p]['fallo']:.1f}" for p, _ in pol] for a, b in nl]
    u = lambda k: [f"{G[0.01,'gaussiana'][p][k]:.2f}" for p, _ in pol]
    rows += [["\\emph{utility, Gaussian error}"] + u("utilidad"), ["\\emph{abstention, Gaussian error}"] + u("abstencion")]
    T["grasp"] = table("lrrrrrrr", ["& Gaussian & Unscented & \\multicolumn{3}{c}{certified margin, $2m=$} & \\multicolumn{2}{c}{archive, $T=$}", "\\cmidrule(lr){4-6}\\cmidrule(lr){7-8}", "True law of the execution error & quantile & BO & 2 & 4 & 6 & 100 & 1000"], rows,
                       "Planar grasp: true failure rate (\\%) when the policy targets $\\delta=1\\%$. Utility is the expected payoff of the grasp; abstention is the fraction of objects for which no grasp is accepted.", "grasp", "\\scriptsize\\setlength{\\tabcolsep}{4.5pt}", mid_=(5, 8, 11))
    st = G[0.01, "adherencia (2 momentos)"]; N["ssFail"] = pc(st["SafeOpt-GP"]["fallo"]); N["ssEB"] = pc(st["SING-EB T=1000"]["fallo"]); N["ssEBv"] = pc(st["SING-EB T=1000"]["viola"], 0)
    ga = G[0.01, "gaussiana"]; N["cerUtil"], N["gaUtil"], N["cerAbs"] = f"{ga['certificada 2m=2']['utilidad']:.2f}", f"{ga['SafeOpt-GP']['utilidad']:.2f}", pc(ga["certificada 2m=2"]["abstencion"], 0)
    N["uboWorst"] = pc(G[0.01, "peor para Unscented 2m=2"]["Unscented BO"]["fallo"]); N["uboGa"] = pc(ga["Unscented BO"]["fallo"]); N["genMax"] = pc(max(G[0.01, f"genérica 2m={o}"]["SafeOpt-GP"]["fallo"] for o in (2, 4, 6)))
    h = Q["H6"]; ms = lambda x: f"${1e3*x:.2f}$"; cm = lambda d: f"$[{1e3*d['ic'][0]:.2f},\\ {1e3*d['ic'][1]:.2f}]$"; rows = []
    a7 = {f: Q["H7"]["familias"][f] for f in FAM}
    for f in FAM:
        v = h["familias"][f]; rows.append([f, f"{1e3*v['GP']:.1f}", f"{1e3*v['EB']:.1f}", f"{1e3*v['oraculo']:.1f}", sg(1e3 * v["dif"]["media"], 2), cm(v["dif"]), f"{a7[f]['mas']}/{a7[f]['menos']}"])
    g = h["global_"]; m = lambda k: np.mean([v[k] for v in h["familias"].values()]); g7 = Q["H7"]["global_"]
    rows.append(["mean / total", f"{1e3*m('GP'):.1f}", f"{1e3*m('EB'):.1f}", f"{1e3*m('oraculo'):.1f}", sg(1e3 * g["media"], 2), cm(g), f"{g7[0]['mas']}/{g7[0]['menos']}"])
    T["hpo"] = table("lrrrrrr", ["& \\multicolumn{3}{c}{improvement over the incumbent} & \\multicolumn{2}{c}{\\sing\\ minus GP rule} & small effects", "\\cmidrule(lr){2-4}\\cmidrule(lr){5-6}", "Model family & GP rule & \\sing & best $\\tau$ & mean & 95\\% CI & $N_+/N_-$"], rows,
                     "TabRepo: relative improvement ($\\times10^{-3}$) on two unseen folds, 20 random splits. ``Best $\\tau$'' is chosen on the evaluation tasks themselves, so it is optimistic. $N_\\pm$ counts effects with $0<\\pm y\\le0.01$.", "hpo", mid_=(8,))
    N["hpoGP"], N["hpoDiff"], N["hpoCI"] = f"{1e3*h['frente_a_nunca']['media']:.1f}", ms(g["media"]), cm(g); N["hpoUp"] = f"{100*g['ic'][1]/h['frente_a_nunca']['media']:.1f}\\%"
    N["hpoOr"] = f"{100*h['oraculo']['media']/h['frente_a_nunca']['media']:.1f}\\%"; N["hpoSE"], N["hpoSECI"] = ms(h["un_ee"]["media"]), cm(h["un_ee"])
    t0 = [q["taus"]["EB"] == 0 for f in FAM for q in J(f"e4d_{f}")["repeticiones"]]; N["hpoGate"] = pc(np.mean(t0), 0)
    for r, k in zip(g7, ("A", "B", "C")):
        N["asP" + k], N["asM" + k], N["asR" + k], N["asCI" + k] = r["mas"], r["menos"], f"{r['log_razon']:.2f}", f"$[{r['ic'][0]:.2f},\\ {r['ic'][1]:.2f}]$"
    N["asZero"], N["asTot"] = Q["H7"]["ceros"], f"{Q['H7']['total']:,}".replace(",", "\\,")
    k = Q["H8"]["sintetico"]; N["kWorst"] = f"{max(r['coste_en_teoria']/r['coste_min'] for r in k):.2f}"; cen = {r["orden"]: [s for s, t in r["filas"] if t * 4000 >= 4e7] for r in k}; assert cen == {2: [], 4: [], 6: [1]}   # puntos en el tope de la simulación
    N["kOneMin"], N["kOneMax"] = f"{min(r['coste_s1']/r['coste_min'] for r in k):.1f}", f"{max(r['coste_s1']/r['coste_min'] for r in k):.0f}"
    N["kCap"] = f"{max(t for r in k for s, t in r['filas'] if s in cen[r['orden']]):,}".replace(",", "\\,")
    ok = lambda b: "supported" if b else "\\textbf{not supported}"
    rows = [["H1", "No policy falls below the bound of Theorem~\\ref{thm:anti} under M", ok(h1["ok"]), f"smallest regret/bound {N['hOneMin']} in {N['hOneCases']} cases"],
            ["H2", "Margin game: \\sing\\ with $T=10^4$ beats the GP rule on biased laws", ok(Q["H2"]["ok"]), f"ratio {N['mgFourMin']}--{N['mgFourMax']} against {N['mgGP']} at $n=10^4$"],
            ["H3a", "Eight points: gain on biased laws, GP-MCMC, $T=6400$", ok(Q["H3"]["ok_ganancia"]), f"regret lower by {N['boGain']} (95\\% CI {N['boGainCI']})"],
            ["H3b", "Eight points: no loss above 5\\% on balanced laws", ok(Q["H3"]["ok_no_inferior"]), f"upper limit of the CI {N['boBal']}"],
            ["H4", "Certified margins never exceed $\\delta$; Gaussian margin fails exactly $c^*$", ok(Q["H4"]["ok_certificado"] and Q["H4"]["ok_gp"]), f"{Q['H4']['casos']} combinations"],
            ["H5", "Stick--slip breaks a Gaussian $1\\%$ margin", ok(Q["H5"]["ok"]), f"true rate {N['ssFail']}"],
            ["H6", "Real tuning: \\sing\\ beats the GP rule", ok(h["ok"]), f"difference {N['hpoDiff']}, 95\\% CI {N['hpoCI']} ($\\times10^{{-3}}$)"],
            ["H7", "Real tuning: effects with $|y|\\le0.01$ are asymmetric", ok(Q["H7"]["ok"]), f"{N['asPA']} against {N['asMA']}; log-ratio CI {N['asCIA']}"],
            ["H8", "Budget at $s^*$ within a factor 1.5 of the best", ok(Q["H8"]["ok"]), f"worst factor {N['kWorst']}"]]
    T["hyp"] = table("l>{\\raggedright}p{0.42\\linewidth}l>{\\raggedright\\arraybackslash}p{0.30\\linewidth}", ["& Hypothesis fixed in the protocol & Outcome & Measured"], rows, "Hypotheses and outcomes of the sealed protocol.", "hyp")
    num = "% generado por make_numbers.py\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in N.items())
    return {"numbers.tex": num, **{f"tables/{k}.tex": v for k, v in T.items()}}


if __name__ == "__main__":
    P = ROOT / "paper"; (P / "tables").mkdir(exist_ok=True)
    for f, s in build().items(): (P / f).write_text(s)
    print(len(build()), "ficheros")

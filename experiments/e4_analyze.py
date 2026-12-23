"""Fase 4: contrastes fijados en PROTOCOL_EXPERIMENTS.md.  Lee results/e4*.json y escribe results/e4_summary.json."""
import json
from common import ROOT, save
import numpy as np
from scipy.stats import norm, t as tdist
from antipinsker.safety import hidden_failure

J = lambda n: json.loads((ROOT / f"results/{n}.json").read_text())
S, FAM = {}, ("CatBoost", "ExtraTrees", "KNeighbors", "LightGBM", "LinearModel", "NeuralNetTorch", "RandomForest", "XGBoost")
pops = lambda laws: [J(f"e4a_{k}_{l}_o{o}") for k in ("est", "warp") for l in laws for o in ((0,) if l == "GP" else (2, 4, 6))]

# H1: suelo universal
H = []
for d in pops(("M",)):
    for a, r in d["politicas"].items():
        if a.endswith("robusto"):
            continue
        vals = [("GP", *r["GP"])] + [(f"EB{T}", x["media"], float(np.hypot(x["ee"], r["GP"][1]))) for T, x in r["EB"].items()]
        H += [dict(kernel=d["kernel"], orden=d["orden"], politica=a, regla=n, razon=v / d["suelo"][0], z=(v - d["suelo"][0]) / e) for n, v, e in vals]
S["H1"] = dict(casos=len(H), razon_min=min(h["razon"] for h in H), z_min=min(h["z"] for h in H), violaciones=sum(h["z"] < -3 for h in H),
               mejor={f"{k}_{o}": min((h["razon"], h["politica"], h["regla"]) for h in H if h["kernel"] == k and h["orden"] == o) for k in ("est", "warp") for o in (2, 4, 6)})
S["H1"]["ok"] = S["H1"]["violaciones"] == 0

# H2: juego del margen
R = []
for w in "PS":
    for n in (1000, 10000):
        for f in J(f"e4b_{w}_n{n}")["filas"]:
            R.append(dict(pareja=w, n=n, ley=f["ley"], GP=f["GP"], **{f"EB{T}": x["media"][0] for T, x in f["EB"].items()}, **{f"ee{T}": x["ee"][0] for T, x in f["EB"].items()}))
S["H2"] = dict(filas=R, ok=all(r["EB10000"] + 2 * r["ee10000"] < r["GP"] for r in R if r["GP"] > 1.01))

# H3: BO en 8 puntos
def pool(P, a, T):
    d = np.array([[p["politicas"][a]["EB"][T]["dif"], p["politicas"][a]["EB"][T]["ee"], p["politicas"][a]["GP"][0]] for p in P])
    s, e, b = d[:, 0].sum(), np.sqrt((d[:, 1] ** 2).sum()), d[:, 2].sum()
    return dict(rel=s / b, ic=[(s - 1.96 * e) / b, (s + 1.96 * e) / b], z=s / e if e else 0.0)
bias, bal = pops(("SB", "PA", "PB")), pops(("GP", "SA", "M"))
S["H3"] = {a: {T: dict(sesgadas=pool(bias, a, T), equilibradas=pool(bal, a, T)) for T in ("400", "1600", "6400")} for a in ("EI", "UCB", "KG", "EI-MC", "TP-EI")}
S["H3"]["oraculo_EI-MC"] = float(sum(p["politicas"]["EI-MC"]["oraculo"][0] for p in bias) / sum(p["politicas"]["EI-MC"]["GP"][0] for p in bias) - 1)
S["H3"]["parte_decision_EI-MC"] = float(sum(p["politicas"]["EI-MC"]["decision"] for p in bias) / sum(p["politicas"]["EI-MC"]["GP"][0] for p in bias))
x = S["H3"]["EI-MC"]["6400"]
S["H3"]["ok_ganancia"], S["H3"]["ok_no_inferior"] = x["sesgadas"]["ic"][1] < 0, x["equilibradas"]["ic"][1] < 0.05
S["H3"]["ranking"] = {l: {a: float(np.mean([p["politicas"][a]["GP"][0] for p in pops((l,))])) for a in ("EI", "UCB", "KG", "EI-MC", "TP-EI", "UBO/robusto", "EI-MC/robusto")} for l in ("GP", "SA", "SB", "PA", "PB", "M")}

# H4, H5: agarre
G = J("e4c_grasp")["filas"]; tol = 5e-4
cert = [(g["delta"], g["ley"], m, g["politicas"][f"certificada 2m={m}"]["fallo"]) for g in G for m in (2, 4, 6)
        if m <= (6 if g["ley"] == "gaussiana" else 2 if g["ley"].startswith("adherencia") else int(g["ley"][-1]))]
S["H4"] = dict(casos=len(cert), peor_exceso=max(c[3] - c[0] for c in cert), ok_certificado=all(c[3] <= c[0] + tol for c in cert),
               gp=[dict(delta=g["delta"], momentos=int(g["ley"][-1]), fallo=g["politicas"]["SafeOpt-GP"]["fallo"], teoria=hidden_failure(int(g["ley"][-1]) // 2, g["delta"]))
                   for g in G if g["ley"].startswith("peor para SafeOpt")])
S["H4"]["ok_gp"] = all(abs(x["fallo"] - x["teoria"]) < tol for x in S["H4"]["gp"])
S["H5"] = {str(g["delta"]): {k: (v["fallo"], v["utilidad"]) for k, v in g["politicas"].items()} for g in G if g["ley"].startswith("adherencia")}
S["H5"]["ok"] = S["H5"]["0.01"]["SafeOpt-GP"][0] > 0.01

# H6: HPO, t corregida de Nadeau-Bengio
D = {f: J(f"e4d_{f}") for f in FAM}
def nb(x, ratio=0.5):                                  # ratio = n_prueba / n_archivo
    x = np.asarray(x); m, v, R_ = x.mean(), x.var(ddof=1), len(x)
    e = np.sqrt((1 / R_ + ratio) * v); q = tdist.ppf(0.975, R_ - 1)
    return dict(media=float(m), ic=[float(m - q * e), float(m + q * e)], p=float(2 * tdist.sf(abs(m) / e, R_ - 1)) if e > 0 else 1.0)
rep = lambda f, k: np.array([q[k] for q in D[f]["repeticiones"]])
dif = lambda a, b, fs=FAM: nb(np.mean([rep(f, a) - rep(f, b) for f in fs], 0))
S["H6"] = dict(global_=dif("EB", "GP"), sin_filtro=dif("EB_sin_filtro", "GP"), frente_a_nunca=dif("GP", "nunca"), un_ee=dif("un_ee", "GP"), oraculo=dif("oraculo", "GP"),
               familias={f: dict(GP=float(rep(f, "GP").mean()), EB=float(rep(f, "EB").mean()), oraculo=float(rep(f, "oraculo").mean()), dif=dif("EB", "GP", (f,)),
                                 tau=float(np.median([q["taus"]["EB"] for q in D[f]["repeticiones"]]))) for f in FAM})
S["H6"]["ok"] = S["H6"]["global_"]["ic"][0] > 0

# H7: asimetría local; remuestreo por conjunto de datos
rng = np.random.default_rng(14142135)
names = {f: json.loads((ROOT / f"results/e4d_names.json").read_text())[f] for f in FAM}
ds = np.concatenate([[names[f][i] for i in D[f]["local"]["dataset"]] for f in FAM]); y = np.concatenate([np.mean(D[f]["local"]["y"], 1) for f in FAM])
fam = np.concatenate([[f] * len(D[f]["local"]["y"]) for f in FAM]); u, inv = np.unique(ds, return_inverse=True)
def asym(t, mask):
    p, q = ((y > 0) & (y <= t) & mask).astype(float), ((y < 0) & (y >= -t) & mask).astype(float)
    P, Q = np.bincount(inv, p, len(u)), np.bincount(inv, q, len(u)); L = []
    for _ in range(4000):
        k = rng.integers(0, len(u), len(u)); L.append(np.log((P[k].sum() + 0.5) / (Q[k].sum() + 0.5)))
    return dict(t=t, mas=int(P.sum()), menos=int(Q.sum()), log_razon=float(np.log((P.sum() + 0.5) / (Q.sum() + 0.5))), ic=[float(z) for z in np.quantile(L, [0.025, 0.975])])
S["H7"] = dict(global_=[asym(t, np.ones(len(y), bool)) for t in (0.01, 0.02, 0.05)], familias={f: asym(0.01, fam == f) for f in FAM}, ceros=int((y == 0).sum()), total=len(y))
S["H7"]["ok"] = not (S["H7"]["global_"][0]["ic"][0] <= 0 <= S["H7"]["global_"][0]["ic"][1])

# H8: reparto tareas x lecturas
S["H8"] = dict(hpo=dif("EB_mitad_2pliegues", "EB_1pliegue"), sintetico=[])
for o, e in zip((2, 4, 6), (x for x in J("e1e_history") if x["pareja"] == "O")):
    F = J(f"e4b_k_o{o}")["filas"]; b = min(F, key=lambda r: r["producto"])
    S["H8"]["sintetico"].append(dict(orden=o, s_teoria=e["s_opt"], s_simulado=b["s"], coste_min=b["producto"], coste_s1=F[0]["producto"],
                                     coste_en_teoria=min(F, key=lambda r: abs(np.log(r["s"] / e["s_opt"])))["producto"], filas=[(r["s"], r["T"]) for r in F]))
S["H8"]["ok"] = all(r["coste_en_teoria"] <= 1.5 * r["coste_min"] for r in S["H8"]["sintetico"])
print(json.dumps(S, indent=1, ensure_ascii=False, default=float)[:9000])
save("e4_summary", S)

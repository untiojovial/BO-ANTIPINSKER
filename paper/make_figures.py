"""Figuras vectoriales del artículo.  Todas se calculan a partir de results/*.json o de src/antipinsker."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "paper/figures"; sys.path.insert(0, str(ROOT / "src"))
import numpy as np
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from scipy.stats import norm
from antipinsker.hermite import cms, lam
from antipinsker.history import info, nodes
from antipinsker.pairs import pair_O

J = lambda n: json.loads((ROOT / f"results/{n}.json").read_text())
BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00b894", "#6a4ce2"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "cm", "font.size": 8.5, "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.7, "axes.labelcolor": INK2,
                     "axes.titlesize": 9, "axes.titlecolor": INK, "axes.titlelocation": "left", "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "legend.fontsize": 7.5,
                     "legend.labelcolor": INK2, "lines.linewidth": 1.5, "lines.markersize": 5, "lines.markeredgecolor": "white", "lines.markeredgewidth": 0.8, "pdf.fonttype": 42,
                     "axes.titlepad": 6})
REF = dict(color=INK2, lw=1.0, ls=(0, (6, 4)))


def out(fig, name):
    fig.tight_layout(w_pad=2.2)
    fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None, "Producer": None, "Creator": None}); plt.close(fig)


def end(ax, x, y, s, dy=0, dx=5):
    ax.annotate(s, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7.5, color=INK2, va="center")


# 1. precio certificado
num = lambda r: r["log10_suelo"]
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.6))
for w, c, lab in (("P", BLUE, "P"), ("K", ORANGE, "K"), ("S", AQUA, "S")):
    for o, mk, sz in ((2, "o", 8), (4, "s", 5.5), (6, "D", 3)):
        F = J(f"e1a_{w}{o}")["filas"]; x = [r["n"] for r in F]; y = [10 ** num(r) for r in F]
        ax[0].plot(x, y, color=c, marker=mk, ms=sz, lw=1.5 if o == 2 else 0)
    end(ax[0], x[-1], y[-1], f"pair {lab}")
ax[0].set(xscale="log", yscale="log", xlabel="rounds $n$", ylabel="certified price (floor)", title="Polynomial and logarithmic price")
ax[0].set_yticks([1, 2, 4, 6]); ax[0].set_yticklabels(["1", "2", "4", "6"]); ax[0].minorticks_off(); ax[0].set_xlim(80, 25000)
for o, c, mk in ((2, BLUE, "o"), (4, ORANGE, "s"), (6, AQUA, "D")):
    F = J(f"e1a_O{o}")["filas"]
    ax[1].plot([r["n"] for r in F], [num(r) for r in F], color=c, marker=mk, label=f"$2m={o}$")
ax[1].set(xscale="log", yscale="log", xlabel="rounds $n$", ylabel="$\\log_{10}$ certified price", title="Pair O: exponential price"); ax[1].legend(loc="upper left")
out(fig, "price")

# 2. peor riesgo y ley a dos escalas
T = [r for r in J("e1f_worst")["tabla"] if r["z0"] == 0]
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.6))
for o, c in ((2, BLUE), (10, ORANGE), (40, AQUA)):
    R = sorted((r["n"], r["peor"]) for r in T if r["orden"] == o)
    ax[0].plot(*zip(*R), color=c, marker="o", label=f"worst case, $2m={o}$")
R = sorted({(r["n"], r["gauss"]) for r in T})
ax[0].plot(*zip(*R), color=INK2, marker="o", lw=1.5, label="Gaussian prior")
ax[0].set(xscale="log", yscale="log", xlabel="rounds $n$", ylabel="Bayes risk", title="Worst case over the class", ylim=(5e-7, 0.04)); ax[0].legend(loc="lower left")
m = np.arange(1, 101)
ax[1].plot(m, [lam(k, 0.0)[0] for k in m], color=BLUE, lw=1.2, label="$\\lambda_m(0)$")
ax[1].plot(m, np.pi * norm.pdf(0) / np.sqrt(m), **REF, label="$\\pi\\varphi(0)/\\sqrt{m}$")
O = sorted((r["orden"] // 2, r["normalizado"]) for r in T if r["n"] == max(q["n"] for q in T))
ax[1].plot(*zip(*O), color=ORANGE, marker="o", lw=0, label="linear program, $n=10^4$")
ax[1].set(xscale="log", yscale="log", xlabel="half order $m$", ylabel="normalised worst risk", title="What each extra moment buys"); ax[1].legend(loc="lower left")
ax[1].set_yticks([0.2, 0.5, 1]); ax[1].set_yticklabels(["0.2", "0.5", "1"]); ax[1].minorticks_off()
out(fig, "worst")

# 3. arrepentimiento simple
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
for a, k, t in zip(ax, ("est", "warp"), ("Stationary Matérn-5/2", "Warped Matérn-5/2")):
    N = (25, 100, 400, 1600); D = {(n, o): J(f"e1b_{k}_n{n}_o{o}") for n in N for o in (0, 4)}
    best = lambda d: min(v[0] for q, v in d.items() if q in ("EI", "UCB", "TS", "KG", "EI-MC", "TOP2"))
    a.plot(N, [best(D[n, 4]) for n in N], color=BLUE, marker="o", label="best GP policy, matched-moment law")
    a.plot(N, [D[n, 4]["suelo"][0] for n in N], color=ORANGE, marker="s", label="lower bound for every policy")
    a.plot(N, [best(D[n, 0]) for n in N], color=INK2, marker="D", label="best GP policy, GP prior")
    a.set(xscale="log", yscale="log", xlabel="rounds $n$", title=t); a.set_xticks(N); a.set_xticklabels(N); a.minorticks_off()
ax[0].set_ylabel("simple regret"); ax[0].set_ylim(4e-5, 0.08); ax[0].legend(loc="lower left")
out(fig, "regret")

# 4. diagrama de fases
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.7), gridspec_kw=dict(width_ratios=[1, 1.15]))
g = np.linspace(-1, 1, 401); X, Y = np.meshgrid(g, g); Z = np.where(X * Y < 0, np.minimum(abs(X), abs(Y)), 0)
from matplotlib.colors import LinearSegmentedColormap
cm = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1757ac"])
im = ax[0].contourf(X, Y, Z, levels=np.linspace(0, 1, 21), cmap=cm); im.set_edgecolor("face"); ax[0].grid(False)
ax[0].axhline(0, color=INK2, lw=0.8); ax[0].axvline(0, color=INK2, lw=0.8); ax[0].plot([-1, 1], [-1, 1], **REF)
ax[0].text(0.95, 0.3, "bounded", fontsize=7.5, ha="right"); ax[0].text(-0.6, -0.9, "price $\\to1$\non diagonal", fontsize=6.5); ax[0].text(-0.95, -0.14, "polylog on axes", fontsize=6.5, color=INK2)
ax[0].set(xlabel="$d(A)$", ylabel="$d(B)$", title="Exponent of the price"); cb = fig.colorbar(im, ax=ax[0], shrink=0.85, ticks=[0, 0.25, 0.5, 0.75, 1]); cb.outline.set_visible(False)
P = J("e1c_phase")["casos"]
for c, i, lab in ((BLUE, 0, "opposite, $d=\\pm1/2$"), (ORANGE, 2, "opposite, $\\min|d|=1/4$"), (AQUA, 3, "balanced vs biased")):
    F = P[i]["filas"]; ax[1].plot([r["log10_n"] for r in F], [r["exponente"] for r in F], color=c, marker="o", label=lab); ax[1].axhline(P[i]["exponente_teorico"], **REF)
ax[1].set(xscale="log", xlabel="$\\log_{10} n$", ylabel="$\\log$ price $/\\log n$", title="Convergence to the predicted exponent", ylim=(-0.03, 0.86)); ax[1].legend(loc="upper left", ncol=1)
out(fig, "phase")

# 5. historia: T, k, m
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.6))
S = np.geomspace(0.7, 180, 40); q = norm.ppf(0.95)
for o, c, mk in ((2, BLUE, "o"), (4, ORANGE, "s"), (6, AQUA, "D")):
    F = J(f"e4b_k_o{o}")["filas"]; A, B = pair_O(o); C = np.array([info(nodes(A), nodes(B), s)[2] for s in S])
    ax[0].plot(S, np.log(20) / C, color=c, lw=1.0, alpha=0.6); ax[0].plot([r["s"] for r in F], [r["T"] for r in F], color=c, marker=mk, lw=0, label=f"$2m={o}$")
    for r in F:
        if r["T"] * 4000 >= 4e7:                          # la simulación llegó a su tope sin alcanzar el 5 %: cota inferior
            for a_, v in ((ax[0], r["T"]), (ax[1], r["producto"])): a_.annotate("", (r["s"], v * 3.2), (r["s"], v * 1.15), arrowprops=dict(arrowstyle="->", color=c, lw=1.3))
    ax[1].plot([r["s"] for r in F], [r["producto"] for r in F], color=c, marker=mk, label=f"$2m={o}$")
ax[0].set(xscale="log", yscale="log", xlabel="$k/\\sigma^2$ (reads per task)", ylabel="tasks $T$", title="Tasks needed to identify the prior"); ax[0].legend(loc="upper right")
ax[1].set(xscale="log", yscale="log", xlabel="$k/\\sigma^2$ (reads per task)", ylabel="total reads $Tk/\\sigma^2$", title="Total budget", ylim=(120, 9e4)); ax[1].legend(loc="upper right")
out(fig, "history")

# 6. seguridad
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.6)); d = np.geomspace(1e-5, 0.3, 120)
Sx = {}
for m_, c in ((1, BLUE), (2, ORANGE), (3, AQUA), (10, VIOLET)):
    y = np.array([cms(m_, norm.ppf(x)) for x in d]); Sx[m_] = y
    zz = np.linspace(0.3, 11, 300); ax[0].plot(d, y, color=c, label=f"$2m={2*m_}$"); ax[1].plot([cms(m_, -z) for z in zz], zz, color=c, label=f"$2m={2*m_}$")
ax[0].plot(d, d, **REF, label="declared")
ax[0].set(xscale="log", yscale="log", xlabel="failure rate declared by the Gaussian model", ylabel="largest true failure rate", title="Hidden failure $c^*(2m,\\delta)$"); ax[0].legend(loc="lower right", ncol=2)
x = np.geomspace(1e-3, 0.3, 80); ax[1].plot(x, -norm.ppf(x), **REF, label="Gaussian")
ax[1].set(xscale="log", xlabel="failure rate to certify", ylabel="margin (standard deviations)", title="Margin that certifies", xlim=(1e-3, 0.3), ylim=(0, 10.5)); ax[1].legend(loc="upper right")
out(fig, "safety")

# 7. SING-EB-BO
Q = J("e4_summary")
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.7), gridspec_kw=dict(width_ratios=[1, 1.1]))
TT = [100, 1000, 10000, 100000]
for (w, l), c, lab in ((("P", "A"), BLUE, "P (biased)"), (("S", "B"), ORANGE, "S (biased)"), (("S", "A"), AQUA, "S (balanced)")):
    r = next(r for r in J(f"e4b_{w}_n10000")["filas"] if r["ley"] == l)
    ax[0].errorbar(TT, [r["EB"][str(t)]["media"][0] for t in TT], [2 * r["EB"][str(t)]["ee"][0] for t in TT], color=c, marker="o", capsize=0, label=lab)
ax[0].axhline(r["GP"] if l != "A" else J("e4b_P_n10000")["filas"][0]["GP"], **REF); ax[0].text(1.2e5, J("e4b_P_n10000")["filas"][0]["GP"] * 1.05, "GP rule on biased laws", fontsize=7, color=INK2, ha="right", va="bottom")
ax[0].set(xscale="log", yscale="log", xlabel="past tasks $T$", ylabel="risk / oracle risk", title="Margin game, $n=10^4$", ylim=(0.93, 9)); ax[0].set_yticks([1, 2, 4, 6]); ax[0].set_yticklabels(["1", "2", "4", "6"]); ax[0].minorticks_off(); ax[0].legend(loc="lower left", bbox_to_anchor=(0, 0.1))
rows = [(a, k) for a in ("EI-MC", "UCB", "KG") for k in ("sesgadas", "equilibradas")]
for i, (a, k) in enumerate(rows):
    r = Q["H3"][a]["6400"][k]; y = -i - 0.6 * (i // 2); c = BLUE if k == "sesgadas" else ORANGE
    ax[1].plot([100 * r["ic"][0], 100 * r["ic"][1]], [y, y], color=c, lw=1.5); ax[1].plot(100 * r["rel"], y, "o", color=c, ms=6, label={"sesgadas": "biased laws", "equilibradas": "balanced laws and GP"}[k] if i < 2 else None)
ax[1].axvline(0, color=INK2, lw=0.8); ax[1].set_yticks([-0.5, -3.1, -5.7]); ax[1].set_yticklabels(["GP-MCMC", "GP-UCB", "GP-KG"]); ax[1].grid(axis="y", visible=False)
ax[1].set(xlabel="change in simple regret (%), $T=6400$", title="Eight-point BO, $n=100$", ylim=(-9.2, 0.6)); ax[1].legend(loc="lower left", ncol=1, fontsize=7)
out(fig, "ebbo")

# 8. agarre
G = [g for g in J("e4c_grasp")["filas"] if g["delta"] == 0.01]
L = [("gaussiana", "Gaussian"), ("adherencia (2 momentos)", "stick–slip"), ("peor para SafeOpt 2m=2", "worst, $2m=2$"), ("peor para SafeOpt 2m=4", "worst, $2m=4$"), ("peor para SafeOpt 2m=6", "worst, $2m=6$")]
fig, ax = plt.subplots(figsize=(6.0, 2.7))
for j, (p, c, lab) in enumerate((("SafeOpt-GP", BLUE, "Gaussian quantile"), ("Unscented BO", ORANGE, "Unscented BO"), ("certificada 2m=2", AQUA, "certified, two moments"), ("SING-EB T=1000", VIOLET, "archive, $T=1000$"))):
    v = [next(g for g in G if g["ley"] == l)["politicas"][p]["fallo"] for l, _ in L]
    b = ax.bar(np.arange(5) + (j - 1.5) * 0.2, 100 * np.array(v), 0.185, color=c, label=lab)
    if j == 0:
        for r_, y in zip(b, v): ax.text(r_.get_x() + 0.09, 100 * y + 0.25, f"{100*y:.1f}", ha="center", fontsize=7, color=INK2)
ax.axhline(1, **REF); ax.set_xlim(-0.55, 5.15); ax.text(5.13, 1.25, "declared 1%", fontsize=7, color=INK2, ha="right"); ax.set_xticks(range(5)); ax.set_xticklabels([b for _, b in L]); ax.grid(axis="x", visible=False)
ax.set(ylabel="true failure rate (%)", title="Planar grasp: failures behind a declared 1%"); ax.legend(loc="upper left", ncol=1)
out(fig, "grasp")

# 9. HPO
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.7), sharey=True); F = list(Q["H6"]["familias"]); yy = -np.arange(len(F) + 1.0)
for a, get, c, t in ((ax[0], lambda f: Q["H6"]["global_"] if f is None else Q["H6"]["familias"][f]["dif"], BLUE, "Gain of SING-EB over the GP rule"),
                     (ax[1], lambda f: Q["H7"]["global_"][0] if f is None else Q["H7"]["familias"][f], ORANGE, "Asymmetry of small effects")):
    for y, f in zip(yy, [None] + F):
        r = get(f); s = 1e3 if a is ax[0] else 1; v = r["media"] if a is ax[0] else r["log_razon"]
        a.plot([s * r["ic"][0], s * r["ic"][1]], [y, y], color=c, lw=2.2 if f is None else 1.3); a.plot(s * v, y, "o", color=c, ms=7 if f is None else 5)
    a.axvline(0, color=INK2, lw=0.8); a.set_title(t); a.grid(axis="y", visible=False)
ax[0].set_yticks(yy); ax[0].set_yticklabels(["all families"] + F); ax[0].set_xlabel("relative improvement ($\\times10^{-3}$)"); ax[1].set_xlabel("$\\log(N_+/N_-)$, $|y|\\leq 0.01$")
out(fig, "hpo")

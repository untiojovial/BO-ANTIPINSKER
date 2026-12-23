"""Exp. 1A: precio minimax exacto (Arb) de las parejas racionales O, P, S, K para 2m=2,4,6.

El suelo es un certificado: vale para todo umbral y, por el Lema 2, para toda política adaptativa.
Uso: e1a_pairs.py {O|P|S|K} orden
"""
import sys
from common import save
from antipinsker.pairs import *
from antipinsker.margin import *
import math

w, o = sys.argv[1], int(sys.argv[2])
ctx.prec = 80
A, B = dict(O=pair_O, P=pair_P, S=pair_S, K=pair_K)[w](o)
l10 = lambda x: float((x.log() / arb(10).log()).mid())
dec = lambda x: x.str(8, radius=True) if l10(x) < 15 else f"10^{l10(x):.4f}"
law = lambda L: dict(piezas=[[s, str(m), str(a), str(d)] for s, m, a, d in L.pieces], atomos=[[str(x), str(v)] for x, v in L.atoms],
                     ancho=str(L.width), momentos_ok=all(L.moment(j) == gauss_moment(j) for j in range(o + 1)), momento_siguiente=str(L.moment(o + 1)))
rows = []
for n in (100, 300, 1000, 3000, 10000):
    p, tau, (UA, ta), (UB, tb) = price(A, B, n)
    target = arb(p.mid()) * arb("0.99")
    ok, cells = floor_certificate(A, B, n, UA, UB, target)
    g = max((risk(L, n, 0.0) / U for L, U in ((A, UA), (B, UB))), key=lambda z: float(z.log().mid()))
    rows.append(dict(n=n, precio=dec(p), log10_precio=l10(p), tau=tau, suelo_certificado=dec(target), log10_suelo=l10(target), certificado=ok, celdas=cells,
                     log10_techo_A=l10(UA), log10_techo_B=l10(UB), tau_A=ta, tau_B=tb, GP_peor=dec(g), log10_GP=l10(g)))
    print(w, o, {k: rows[-1][k] for k in ("n", "precio", "suelo_certificado", "certificado", "celdas", "GP_peor")}, flush=True)
save(f"e1a_{w}{o}", dict(pareja=w, orden=o, A=law(A), B=law(B), filas=rows))

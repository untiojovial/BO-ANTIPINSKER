"""Exp. 1E: información por tarea con k lecturas, ley de potencias a baja señal y reparto óptimo k*=sigma^2 s*."""
import sys
from common import save
import numpy as np
from scipy.optimize import minimize_scalar
from antipinsker.history import *
from antipinsker.pairs import pair_O, pair_S

out = []
for w, f in (("O", pair_O), ("S", pair_S)):
    for o in (2, 4, 6):
        A, B = f(o); P, Q = nodes(A), nodes(B)
        D = float(A.moment(o + 1) - B.moment(o + 1))
        low = [(s, info(P, Q, s)[0] / leading_chi2(D, o + 1, s)) for s in (1e-4, 1e-3, 1e-2)]
        S = np.geomspace(0.3, 300, 28); C = np.array([info(P, Q, s)[2] / s for s in S]); i = int(C.argmax())
        r = minimize_scalar(lambda t: -info(P, Q, np.exp(t))[2] / np.exp(t), bounds=(np.log(S[max(i-1,0)]), np.log(S[min(i+1,27)])), method="bounded", options=dict(xatol=1e-3))
        s = float(np.exp(r.x)); best = -r.fun
        gain = {sg: best / (info(P, Q, 1 / sg**2)[2] * sg**2) for sg in (1, 2, 4, 8)}
        out.append(dict(pareja=w, orden=o, Delta=D, chi2_sobre_lider=low, s_opt=s, tasa=best, ganancia=gain,
                        pendiente=float(np.log(gain[8] / gain[4]) / np.log(2))))
        print(out[-1])
save("e1e_history", out)

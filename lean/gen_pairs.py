"""Escribe AntiPinsker/Pairs.lean a partir de results/e1a_*.json: ninguna fracción se copia a mano."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
q = lambda s: f"({s})" if ("/" in s or "-" in s) else s
out = ['import AntiPinsker.Moments', '', '/-!', '# Parejas racionales O, P y S con 2, 4 y 6 momentos', '',
       'Archivo generado por `gen_pairs.py` a partir de `results/e1a_*.json`.  La comprobación de momentos es',
       'aritmética exacta en `ℚ`, evaluada por el núcleo (`decide +kernel`).', '-/', '',
       'open MeasureTheory Set', 'open scoped ENNReal', '', 'namespace AntiPinsker', '']
for w in "OPS":
    for o in (2, 4, 6):
        d = json.loads((R / f"results/e1a_{w}{o}.json").read_text())
        for k in "AB":
            L = d[k]; n = f"{k}_{w}{o}"
            pcs = ", ".join(f"⟨{q(str(s))}, {q(m)}, {q(a)}, {q(e)}⟩" for s, m, a, e in L["piezas"])
            at = ", ".join(f"({x}, {y})" for x, y in L["atomos"])
            out += [f"def {n} : Law where", f"  pieces := [{pcs}]", f"  atoms := [{at}]", "",
                    f"theorem {n}_match : MomentMatch {o} {n}.meas :=",
                    f"  {n}.momentMatch {o} (by decide +kernel) (by decide +kernel)", ""]
out += ["end AntiPinsker", ""]
(R / "lean/AntiPinsker/Pairs.lean").write_text("\n".join(out))

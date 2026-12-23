"""Verifica el artículo: cifras, tablas y figuras regeneradas; ningún decimal tecleado a mano; citas, etiquetas y macros.

Uso: check_numbers.py            (sale con código 1 si algo falla)
"""
import hashlib, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from make_numbers import build, ROOT

P = ROOT / "paper"; bad = []
# Parámetros de diseño fijados en docs/PROTOCOL_EXPERIMENTS.md o en el código: no son resultados.
PARAM = {"0.01": "delta y ventana de H7", "0.02": "ventana exploratoria", "0.05": "ventana exploratoria", "0.1": "ruido de e4a", "0.5": "ruido de e1b",
         "0.25": "desviación de e4c, cm", "1.5": "filtro de SING-EB y tolerancia de H8", "4.20.0": "versión de Lean", "8.22.6": "teorema de Szegő", "1.2": "interlineado"}
B = build()
for f, s in B.items():
    if not (P / f).exists() or (P / f).read_text() != s: bad.append(f"{f} no coincide con results/")
src = {p.name: p.read_text() for p in sorted((P / "sections").glob("*.tex"))} | {"main.tex": (P / "main.tex").read_text()}
strip = lambda s: re.sub(r"(?<!\\)%.*", "", s)
for n, s in src.items():
    t = re.sub(r"\d*\.\d+\s*(\\linewidth|in\b|em\b|pt\b)|\\(label|ref|cite\w*|input|includegraphics)(\[[^]]*\])?\{[^}]*\}|\[11pt\]", " ", strip(s))
    for x in re.findall(r"\d+(?:\.\d+)+", t):
        if x not in PARAM: bad.append(f"{n}: decimal a mano {x}")
allt = strip("\n".join(src.values()) + "\n".join(v for k, v in B.items() if k != "numbers.tex"))
mac = re.findall(r"\\newcommand\{\\(\w+)\}", B["numbers.tex"]); used = {m for m in mac if re.search(rf"\\{m}(?![A-Za-z])", allt)}
print("macros:", len(mac), "sin usar:", sorted(set(mac) - used))
for t in B:
    if t.startswith("tables/") and f"\\input{{{t[:-4]}}}" not in allt: bad.append(f"{t} no se usa")
cites = {c.strip() for g in re.findall(r"\\cite\w*(?:\[[^]]*\])?\{([^}]*)\}", allt) for c in g.split(",")}; keys = set(re.findall(r"^@\w+\{([^,]+),", (P / "references.bib").read_text(), re.M))
bad += [f"cita sin referencia {c}" for c in cites - keys] + [f"referencia sin citar {k}" for k in keys - cites]
labs, refs = re.findall(r"\\label\{([^}]*)\}", allt), set(re.findall(r"\\(?:eq)?ref\{([^}]*)\}", allt))
bad += [f"etiqueta repetida {l}" for l in set(labs) if labs.count(l) > 1] + [f"referencia rota {r}" for r in refs - set(labs)]
w = len(re.sub(r"\\(begin|end)\{abstract\}", "", src["00_abstract.tex"]).split()); print("palabras del resumen:", w)
if w > 250: bad.append("resumen de más de 250 palabras")
figs = set(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{figures/([^}]*)\}", allt)); have = {p.name for p in (P / "figures").glob("*.pdf")}
if figs != have: bad.append(f"figuras distintas: {figs ^ have}")
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, str(P / "make_figures.py"), d], check=True, stderr=subprocess.DEVNULL)
    h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    bad += [f"figura {f} no coincide" for f in sorted(have) if h(P / "figures" / f) != h(Path(d) / f)]
log = P / "main.log"
if log.exists():
    L = log.read_text(errors="ignore"); pg = re.search(r"Output written on main.pdf \((\d+) pages", L); print("páginas:", pg and pg[1])
    if "undefined" in L: bad.append("LaTeX: referencias sin definir")
    if not pg or not 28 <= int(pg[1]) <= 38: bad.append("fuera del intervalo de 28 a 38 páginas")
print("\n".join("FALLO " + b for b in bad) or "TODO COINCIDE"); sys.exit(bool(bad))

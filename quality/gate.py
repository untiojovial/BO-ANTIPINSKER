#!/usr/bin/env python3
"""Control de calidad del articulo: vuelve a comprobar las objeciones de paper/REVIEWER_2_AUDIT.md.

  gate.py              todos los controles
  gate.py --rapido     todos menos las pruebas (unos 15 s)
  gate.py --sellar     acepta los enunciados actuales en claims.json, DESPUES de repasar sus pruebas
  gate.py --lean       recompila Lean, regenera la lista de axiomas y sella las fuentes (varios minutos)
  gate.py --push       exige ademas que no queden cambios sin confirmar (hook pre-push de git)
  gate.py --hook push|stop   entrada de los hooks de Claude Code (.claude/settings.json)

Salida: 0 pasa, 1 hay fallos, 3 falta una herramienta y algo no se ha podido comprobar.
Que pase NO garantiza que un revisor acepte el articulo: ver la lista de tareas humanas en paper/SUBMISSION_CHECKLIST.md.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = os.environ | {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MPLBACKEND": "Agg"}
VIGILADO = ("paper/", "docs/", "results/", "src/", "experiments/", "tests/", "lean/", "quality/", "upstream/", "README.md")
PAGINAS, RESUMEN, DESBORDE = (28, 38), 250, 2.0  # intervalo del encargo, palabras y puntos


class Falta(Exception):
    """No se puede comprobar: falta una herramienta."""


def run(*a, cwd=ROOT, t=200):
    return subprocess.run([str(x) for x in a], cwd=cwd, env=ENV, capture_output=True, text=True, errors="ignore", timeout=t)


def git(*a):
    return run("git", *a).stdout.strip()


def python():
    for p in (os.environ.get("PY"), ROOT / ".venv/bin/python", sys.executable):
        if p and shutil.which(str(p)) and run(p, "-c", "import numpy,scipy,matplotlib,flint,cvxpy,pytest").returncode == 0: return p
    raise Falta("falta el entorno de Python: python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'")


def tool(x):
    return shutil.which(x) or (_ for _ in ()).throw(Falta(f"falta {x} (TeX Live y poppler-utils)"))


sha = lambda s: hashlib.sha256(s if isinstance(s, bytes) else s.encode()).hexdigest()
plano = lambda s: re.sub(r"\s+", " ", s)
sin_comentarios = lambda s: re.sub(r"(?<!\\)%.*", "", s)


def secciones(R):
    return {p.stem: sin_comentarios(p.read_text()) for p in sorted((R / "paper/sections").glob("*.tex"))}


# ---------------------------------------------------------------- controles
def cifras(R):
    """Cifras, tablas, figuras y citas regeneradas desde results/; ningun decimal a mano."""
    r = run(python(), R / "paper/check_numbers.py"); return [l[6:] for l in r.stdout.splitlines() if l.startswith("FALLO ")] or ([] if r.returncode == 0 else [r.stderr[-400:]])


def pdf(R):
    """El PDF guardado sale de las fuentes, sin errores, con fuentes incrustadas y figuras vectoriales."""
    for x in ("latexmk", "pdflatex", "pdftotext", "pdffonts", "pdfimages"): tool(x)
    bad, P = [], R / "paper"
    with tempfile.TemporaryDirectory() as d:
        D = Path(d) / "p"; shutil.copytree(P, D, ignore=lambda _, f: [x for x in f if x.startswith("main.") and x != "main.tex"])
        run("latexmk", "-pdf", "-interaction=nonstopmode", "main.tex", cwd=D)
        L = (D / "main.log").read_text(errors="ignore") if (D / "main.log").exists() else ""; pg = re.search(r"Output written on main.pdf \((\d+) pages", L)
        if not pg: return ["LaTeX no compila: " + " ".join(re.findall(r"^! .*", L, re.M)[:3])]
        bad += [f"LaTeX: {x}" for x in sorted(set(re.findall(r"^(?:! .*|.*(?:undefined|multiply defined).*)", L, re.M)))]
        bad += [f"linea que se sale {x} pt" for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt", L) if float(x) > DESBORDE]
        if not PAGINAS[0] <= int(pg[1]) <= PAGINAS[1]: bad.append(f"{pg[1]} paginas, fuera de {PAGINAS}")
        txt = lambda p: run("pdftotext", "-layout", p, "-").stdout
        if not (P / "main.pdf").exists() or txt(P / "main.pdf") != txt(D / "main.pdf"): bad.append("main.pdf no corresponde a las fuentes: recompilar")
        f = run("pdffonts", D / "main.pdf").stdout.splitlines()[2:]
        bad += [f"fuente Type 3 o sin incrustar: {l.split()[0]}" for l in f if "Type 3" in l or l.split()[-5] != "yes"]
        if len(run("pdfimages", "-list", D / "main.pdf").stdout.splitlines()) > 2: bad.append("hay figuras de mapa de bits")
    return bad


TONO = r"clearly|obviously|trivially|of course|novel|novelty|groundbreaking|state[- ]of[- ]the[- ]art|remarkabl[ey]|surprising(?:ly)?|striking(?:ly)?|unprecedented|dramatic(?:ally)?|revolutionary|elegant(?:ly)?|na[i\"]+ve|flawed|unfortunately|for the first time|we are the first|very|really|\w+n't"
ISE = set("noise likewise otherwise precise raise raises raised arise arises rise wise exercise comprise comprises promise concise premise stepwise pairwise piecewise revise revised devise supervised compromise imprecise".split())


def redaccion(R):
    """Tono, ortografia uniforme, palabras repetidas, marcadores olvidados, figuras y tablas citadas."""
    bad, S = [], secciones(R); T = R / "paper/tables"
    for n, s in S.items():
        t = re.sub(r"\\(?:file|cite\w*|label|ref|eqref|input|includegraphics)(?:\[[^]]*\])?\{[^}]*\}", "X", s); u = re.sub(r"\$[^$]*\$", "X", t)
        bad += [f"{n}: tono «{x}»" for x in re.findall(rf"\b(?:{TONO})\b", u, re.I)]
        bad += [f"{n}: ortografia mezclada «{w}»" for w in re.findall(r"\b[a-zA-Z]+is(?:e|es|ed|er|ers|ing|ation|ations)\b", u) if w.lower() not in ISE and not re.search(r"(?:rais|aris|precis)ing$", w)]
        bad += [f"{n}: palabra repetida «{x}»" for x in re.findall(r"\b([a-zA-Z]{2,}) \1\b", plano(u))]
        bad += [f"{n}: marcador «{x}»" for x in re.findall(r"TODO|FIXME|XXX|\?\?|lorem ipsum", s)]
        bad += [f"{n}: caracter no ASCII «{x}»" for x in sorted(set(re.findall(r"[^\x00-\x7F]", s)))]
    al = "\n".join(S.values()); fl = al + "\n".join(p.read_text() for p in T.glob("*.tex"))
    bad += [f"{x} no se cita en el texto" for x in re.findall(r"\\label\{((?:fig|tab):[^}]*)\}", fl) if not re.search(rf"\\ref\{{{x}\}}", al)]
    return bad


# (objecion, fichero, texto que debe estar / que no debe volver). Expresiones regulares sobre el texto en una sola linea.
REVISOR = [
    ("P1 relevancia", "09_discussion", r"real-data experiment found no loss that could be recovered", 1),
    ("P1 relevancia", "01_intro", r"We have not established how often real populations", 1),
    ("P3 precedentes", "01_intro", r"The search was not a systematic review", 1),
    ("P3 precedentes", "01_intro", r"The two-point method is theirs", 1),
    ("P4 comparacion", "01_intro", r"complementary to them, not a criticism of them", 1),
    ("P4 comparacion", "01_intro", r"does \\emph\{not\} contradict it", 1),
    ("R1 dominios infinitos", "01_intro", r"On infinite design spaces we prove the lower bound .{0,40}but do not compare it", 1),
    ("R1 dominios infinitos", "09_discussion", r"no proof that the Gaussian prior does better", 1),
    ("R2 nombre", "01_intro", r"The settings differ: Pinsker", 1),
    ("R3 correcciones", "01_intro", r"programming errors corrected after sealing", 1),
    ("R3 correcciones", "01_intro", r"\brun once\b", 0),
    ("R4 Unscented BO", "D_protocol", r"compared the improvement at sigma points with the robust incumbent", 1),
    ("R5 funneled BO", "08_experiments", r"coincide with the warped", 0),
    ("R6 H5 por construccion", "08_experiments", r"This is the slip probability assigned to the law", 1),
    ("R6 H5 por construccion", "08_experiments", r"serve as checks of theory and code", 1),
    ("R7 punto censurado", "05_history", r"The arrow marks a lower bound", 1),
    ("R7 punto censurado", "08_experiments", r"at least \\kOneMax", 1),
    ("R8 cota localizada", "07_singeb", r"v_L=\\E\\big\[y'\^2", 1),
    ("R9 ventanas", "08_experiments", r"we treat them as exploratory", 1),
    ("R10 dano con T pequeno", "08_experiments", r"\\emph\{raises\} regret", 1),
    ("R11 alcance de Lean", "C_lean", r"What is not verified", 1),
    ("R12 datos", "09_discussion", r"not a robot", 1),
    ("R12 datos", "09_discussion", r"One repository of hyperparameter tables", 1),
    ("R13 exponente", "09_discussion", r"in Theorem~\\ref\{thm:eb\}\(c\) can be improved", 1),
    ("R14 reparto", "05_history", r"Let \$A\\ne B\$ belong to \$\\Mtm\$, with supports at distance zero", 1),
    ("R14 reparto", "05_history", r"Equal means are essential", 1),
    ("R15 covarianza singular", "00_abstract", r"finite design sets with nonsingular covariance", 1),
    ("R15 covarianza singular", "01_intro", r"finite set of designs with nonsingular covariance", 1),
    ("R16 fallo oculto", "01_intro", r"at least the declared one for every data set .{0,140}when those data are precise", 1),
    ("R17 archivo grande", "01_intro", r"if the archive grows as a suitable power", 1),
]
CITAS = "pinsker1980 brownlow1996 duchi2018 kato2025 komiyama2021 wuyang2020 bandeira2023 katsevich2022 diakonikolas2017 cailow2011 vidakovic2000".split()


def revisor(R):
    """Las objeciones ya resueltas de REVIEWER_2_AUDIT.md no han vuelto, y los resultados negativos siguen a la vista."""
    S = {k: plano(v) for k, v in secciones(R).items()}; A = (R / "paper/REVIEWER_2_AUDIT.md").read_text()
    bad = [f"{i}: {'falta' if q else 'ha vuelto'} en {f}: {x}" for i, f, x, q in REVISOR if bool(re.search(x, S.get(f, ""))) != bool(q)]
    bad += [f"P3 precedentes: falta la cita {c} en 01_intro" for c in CITAS if c not in S["01_intro"]]
    con = {i.split()[0] for i, *_ in REVISOR}; bad += [f"objecion {r} de la auditoria sin control en gate.py" for r in re.findall(r"^\| (R\d+) \|", A, re.M) if r not in con]
    H = json.loads((R / "results/e4_summary.json").read_text()); hyp = plano((R / "paper/tables/hyp.tex").read_text())
    neg = [f"{h} {k}" for h, v in H.items() for k, x in v.items() if k.startswith("ok") and not x]
    if hyp.count("not supported") != len(neg): bad.append(f"la tabla de hipotesis no muestra las {len(neg)} no cumplidas")
    if "H6 ok" in neg and "but not in real hyperparameter tuning" not in S["00_abstract"]: bad.append("el resumen oculta el resultado negativo H6")
    if "H7 ok" in neg and "no conclusive evidence" not in S["00_abstract"]: bad.append("el resumen oculta el resultado negativo H7")
    return bad


def enunciados(R):
    """{etiqueta: (enunciado en el articulo, tiene prueba o cita)}"""
    S = secciones(R); al = "\n".join(S.values()); E = {}
    for m in re.finditer(r"\\begin\{(theorem|lemma|proposition|corollary)\}.*?\\end\{\1\}", al, re.S):
        l = re.search(r"\\label\{((?:thm|lem|prop|cor):[^}]*)\}", m[0]); k = l[1] if l else f"sin etiqueta: {m[0][:60]!r}"
        cerca = al[m.end():m.end() + 900].split("\\begin{theorem}")[0].split("\\begin{lemma}")[0]
        E[k] = (plano(m[0]), "\\begin{proof}" in cerca or f"\\ref{{{k}}}" in S["A_proofs"])
    return E


def teoria(R, h):
    """Enunciado en docs/THEORY.md: las lineas citadas bajo el encabezado."""
    m = re.search(rf"^### {re.escape(h)}[^\d].*?$(.*?)(?=^#{{2,3}} |\Z)", (R / "docs/THEORY.md").read_text(), re.S | re.M)
    return m and (m[0].splitlines()[0], plano(" ".join(l for l in m[1].splitlines() if l.startswith(">"))))


def huella_enunciado(R, k, c, E):
    t = teoria(R, c["teoria"]) if c.get("teoria") else ("", "")
    return sha(E[k][0] + "\n" + (t[1] if t else ""))[:16]


def afirmaciones(R):
    """Cada teorema tiene prueba, enunciado en THEORY.md, tests y Lean declarados; y nadie lo ha cambiado sin repasarlo."""
    C = json.loads((R / "quality/claims.json").read_text()); E = enunciados(R); bad = []
    bad += [f"{k}: no esta en quality/claims.json" for k in E.keys() - C.keys()] + [f"{k}: esta en claims.json y no en el articulo" for k in C.keys() - E.keys()]
    tests = set(re.findall(r"^def (test_\w+)", "\n".join(p.read_text() for p in (R / "tests").glob("*.py")), re.M)); lean = set(re.findall(r"'AntiPinsker\.([\w.]+)'", (R / "results/lean_axioms.txt").read_text()))
    for k in E.keys() & C.keys():
        c = C[k]; t = teoria(R, c["teoria"]) if c.get("teoria") else None
        if not E[k][1] and not c.get("conocido"): bad.append(f"{k}: sin demostracion")
        if c.get("teoria") and (not t or "[DEM]" not in t[0]): bad.append(f"{k}: «{c['teoria']}» no figura como [DEM] en THEORY.md")
        bad += [f"{k}: no existe la prueba {x}" for x in c.get("tests", []) if x not in tests] + [f"{k}: Lean no contiene {x}" for x in c.get("lean", []) if x not in lean]
        if huella_enunciado(R, k, c, E) != c.get("sello"): bad.append(f"{k}: el enunciado ha cambiado desde el ultimo repaso. Repasar su prueba en el articulo y en THEORY.md, y despues gate.py --sellar")
    return bad


def protocolo(R):
    """Protocolo sellado sin cambios, y tablas de docs/ al dia."""
    bad = [f"{f} no coincide con el sello" for h, f in (l.split(None, 1) for l in (R / "docs/PROTOCOL_EXPERIMENTS.sha256").read_text().splitlines()) if not (R / f.strip()).exists() or sha((R / f.strip()).read_bytes()) != h]
    r = run(python(), R / "experiments/render_docs.py", "--check"); return bad + ([f"docs: {r.stdout.strip() or r.stderr[-300:]}"] if r.returncode else [])


LEAN = lambda R: sorted((R / "lean").glob("*.lean")) + sorted((R / "lean/AntiPinsker").glob("**/*.lean"))  # sin entrar en .lake


def fuentes_lean(R):
    return sha("".join(f"{p.relative_to(R)} {sha(p.read_bytes())}\n" for p in LEAN(R) + [R / "lean" / x for x in ("lean-toolchain", "lake-manifest.json", "lakefile.toml")]))


def lean(R):
    """Sin sorry, native_decide ni axiomas propios; los axiomas guardados corresponden a las fuentes actuales."""
    bad = []
    for p in LEAN(R):
        s = re.sub(r"--.*", "", re.sub(r"/-.*?-/", "", p.read_text(), flags=re.S))
        bad += [f"{p.name}: {x}" for x in re.findall(r"\b(?:sorry|admit|native_decide)\b|^\s*axiom\s+\w+", s, re.M)]
    ax = (R / "results/lean_axioms.txt").read_text(); n = len(re.findall("depends on axioms", ax))
    bad += [f"axioma no estandar: {x}" for x in {a.strip() for g in re.findall(r"axioms: \[([^]]*)\]", ax) for a in g.split(",")} - {"propext", "Classical.choice", "Quot.sound"}]
    if n == 0: bad.append("lista de axiomas vacia")
    f = R / "results/lean_sources.sha256"
    if not f.exists() or f.read_text().strip() != fuentes_lean(R): bad.append("las fuentes de Lean han cambiado desde la ultima compilacion: gate.py --lean")
    return bad


def independencia(R):
    """BO_SINGULAR intacto y en el commit fijado; sin direcciones de correo en el repositorio."""
    M = json.loads((R / "upstream/BO_SINGULAR_MANIFEST.json").read_text()); c = Path(re.search(r"/tmp/\S+?(?=[,;\s]|$)", M["access"])[0]); bad = []
    if (c / ".git").exists():
        if run("git", "-C", c, "rev-parse", "HEAD").stdout.strip() != M["commit"]: bad.append("el clon de BO_SINGULAR no esta en el commit fijado")
        if run("git", "-C", c, "status", "--porcelain").stdout.strip(): bad.append("el clon de BO_SINGULAR tiene cambios")
        bad += [f"BO_SINGULAR: {f} modificado" for f, h in M["files"].items() if not (c / f).exists() or sha((c / f).read_bytes()) != h]
    for f in run("git", "-C", R, "ls-files").stdout.splitlines():
        p = R / f
        if p.suffix in {".md", ".tex", ".py", ".bib", ".toml", ".json", ".txt", ".lean", ".sh"} and p.exists() and p.stat().st_size < 2e6:
            bad += [f"{f}: direccion de correo" for _ in re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}\b", p.read_text(errors="ignore"))[:1]]
    return bad


def pruebas(fichero):
    def f(R):
        r = run(python(), "-m", "pytest", "-q", "-x", R / "tests" / fichero); return [] if r.returncode == 0 else [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR"))] or [r.stdout[-300:] + r.stderr[-300:]]
    f.__doc__ = f"tests/{fichero}"; return f


RAPIDOS = dict(pdf=pdf, cifras=cifras, redaccion=redaccion, revisor=revisor, afirmaciones=afirmaciones, protocolo=protocolo, lean=lean, independencia=independencia)


def controles(completo):
    return RAPIDOS | ({f"pruebas:{p.stem}": pruebas(p.name) for p in sorted((ROOT / "tests").glob("test_*.py"))} if completo else {})


def pasar(completo):
    def uno(x):
        t = time.time()
        try: e, m = ("FALLO", b) if (b := x[1](ROOT)) else ("ok", [])
        except Falta as ex: e, m = "SIN COMPROBAR", [str(ex)]
        except Exception as ex: e, m = "FALLO", [f"error del propio control: {type(ex).__name__}: {ex}"]
        return x[0], e, m, time.time() - t
    with ThreadPoolExecutor(4) as ex: return list(ex.map(uno, controles(completo).items()))


# ---------------------------------------------------------------- memoria: no repetir lo que ya paso con el mismo contenido
def huella():
    h = hashlib.sha256()
    for f in sorted(run("git", "ls-files", "-co", "--exclude-standard").stdout.splitlines()):
        if f.startswith(VIGILADO) and (ROOT / f).is_file(): h.update(f.encode() + b"\0" + sha((ROOT / f).read_bytes()).encode())
    return h.hexdigest()


def memoria(escribe=None):
    p = ROOT / git("rev-parse", "--git-path", "quality-gate.json")
    if escribe: p.write_text(json.dumps(escribe))
    try: return json.loads(p.read_text())
    except (OSError, ValueError): return {}


def evaluar(completo):
    """(codigo, texto). Solo se guarda lo que pasa."""
    h, m, k = huella(), memoria(), "completo" if completo else "rapido"
    if h in (m.get("completo"), m.get(k)): return 0, "Control de calidad: ya habia pasado con este mismo contenido."
    r = pasar(completo); cod = 1 if any(e == "FALLO" for _, e, *_ in r) else 3 if any(e != "ok" for _, e, *_ in r) else 0
    if cod == 0 and huella() == h: memoria(m | {k: h})
    L = [f"{'✓' if e == 'ok' else '✗' if e == 'FALLO' else '?'} {n} ({t:.0f} s)" + "".join(f"\n    - {x}" for x in dict.fromkeys(b)) for n, e, b, t in r]
    p = (ROOT / "paper/SUBMISSION_CHECKLIST.md").read_text().count("- [ ]")
    return cod, "\n".join(L + [{0: "PASA", 1: "NO PASA", 3: "INCOMPLETO: hay controles sin comprobar"}[cod] + f". Aparte quedan {p} tareas que solo puede hacer una persona (paper/SUBMISSION_CHECKLIST.md)."])


def para_push():
    s = git("status", "--porcelain")
    if s: return 1, "Hay cambios sin confirmar, asi que lo que se subiria no es lo que se comprueba. Confirmar primero y repetir el push aparte:\n" + s[:600]
    return evaluar(True)


PUSH = re.compile(r"\bgit(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+push\b")



def es_push(c):
    """Hay una orden push de verdad: no cuenta el texto de un heredoc ni el entrecomillado, salvo en sh -c '...' y eval."""
    c = re.sub(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?^\s*\2\s*$", r"\3", c, flags=re.S | re.M)
    c = re.sub(r"((?:sh\s+-\w*c|eval)\s+)?(\"(?:\\.|[^\"\\])*\"|'[^']*')", lambda m: f"; {m[2][1:-1]} ;" if m[1] else "Q", c, flags=re.S)
    return bool(PUSH.search(c))


def hook(que):
    e = json.load(sys.stdin)
    if que == "push":
        c = e.get("tool_input", {}).get("command", "")
        if not es_push(c): return
        try: cod, t = (1, "BO_SINGULAR es de solo lectura.") if "BO_SINGULAR" in c else para_push()
        except Exception as ex: cod, t = 1, f"El control de calidad no ha podido ejecutarse: {ex}"  # ante la duda, no se sube
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": t}} if cod else {"systemMessage": "Control de calidad superado: se permite el push."}))
    elif git("status", "--porcelain", "--", *VIGILADO):  # stop: solo si hay cambios sin confirmar en lo vigilado
        cod, t = evaluar(False)
        if cod == 1 and not e.get("stop_hook_active"): print(json.dumps({"decision": "block", "reason": "Control de calidad del articulo:\n" + t}))
        elif cod: print(json.dumps({"systemMessage": "Control de calidad del articulo:\n" + t}))


def sellar():
    f = ROOT / "quality/claims.json"; C = json.loads(f.read_text()); E = enunciados(ROOT)
    for k in C.keys() & E.keys():
        if C[k].get("sello") != (n := huella_enunciado(ROOT, k, C[k], E)): print("sellado", k); C[k]["sello"] = n
    f.write_text("{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in C.items()) + "\n}\n")


def compilar_lean():
    L = ROOT / "lean"; b = run("lake", "build", cwd=L, t=3000)
    if b.returncode: sys.exit(b.stdout[-2000:] + b.stderr[-1000:])
    a = run("lake", "env", "lean", "AntiPinsker/Axioms.lean", cwd=L, t=1200)
    if a.returncode or "sorryAx" in a.stdout: sys.exit(a.stdout[-2000:] + a.stderr[-1000:])
    (ROOT / "results/lean_axioms.txt").write_text(a.stdout); (ROOT / "results/lean_sources.sha256").write_text(fuentes_lean(ROOT) + "\n"); print("Lean compilado y sellado")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--hook"]: hook(a[1])
    elif a == ["--sellar"]: sellar()
    elif a == ["--lean"]: compilar_lean()
    elif a in ([], ["--rapido"], ["--push"]):
        cod, t = para_push() if a == ["--push"] else evaluar(not a); print(t); sys.exit(cod)
    else: sys.exit(__doc__)

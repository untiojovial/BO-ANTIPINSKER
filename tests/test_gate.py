"""El control de calidad detecta de verdad los defectos: cada uno se introduce en una copia y debe saltar SU control."""
import importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
import pytest

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gate", R / "quality/gate.py"); gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
NO = shutil.ignore_patterns(".lake", "__pycache__", "main.*", "e1*", "e4a_*", "e4c*", "e4d*")


@pytest.fixture
def copia(tmp_path):
    for d in ("paper", "docs", "quality", "tests", "lean", "results", "upstream"): shutil.copytree(R / d, tmp_path / d, ignore=NO)
    return tmp_path


def cambia(R, f, a, b):
    p = R / f; s = p.read_text(); assert s.count(a) >= 1, a; p.write_text(s.replace(a, b))


S = "paper/sections/"
CASOS = [
    ("redaccion", S + "01_intro.tex", "This paper asks", "This novel paper asks", "tono"),
    ("redaccion", S + "01_intro.tex", "This paper asks", "This paper paper asks", "repetida"),
    ("redaccion", S + "C_lean.tex", "formalized" if "formalized" in (R / S / "C_lean.tex").read_text() else "is verified", "is normalised", "ortografia"),
    ("redaccion", S + "09_discussion.tex", "Limitations", "TODO Limitations", "marcador"),
    ("redaccion", S + "08_experiments.tex", " and Figure~\\ref{fig:ebbo}", "", "fig:ebbo no se cita"),
    ("revisor", S + "01_intro.tex", "The settings differ: Pinsker", "Pinsker", "R2"),
    ("revisor", S + "05_history.tex", "Let $A\\ne B$ belong to $\\Mtm$, with", "Let $A\\ne B$ have", "R14"),
    ("revisor", S + "00_abstract.tex", "but not in real hyperparameter tuning", "and in practice", "H6"),
    ("revisor", S + "01_intro.tex", "duchi2018", "otro2018", "duchi2018"),
    ("revisor", "paper/tables/hyp.tex", "not supported", "supported", "hipotesis"),
    ("revisor", "paper/REVIEWER_2_AUDIT.md", "| R1 |", "| R99 | nueva | x | y |\n| R1 |", "R99"),
    ("afirmaciones", S + "03_antipinsker.tex", "For all $n,m\\ge1$ and $t>0$", "For all $n\\ge1$ and $t>0$", "thm:anti: el enunciado ha cambiado"),
    ("afirmaciones", "docs/THEORY.md", "con soportes a distancia cero", "cualesquiera", "thm:history: el enunciado ha cambiado"),
    ("afirmaciones", S + "03_antipinsker.tex", "\\label{cor:finite}", "\\label{cor:otro}", "cor:otro: no esta"),
    ("afirmaciones", "tests/test_theory.py", "def test_teorema_5_1_b(", "def quitado(", "no existe la prueba test_teorema_5_1_b"),
    ("afirmaciones", "results/lean_axioms.txt", "AntiPinsker.anti_pinsker_rate'", "AntiPinsker.x'", "Lean no contiene anti_pinsker_rate"),
    ("lean", "lean/AntiPinsker/Main.lean", "\ntheorem ", "\ntheorem trampa : False := by sorry\n\ntheorem ", "sorry"),
    ("lean", "lean/AntiPinsker/Main.lean", "\ntheorem ", "\n\ntheorem ", "fuentes de Lean han cambiado"),
    ("lean", "results/lean_axioms.txt", "Quot.sound]", "Quot.sound, sorryAx]", "sorryAx"),
]


def test_la_copia_limpia_pasa(copia):
    for c in ("redaccion", "revisor", "afirmaciones", "lean"): assert getattr(gate, c)(copia) == [], c


@pytest.mark.parametrize("control,fichero,a,b,espera", CASOS, ids=[f"{c[0]}-{c[4][:18]}" for c in CASOS])
def test_cada_defecto_salta(copia, control, fichero, a, b, espera):
    cambia(copia, fichero, a, b); r = getattr(gate, control)(copia)
    assert any(espera in x for x in r), r


@pytest.mark.parametrize("orden,es", [("git push", 1), ("git push -u origin x", 1), ("git -C /r push", 1), ("cd a && git -c k=v push origin b", 1), ("git add -A && git commit -m x && git push", 1),
                                      ("git commit -m 'push'", 0), ("git status", 0), ("ls pushes", 0), ("git stash", 0), ("git log --grep push", 0),
                                      ("bash -c 'git push'", 1), ('git -C "/a b" push', 1), ('git commit -m "antes del git push"', 0), ("cat > f <<'EOF'\ngit push\nEOF\nls", 0), ("cat > f <<'EOF'\nx\nEOF\ngit push", 1)])
def test_reconoce_un_push(orden, es):
    assert gate.es_push(orden) == bool(es)


def ordenes():
    H = json.loads((R / ".claude/settings.json").read_text())["hooks"]; return H["PreToolUse"][0]["hooks"][0]["command"], H["Stop"][0]["hooks"][0]["command"]


def lanza(orden, entrada, raiz):
    return subprocess.run(["sh", "-c", orden], input=json.dumps(entrada), capture_output=True, text=True, env=os.environ | {"CLAUDE_PROJECT_DIR": str(raiz)})


def test_ordenes_de_settings(tmp_path):
    """Los comandos literales de .claude/settings.json: si gate.py esta roto no se sube nada, y el resto de ordenes sigue funcionando."""
    pre, stop = ordenes(); push = {"tool_input": {"command": "git push"}}; ls = {"tool_input": {"command": "ls"}}
    assert lanza(pre, ls, R).returncode == 0 and lanza(pre, ls, R).stdout == ""
    assert lanza(pre, push, tmp_path).returncode == 0  # rama sin control de calidad: no molesta
    (tmp_path / "quality").mkdir(); (tmp_path / "quality/gate.py").write_text("def (")
    assert lanza(pre, push, tmp_path).returncode == 2 and lanza(pre, ls, tmp_path).returncode != 2


def test_stop_y_push_en_un_repositorio(tmp_path):
    """Repositorio de juguete: limpio calla; sucio bloquea el push; un fallo detiene el final del turno una sola vez."""
    D = tmp_path / "r"; pre, stop = ordenes(); shutil.copytree(R, D, ignore=shutil.ignore_patterns(".git", ".venv", ".lake", "__pycache__", "e1b*", "e4a_e*", "e4a_w*"))
    g = lambda *a: subprocess.run(["git", "-C", D, "-c", "user.name=x", "-c", "user.email=x", *a], check=True, capture_output=True)
    g("init", "-q"); g("add", "-A"); g("commit", "-qm", "x"); assert lanza(stop, {}, D).stdout == ""
    cambia(D, S + "01_intro.tex", "This paper asks", "This novel paper asks")
    d = json.loads(lanza(pre, {"tool_input": {"command": "git push"}}, D).stdout)["hookSpecificOutput"]; assert d["permissionDecision"] == "deny" and "sin confirmar" in d["permissionDecisionReason"]
    r = json.loads(lanza(stop, {"stop_hook_active": False}, D).stdout); assert r["decision"] == "block" and "tono" in r["reason"]
    r = json.loads(lanza(stop, {"stop_hook_active": True}, D).stdout); assert "decision" not in r and "tono" in r["systemMessage"]


def test_hook_ignora_lo_demas_y_protege_upstream():
    h = lambda c: subprocess.run([sys.executable, R / "quality/gate.py", "--hook", "push"], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": c}}), capture_output=True, text=True)
    r = h("ls"); assert r.returncode == 0 and r.stdout == ""
    d = json.loads(h("git -C /tmp/BO_SINGULAR push").stdout)["hookSpecificOutput"]; assert d["permissionDecision"] == "deny"

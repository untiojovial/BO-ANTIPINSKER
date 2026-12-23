"""Genera BO_SINGULAR_MANIFEST.json: commit y SHA-256 de lo consultado en upstream (solo lectura).

Uso: python upstream/make_manifest.py /tmp/bo_singular_ref
"""
import hashlib, json, subprocess, sys
from pathlib import Path

COMMIT = "d3ddf0287be3ea051a08b739433d18a3fcaf61e2"
PATTERNS = ["README.md", "pyproject.toml", "informe/*.md", "src/bosing/*.py", "tests/*.py",
            "results/r17_*.json", "results/r18_tabla.json"]

ref = Path(sys.argv[1])
git = lambda *a: subprocess.run(["git", "-C", str(ref), *a], check=True, capture_output=True, text=True).stdout.strip()
assert git("rev-parse", "HEAD") == COMMIT, "commit distinto del fijado"
assert git("status", "--porcelain") == "", "la copia de referencia tiene cambios locales"
files = sorted({p for pat in PATTERNS for p in ref.glob(pat)})
out = {
    "repository": "https://github.com/untiojovial/BO_SINGULAR",
    "commit": COMMIT,
    "access": "solo lectura; clon en /tmp/bo_singular_ref, fuera de este repositorio",
    "files": {str(p.relative_to(ref)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
}
Path(__file__).with_name("BO_SINGULAR_MANIFEST.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
print(len(files), "archivos")

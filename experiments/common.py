import json, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
T0 = time.time()


def save(name, obj):
    p = ROOT / "results" / f"{name}.json"
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=lambda x: x.item() if hasattr(x, "item") else str(x)) + "\n")
    print(p.name, f"{time.time() - T0:.1f} s", file=sys.stderr)

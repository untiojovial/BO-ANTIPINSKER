"""Descarga TabRepo (tablas de Syne Tune en Hugging Face, revisión fijada), comprueba SHA-256 y guarda los nombres de las tareas.

Uso: TABREPO=carpeta e4d_fetch.py      (unos 20 MB; los datos no se copian al repositorio)
"""
import hashlib, json, os, urllib.request
from pathlib import Path
from common import save

REV = "eebe421f27dba59c7d90c4a8f4549a9c7911cf40"
URL = f"https://huggingface.co/datasets/synetune/blackbox-repository/resolve/{REV}/tabrepo_"
SHA = dict(CatBoost="c0d5cbe1ab17b74d9df3fe6482e09ac89af22faf9a3ce69eef7ede827d3b2b3f", ExtraTrees="687dc7cf76f5cb17a70ee971d72e415789162d8f1f9b0398d98c3a9e581e0838",
           KNeighbors="ac92847314594072a03be942bd67bd46dab143dad1ca9f7cfd368f97b200575d", LightGBM="e89f6ecf6dbb7c12e6862ce9c25dc9d39af8ca01559cc4e20e1a5368d4abdaa4",
           LinearModel="54c4ce098c6a582333f9332e86ddf7634c0f9db6ddc99d34236ef0e973ae7271", NeuralNetTorch="3c39723df01f54ac59af45764a19f25a986abe91748dd3ad5fe8ca740db1ed4c",
           RandomForest="6bc0d3814f9dcfb665df4492aa9cc0ded37564e3551b70829482375d04eab5a3", XGBoost="995e097a16438d904b8113a66a35a8fb5677e1b40308480544633d43fab57d60")
out, D = {}, Path(os.environ["TABREPO"])
for f, h in SHA.items():
    (D / f).mkdir(parents=True, exist_ok=True)
    for n in ("objectives_evaluations.npy", "metadata.json"):
        p = D / f / n
        if not p.exists():
            urllib.request.urlretrieve(f"{URL}{f}/{n}", p)
    assert hashlib.sha256((D / f / "objectives_evaluations.npy").read_bytes()).hexdigest() == h, f
    t = json.loads((D / f / "metadata.json").read_text())["task_names"]
    out[f] = t if isinstance(t, list) else json.loads(t.replace("'", '"'))
save("e4d_names", out)

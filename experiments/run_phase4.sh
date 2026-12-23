#!/bin/bash
# Reproduce la Fase 4.  Uso: PY=.venv/bin/python TABREPO=/ruta experiments/run_phase4.sh   (4 procesos, unos 25 min)
cd "$(dirname "$0")"; PY=${PY:-python}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PY TABREPO
(cd .. && sha256sum --quiet -c docs/PROTOCOL_EXPERIMENTS.sha256) || { echo "El protocolo o el código congelado ha cambiado"; exit 1; }
$PY e4d_fetch.py
{
  echo e4c_grasp.py
  for w in P S; do for n in 1000 10000; do echo "e4b_history.py $w $n"; done; done
  for o in 2 4 6; do echo "e4b_history.py k $o"; done
  for f in CatBoost ExtraTrees KNeighbors LightGBM LinearModel NeuralNetTorch RandomForest XGBoost; do echo "e4d_hpo.py $f"; done
  for k in est warp; do echo "e4a_synthetic.py $k GP 0"; for l in SA SB PA PB M; do for o in 2 4 6; do echo "e4a_synthetic.py $k $l $o"; done; done; done
} | grep -E "${ONLY:-.}" | xargs -P "${JOBS:-4}" -I{} bash -c '$PY {} > /dev/null || echo "FALLO: {}"'
$PY e4_analyze.py > /dev/null

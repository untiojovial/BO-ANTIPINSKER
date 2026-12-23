#!/bin/bash
# Reproduce la Fase 1.  Uso: PY=.venv/bin/python experiments/run_phase1.sh   (4 procesos)
cd "$(dirname "$0")"; PY=${PY:-python}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PY
{
  for w in O P S K; do for o in 2 4 6; do echo "e1a_pairs.py $w $o"; done; done
  for k in est warp; do for n in 25 100 400 1600; do for o in 0 2 4 6; do echo "e1b_simple_regret.py $k $n $o"; done; done; done
  echo e1c_phase.py; echo e1d_safety.py; echo e1e_history.py; echo e1f_worst.py; echo e1g_kink.py
} | grep -E "${ONLY:-.}" | xargs -P "${JOBS:-4}" -I{} bash -c '$PY {} > /dev/null || echo "FALLO: {}"'

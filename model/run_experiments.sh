#!/bin/bash
# Staffing-level runs. Add Slurm #SBATCH lines here once the ASU account/partition is known.
set -euo pipefail
cd "$(dirname "$0")/.."
python model/check_inputs.py
python model/model.py --teps 15 --shelters 3
python model/model.py --teps 30 --shelters 5
python model/model.py --teps 60 --shelters 8

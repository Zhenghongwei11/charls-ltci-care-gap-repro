#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PYBIN="${PYBIN:-python3.12}"
if ! command -v "$PYBIN" >/dev/null 2>&1; then
  PYBIN="python3"
fi

VENV_DIR=".venv"
"$PYBIN" -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip
pip install -r requirements.txt

python scripts/reproduce_figures.py --out-dir outputs/figures
python scripts/export_tables.py --out supplementary_tables/SUPPLEMENTARY_TABLES.xlsx

echo "Reproduction complete. Figures: outputs/figures; tables: supplementary_tables/SUPPLEMENTARY_TABLES.xlsx"

#!/bin/bash
# build.sh — Build standalone del bundle .app (mai alias mode).
set -euo pipefail

echo "==> Ambiente pulito (.venv, build, dist)"
rm -rf .venv build dist
python3 -m venv .venv
source .venv/bin/activate

echo "==> Aggiorno gli strumenti e installo le dipendenze"
python -m pip install --upgrade pip setuptools wheel >/dev/null
pip install -r requirements.txt

echo "==> Costruisco il bundle con py2app (standalone)"
python setup.py py2app

deactivate
echo ""
echo "==> Fatto. Bundle: dist/Lettera72.app"
echo "   Avvio:        open dist/Lettera72.app"
echo "   Diagnostica:  ./dist/Lettera72.app/Contents/MacOS/Lettera72"

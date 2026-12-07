#!/bin/sh
# Installs PyTorch (CPU) and Transformers once, on the application's workspace, then trains.
set -e
VENV=/workspace/.venv
if [ ! -f "$VENV/.ready" ]; then
  python -m venv "$VENV"
  "$VENV/bin/pip" install -q --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch==2.8.0
  "$VENV/bin/pip" install -q --no-cache-dir transformers==5.22.2 accelerate==1.10.1 safetensors
  touch "$VENV/.ready"
fi
exec "$VENV/bin/python" -u train.py

#!/usr/bin/env bash
# One-time setup on a fresh machine (Linux, Python 3.11+). Everything here is free.
set -euo pipefail
cd "$(dirname "$0")"
PYLIB="${PYLIB:-/tmp/pylib}"; MODELS_DIR="${MODELS_DIR:-/tmp/models}"
pip install --break-system-packages --target "$PYLIB" -r requirements.txt
mkdir -p "$MODELS_DIR"
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s "$MODELS_DIR/$f" ] || curl -fL -o "$MODELS_DIR/$f" "$B/$f"; done
echo "Done. Now:  export PYTHONPATH=$PYLIB MODELS_DIR=$MODELS_DIR"

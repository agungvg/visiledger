#!/usr/bin/env bash
# Download VisionPsy2-850M GGUF (q4_k_m-imat + mmproj, ~578 MB total, Apache-2.0)
# from the official qvac Hugging Face repo. No account/token needed (public, ungated).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p models
base=https://huggingface.co/qvac/VisionPsy2-850M-GGUF/resolve/main
curl -L --fail -C - -o models/VisionPsy2-850M-q4_k_m-imat.gguf "$base/VisionPsy2-850M-q4_k_m-imat.gguf"
curl -L --fail -C - -o models/mmproj-VisionPsy2-850M-q8.gguf  "$base/mmproj-VisionPsy2-850M-q8.gguf"
ls -lh models/

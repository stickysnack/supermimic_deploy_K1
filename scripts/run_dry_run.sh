#!/usr/bin/env bash
set -euo pipefail

POLICY=${POLICY:?set POLICY to the ONNX policy}
PLANT=${PLANT:?set PLANT to k1_plant.json}
MOTION=${MOTION:?set MOTION to a K1 .npz motion}

python3 scripts/deploy_k1.py \
  --backend booster --dry-run \
  --onnx "$POLICY" --plant "$PLANT" --motion "$MOTION" \
  --log "runs/dry-run-$(date +%Y%m%d-%H%M%S).npz"

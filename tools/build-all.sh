#!/usr/bin/env bash
set -euo pipefail

python3 tools/download_sources.py
python3 tools/generate.py
python3 tools/check_golden.py
python3 tools/verify_positions.py
python3 tools/build_shards.py
lake build NorthwestTerritoriesLaw
python3 tools/check_shards.py
if grep -R -n -E '\bsorry\b|native_decide' --include='*.lean' Gen NorthwestTerritoriesLaw.lean NorthwestTerritoriesLaw; then
  echo 'Prohibited proof escape found' >&2
  exit 1
fi

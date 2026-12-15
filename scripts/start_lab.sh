#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -x ".lake/build/bin/wonder-engine" ]]; then
  echo "Building Lean 4 Wonder Engine kernel..."
  lake build
fi

PORT="${1:-8788}"
echo "Starting Wonder Engine Lab on http://127.0.0.1:${PORT}"
exec python3 web/server.py --host 127.0.0.1 --port "$PORT"

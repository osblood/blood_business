#!/usr/bin/env bash
# target/blood_business as a real service: hero_proc runs it, hero_router says who calls. About 20 seconds.
set -euo pipefail
cd "$(dirname "$0")/.."
[ -x target/blood_business ] || { echo "first: make build"; exit 1; }
exec python3 integration_test/run.py

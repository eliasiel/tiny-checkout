#!/usr/bin/env bash
set -e
sleep 5
TOY_PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$TOY_PROJECT_ROOT"
source "$TOY_PROJECT_ROOT/scripts/set_env.sh"
exec python -m toysupermarket

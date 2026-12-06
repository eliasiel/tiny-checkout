#!/usr/bin/env bash
set -e
TOY_PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$TOY_PROJECT_ROOT"
xset -dpms
xset s off
xset s noblank
source "$TOY_PROJECT_ROOT/scripts/set_env.sh"
exec python -m toysupermarket.gui_runner

#!/usr/bin/env bash
# Source this file to activate the project's Pi virtual environment.
TOY_PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$TOY_PROJECT_ROOT/venv/bin/activate"

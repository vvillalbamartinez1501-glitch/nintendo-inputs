#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd -- "$project_dir"
python_bin="$project_dir/.venv/bin/python"

if [[ ! -x "$python_bin" ]]; then
    echo "Falta el entorno virtual. Ejecuta ./setup.sh primero." >&2
    exit 1
fi

for arg in "$@"; do
    if [[ "$arg" == --dry-run || "$arg" == --help || "$arg" == -h ]]; then
        exec "$python_bin" -m switch_controller "$@"
    fi
done

if (( EUID != 0 )); then
    exec sudo -- "$python_bin" -m switch_controller "$@"
fi
exec "$python_bin" -m switch_controller "$@"

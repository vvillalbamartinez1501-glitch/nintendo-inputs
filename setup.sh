#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != Linux ]] || ! command -v apt-get >/dev/null; then
    echo "Ejecuta este instalador en Linux Mint o en Linux con APT." >&2
    exit 1
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

apt_command=(apt-get)
if (( EUID != 0 )); then
    apt_command=(sudo apt-get)
fi
"${apt_command[@]}" update
"${apt_command[@]}" install -y bluez python3 python3-venv python3-dbus libhidapi-hidraw0 git

/usr/bin/python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else "Se requiere Python 3.10 o posterior.")'
/usr/bin/python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c 'import dbus; from joycontrol.server import create_hid_server'

echo "Instalación completa. Ejecuta ./run.sh para emparejar."

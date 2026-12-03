#!/bin/bash
# Prepara el entorno en la VM: venv + dependencias y comprueba que todo compila
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install flet==1.0.5 flet-cli==1.0.5 flet-desktop==1.0.5 flet-web==1.0.5 httpx
.venv/bin/python -m py_compile src/main.py ejercicios/paso11a_async_consola.py && echo "OK: el código compila"
echo "Listo. Activa el entorno con: source .venv/bin/activate"

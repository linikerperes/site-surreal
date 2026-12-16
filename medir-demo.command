#!/bin/bash
set -eu
cd "$(dirname "$0")"
raiz="$PWD"
if [ -d "$raiz/skills/site-surreal" ]; then
  skill="$raiz/skills/site-surreal"
else
  skill="$raiz/.agents/skills/site-surreal"
fi
pasta="$HOME/Library/Caches/Site-Surreal/Lighthouse"
mkdir -p "$pasta"
cd "$pasta"
if [ ! -f node_modules/lighthouse/package.json ]; then
  npm install --no-audit --no-fund --save-exact lighthouse@13
fi
python3 -B - "$raiz/demos" "$skill" "$HOME/Documents/Site-Surreal-Relatorios" <<'PY'
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from threading import Thread

sys.path.insert(0, sys.argv[2])
from medir import medir

handler = partial(SimpleHTTPRequestHandler, directory=sys.argv[1])
with ThreadingHTTPServer(("127.0.0.1",0), handler) as servidor:
    Thread(target=servidor.serve_forever, daemon=True).start()
    try:
        dados = medir(f"http://127.0.0.1:{servidor.server_port}/", Path(sys.argv[3]))
    finally:
        servidor.shutdown()
for perfil, ficha in dados["resultados"].items():
    print(perfil, ficha["notas"], ficha["metricas"])
for problema in dados["pendencias"]:
    print(problema)
sys.exit(2 if dados["pendencias"] else 0)
PY

#!/usr/bin/env bash
# Prepara le dipendenze nella cartella dati del plugin. Si può rilanciare: rifà solo ciò che manca o è cambiato.
# Non installa programmi di sistema (ffmpeg, node, browser): li controlla "vs controlla".
set -euo pipefail

req="$VS_ROOT/requirements.txt"
if ! cmp -s "$req" "$VS_DATA/requirements.installate"; then
  [[ -x "$VS_DATA/venv/bin/python" ]] || python3 -m venv "$VS_DATA/venv"
  "$VS_DATA/venv/bin/python" -m pip install -q --disable-pip-version-check -r "$req"
  cp "$req" "$VS_DATA/requirements.installate"
fi
echo "Python: pronto"

# Il motore gira da una copia: serve node_modules accanto ai file, e la cartella del plugin cambia a ogni aggiornamento.
commit="$(awk -F'|' '$1=="explainer-video"{print $3}' "$VS_ROOT/vendor/sources.txt")"
if [[ "$(cat "$VS_ENGINE/.commit" 2>/dev/null || true)" != "$commit" ]]; then
  rm -rf "$VS_ENGINE.nuovo"
  cp -R "$VS_ROOT/vendor/explainer-video" "$VS_ENGINE.nuovo"
  npm ci --prefix "$VS_ENGINE.nuovo" --omit=dev --ignore-scripts --no-audit --no-fund --silent
  echo "$commit" > "$VS_ENGINE.nuovo/.commit"
  rm -rf "$VS_ENGINE"
  mv "$VS_ENGINE.nuovo" "$VS_ENGINE"
fi
echo "Motore video: pronto"

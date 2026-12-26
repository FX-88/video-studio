#!/usr/bin/env bash
# Installa nella cartella dati ciò che serve agli stili facoltativi. Si può rilanciare: rifà solo ciò che manca o è cambiato.
#   vs DATI stili cutout       ritagli animati (meno di 1 MB; serve cairo nel sistema)
#   vs DATI stili cartoon-3d   personaggi di carta in un mondo 3D (circa 370 MB: librerie Remotion e three.js)
set -euo pipefail
case "${1:-}" in
  cutout)
    py="$VS_DATA/venv/bin/python"
    [[ -x "$py" ]] || { echo "Dipendenze mancanti: esegui prima /setup." >&2; exit 3; }
    if ! "$py" -c "import cairo" 2>/dev/null; then
      if ! pkg-config --exists cairo 2>/dev/null; then
        [[ "$(uname)" == Darwin ]] && cmd="brew install cairo pkgconf" || cmd="sudo apt install libcairo2-dev pkg-config python3-dev gcc"
        echo "ERRORE: manca cairo, il programma che disegna. Va installato dall'utente: $cmd" >&2; exit 1
      fi
      "$py" -m pip install -q --disable-pip-version-check pycairo==1.29.2
    fi
    echo "Motore cutout: pronto" ;;
  cartoon-3d)
    d="$VS_DATA/cartoon-3d"; v="$VS_ROOT/modelli/cartoon-3d"
    if ! cmp -s "$v/package-lock.json" "$d/installate.json"; then
      mkdir -p "$d"
      cp "$v/package.json" "$v/package-lock.json" "$d/"
      npm ci --prefix "$d" --ignore-scripts --no-audit --no-fund --silent
      cp "$v/package-lock.json" "$d/installate.json"
    fi
    echo "Motore cartoon-3d: pronto in $d" ;;
  *) sed -n '3,4p' "$0" >&2; exit 2 ;;
esac

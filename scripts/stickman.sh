#!/usr/bin/env bash
# Installa nella cartella dati ciò che serve ai video stickman. Si può rilanciare: rifà solo ciò che manca o è cambiato.
#   vs DATI stickman cartoon    librerie Remotion per lo stile cartoon (circa 310 MB)
#   vs DATI stickman completa   skill directing-stickman-videos intera, con i suoi 20 stili (circa 900 MB)
# Lo stile lavagna non richiede nulla.
set -euo pipefail
case "${1:-}" in
  cartoon)
    d="$VS_DATA/stickman-shorts"; v="$VS_ROOT/vendor/stickman-shorts"
    if ! cmp -s "$v/package-lock.json" "$d/installate.json"; then
      mkdir -p "$d"
      cp "$v/package.json" "$v/package-lock.json" "$d/"
      npm ci --prefix "$d" --ignore-scripts --no-audit --no-fund --silent
      cp "$v/package-lock.json" "$d/installate.json"
    fi
    echo "Motore cartoon: pronto in $d" ;;
  completa)
    IFS='|' read -r _ repo commit _ < <(grep '^stickman-director|' "$VS_ROOT/vendor/sources.txt")
    d="$VS_DATA/stickman-director"
    if [[ "$(cat "$d/.commit" 2>/dev/null || true)" != "$commit" ]]; then
      echo "Scarico circa 800 MB da github.com/$repo..."
      rm -rf "$d.nuovo"; git init -q "$d.nuovo"
      git -C "$d.nuovo" remote add origin "https://github.com/$repo"
      git -C "$d.nuovo" sparse-checkout set --no-cone /LICENSE /skills/directing-stickman-videos/
      git -C "$d.nuovo" fetch -q --depth 1 --filter=blob:none origin "$commit"
      git -C "$d.nuovo" checkout -q FETCH_HEAD
      rm -rf "$d.nuovo/.git"  # dimezza lo spazio occupato
      npm ci --prefix "$d.nuovo/skills/directing-stickman-videos" --ignore-scripts --no-audit --no-fund --silent
      echo "$commit" > "$d.nuovo/.commit"
      rm -rf "$d"; mv "$d.nuovo" "$d"
    fi
    echo "Skill completa: pronta in $d/skills/directing-stickman-videos" ;;
  *) sed -n '3,5p' "$0" >&2; exit 2 ;;
esac

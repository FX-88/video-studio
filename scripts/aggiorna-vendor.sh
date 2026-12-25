#!/usr/bin/env bash
# Riscarica in vendor/ i file elencati in vendor/sources.txt, al commit indicato.
# Uso: scripts/aggiorna-vendor.sh [nome]   (senza nome: tutte)
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

scarica() {
  local nome="$1" repo="$2" commit="$3" percorsi="$4" d="$tmp/$1"
  git init -q "$d"
  git -C "$d" remote add origin "https://github.com/$repo"
  git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$commit"
  mkdir "$tmp/$nome-out"
  # shellcheck disable=SC2086  # i percorsi sono separati da spazi
  git -C "$d" --work-tree="$tmp/$nome-out" checkout -q "$commit" -- $percorsi
  rm -rf "${root:?}/vendor/$nome"
  mv "$tmp/$nome-out" "$root/vendor/$nome"
  echo "$nome @ ${commit:0:12}"
}

pids=()
while IFS='|' read -r nome repo commit percorsi; do
  [[ -z "$nome" || "$nome" == \#* ]] && continue
  [[ $# -gt 0 && "$1" != "$nome" ]] && continue
  scarica "$nome" "$repo" "$commit" "$percorsi" & pids+=($!)
done < "$root/vendor/sources.txt"
[[ ${#pids[@]} -gt 0 ]] || { echo "Nessuna repo con nome '${1:-}'" >&2; exit 1; }
for p in "${pids[@]}"; do wait "$p"; done

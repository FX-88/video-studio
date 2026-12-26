#!/usr/bin/env python3
"""Legge e scrive profile.md nella cartella dati del plugin.

  vs DATI profilo mostra              stampa il profilo in JSON
  vs DATI profilo confronta < x.json  differenze tra x.json e il profilo salvato, senza scrivere
  vs DATI profilo salva < x.json      unisce x.json al profilo, applica i valori predefiniti e salva
"""
import json
import os
import re
import sys
from pathlib import Path

import lingue

OBBLIGATORI = ("nicchia", "pubblico")
PREDEFINITI = {
    "nicchia": "", "pubblico": "",
    "tono": "diretto e curioso",
    "obiettivo": "crescita",
    "iscritti": "meno di 1.000",
    "lingua": lingue.LINGUE[lingue.PREDEFINITA][0],
    "voce": lingue.LINGUE[lingue.PREDEFINITA][2],
    "formato": "9:16",
    "durata_9x16": "60 secondi",
    "durata_16x9": "5 minuti",
    "canva": "no",
    "edits": "no",
    "colori": "nessuno", "font": "nessuno", "logo": "nessuno", "brand_kit": "nessuno",
    "argomenti_da_evitare": "nessuno",
    "foglio_idee": "nessuno",
    "cartella_drive": "solo copia locale",
    "servizi_a_pagamento": "nessuno",
    "documento": "nessuno",
}
SCELTE = {"canva": {"si", "no"}, "edits": {"si", "no"}, "formato": {"9:16", "16:9", "entrambi"}}
SEGRETO = re.compile(r"(sk-[\w-]{16,}|AIza[\w-]{20,}|gh[pousr]_\w{20,}|apify_api_\w+|-----BEGIN|(password|token|api[ _-]?key|segreto)\s*[:=]\s*\S+)", re.I)
RIGA = re.compile(r"^- (\w+): (.*)$")


def percorso() -> Path:
    return Path(os.environ["VS_DATA"]) / "profile.md"


def leggi() -> dict:
    p = percorso()
    if not p.exists():
        return {}
    return {m[1]: m[2].strip() for m in map(RIGA.match, p.read_text(encoding="utf-8").splitlines()) if m}


def valida(dati: dict) -> dict:
    if not isinstance(dati, dict):
        raise ValueError("Serve un oggetto JSON")
    ignoti = sorted(set(dati) - set(PREDEFINITI))
    if ignoti:
        raise ValueError(f"Campi sconosciuti: {', '.join(ignoti)}. Ammessi: {', '.join(PREDEFINITI)}")
    puliti = {}
    for k, v in dati.items():
        v = " ".join(str(v).split())  # una riga per campo: un "a capo" non può creare altri campi
        if not v:
            continue
        if SEGRETO.search(v):
            raise ValueError(f"'{k}' sembra contenere una password o una chiave: non va salvata nel profilo")
        if k in SCELTE:
            v = v.lower().replace("ì", "i")
            if v not in SCELTE[k]:
                raise ValueError(f"'{k}' può valere: {', '.join(sorted(SCELTE[k]))}")
        if k == "lingua":
            v = lingue.LINGUE[lingue.codice(v)][0]
        puliti[k] = v
    return puliti


def confronta(nuovi: dict) -> dict:
    vecchi = leggi()
    return {k: {"prima": vecchi.get(k), "dopo": v} for k, v in valida(nuovi).items() if vecchi.get(k) != v}


def salva(nuovi: dict) -> dict:
    vecchi, puliti = leggi(), valida(nuovi)
    dati = {**vecchi, **puliti}
    if "lingua" in puliti and "voce" not in puliti and puliti["lingua"] != vecchi.get("lingua", PREDEFINITI["lingua"]):
        dati["voce"] = lingue.LINGUE[lingue.codice(puliti["lingua"])][2]  # la voce vecchia parla un'altra lingua
    mancanti = [k for k in OBBLIGATORI if not dati.get(k)]
    if mancanti:
        raise ValueError(f"Mancano dati obbligatori: {', '.join(mancanti)}")
    predefiniti = [k for k in PREDEFINITI if k not in dati]
    completo = {k: dati.get(k, v) for k, v in PREDEFINITI.items()}
    p = percorso()
    tmp = p.with_suffix(".tmp")
    tmp.write_text("# Profilo video-studio\n\nScritto da /setup. Non inserire password o chiavi.\n\n"
                   + "".join(f"- {k}: {v}\n" for k, v in completo.items()), encoding="utf-8")
    tmp.replace(p)
    return {"salvato": str(p), "profilo": completo, "valori_predefiniti_usati": predefiniti}


def main():
    azione = sys.argv[1] if len(sys.argv) > 1 else "mostra"
    try:
        if azione == "mostra":
            d = leggi()
            r = {"esiste": bool(d), "profilo": d, "mancano": [k for k in OBBLIGATORI if not d.get(k)]}
        elif azione in ("salva", "confronta"):
            r = {"salva": salva, "confronta": confronta}[azione](json.load(sys.stdin))
        else:
            raise ValueError(f"Azione sconosciuta: {azione}")
    except ValueError as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

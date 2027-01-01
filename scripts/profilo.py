#!/usr/bin/env python3
"""Legge e scrive profile.md nella cartella dati del plugin.

  vs DATI profilo mostra              stampa il profilo in JSON
  vs DATI profilo confronta < x.json  differenze tra x.json e il profilo salvato, senza scrivere
  vs DATI profilo salva < x.json      unisce x.json al profilo, applica i valori predefiniti e salva
  vs DATI profilo azzera [--confirm]  riparte da zero: profilo, argomenti usati e accesso a YouTube. Senza --confirm mostra soltanto
"""
import datetime
import json
import os
import re
import sys
from pathlib import Path

import lingue
from comune import coda, leggi_json
from consegna import cartella_nuova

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
    "hd_assets": "no",
    "colori": "nessuno", "font": "nessuno", "logo": "nessuno", "brand_kit": "nessuno",
    "argomenti_da_evitare": "nessuno",
    "foglio_idee": "nessuno",
    "cartella_drive": "solo copia locale",
    "servizi_a_pagamento": "nessuno",
    "documento": "nessuno",
}
# Gli altri si cambiano anche con un comando o ascoltando le voci: lì una casella vuota nel documento è normale.
SVUOTABILI = ("tono", "obiettivo", "iscritti", "formato", "durata_9x16", "durata_16x9", "colori", "font", "logo", "brand_kit", "argomenti_da_evitare", "cartella_drive", "servizi_a_pagamento")
SCELTE = {"canva": {"si", "no"}, "edits": {"si", "no"}, "hd_assets": {"si", "no"}, "formato": {"9:16", "16:9", "entrambi"}}
SEGRETO = re.compile(r"(sk-[\w-]{16,}|AIza[\w-]{20,}|gh[pousr]_\w{20,}|apify_api_\w+|-----BEGIN|(password|token|api[ _-]?key|segreto)\s*[:=]\s*\S+)", re.I)
VOCE = re.compile(r"[a-z]{2,3}-[A-Z]{2}-\w+Neural")
DURATA = re.compile(r"\d+([.,]\d+)?\s*(s|sec|secondi|secondo|seconds?|m|min|minuti|minuto|minutes?)\b", re.I)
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
    puliti, errori = {}, []  # tutti gli errori insieme: chi compila un documento li corregge in una volta sola
    for k, v in dati.items():
        v = " ".join(str(v).split())  # una riga per campo: un "a capo" non può creare altri campi
        if not v:
            continue
        if SEGRETO.search(v):
            errori.append(f"'{k}' sembra contenere una password o una chiave: non va salvata nel profilo")
        elif k in SCELTE and (v := v.lower().replace("ì", "i")) not in SCELTE[k]:
            errori.append(f"'{k}' può valere: {', '.join(sorted(SCELTE[k]))}")
        elif k.startswith("durata_") and not DURATA.search(v):
            errori.append(f"'{k}' è \"{v}\": serve un numero con l'unità, ad esempio \"45 secondi\" o \"5 minuti\"")
        elif k == "voce" and not VOCE.fullmatch(v):
            errori.append(f"'voce' è \"{v}\": serve il nome completo, ad esempio {lingue.LINGUE['en'][2]}. L'elenco: vs DATI voce --list --lang en")
        elif k == "lingua":
            try:
                v = lingue.LINGUE[lingue.codice(v)][0]
            except ValueError as e:
                errori.append(str(e))
        puliti[k] = v
    if errori:
        raise ValueError("; ".join(errori))
    return puliti


def confronta(nuovi: dict) -> dict:
    """Un campo vuoto non cambia nulla da solo: se il profilo ha un valore scelto, esce con "vuoto" e decide l'utente."""
    vecchi = leggi()
    diversi = {k: {"prima": vecchi.get(k), "dopo": v} for k, v in valida(nuovi).items() if vecchi.get(k) != v}
    return diversi | {k: {"prima": vecchi[k], "dopo": PREDEFINITI[k], "vuoto": True} for k in SVUOTABILI
                      if k in nuovi and not str(nuovi[k]).strip() and vecchi.get(k, PREDEFINITI[k]) != PREDEFINITI[k]}


def salva(nuovi: dict) -> dict:
    vecchi, puliti = leggi(), valida(nuovi)
    dati = {**vecchi, **puliti}
    if "lingua" in puliti and "voce" not in puliti and puliti["lingua"] != vecchi.get("lingua", PREDEFINITI["lingua"]):
        dati["voce"] = lingue.LINGUE[lingue.codice(puliti["lingua"])][2]  # la voce vecchia parla un'altra lingua
    lingua, voce = dati.get("lingua", PREDEFINITI["lingua"]), dati.get("voce", "")
    if "voce" in puliti and "Multilingual" not in voce and not voce.startswith(lingue.codice(lingua) + "-"):
        raise ValueError(f"la voce {voce} non parla {lingua}: cambia la voce o la lingua")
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


def azzera(conferma: bool) -> dict:
    """Mette da parte profilo, argomenti e commenti, ed elimina gli accessi al canale. Non tocca video, client.json, voci, musica e librerie."""
    dati = percorso().parent
    with coda("topics"):
        argomenti, accessi, vecchi = dati / "topics.json", sorted((dati / "google").glob("token-*.json")), leggi()
        da_parte = [f for f in (percorso(), argomenti, dati / "channel-lessons.md", dati / "comments") if f.exists()]
        r = {"nicchia": vecchi.get("nicchia"), "argomenti_usati": len(leggi_json(argomenti)) if argomenti.exists() else 0,
             "scollega": [k for k in ("documento", "foglio_idee") if vecchi.get(k, "nessuno") != "nessuno"] + (["youtube"] if accessi else []),
             "da_parte": [f.name for f in da_parte]}
        if not conferma:
            return {"NON AZZERATO": "manca --confirm. Mostra questo elenco all'utente e aspetta il suo ok.", **r}
        if da_parte:
            copia = cartella_nuova(dati / "reset-backup", datetime.date.today().isoformat())
            for f in da_parte:
                f.rename(copia / f.name)
            r["copia"] = str(copia)
        for f in accessi:
            f.unlink()
    return {"azzerato": True, **r}


def main():
    azione = sys.argv[1] if len(sys.argv) > 1 else "mostra"
    try:
        if azione == "mostra":
            d = leggi()
            r = {"esiste": bool(d), "profilo": d, "mancano": [k for k in OBBLIGATORI if not d.get(k)]}
        elif azione in ("salva", "confronta"):
            r = {"salva": salva, "confronta": confronta}[azione](json.load(sys.stdin))
        elif azione == "azzera":
            r = azzera("--confirm" in sys.argv[2:])
        else:
            raise ValueError(f"Azione sconosciuta: {azione}")
    except ValueError as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

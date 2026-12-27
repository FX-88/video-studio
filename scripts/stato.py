#!/usr/bin/env python3
"""Stato di un lavoro di /full-generation: fasi, tentativi, ripresa, registro.

  vs DATI stato nuovo "argomento" [--format 9:16] [--duration 60] [--options "auto economy"] [--in lavori]
  vs DATI stato fase CARTELLA NOME inizia|finita|fallita [--note "..."]
  vs DATI stato riprendi [CARTELLA] [--in lavori]     prima fase da fare dell'ultimo lavoro incompleto
  vs DATI stato log CARTELLA "scelta fatta e perché"
  vs DATI stato argomenti                             argomenti già usati
"""
import argparse
import datetime
import json
import os
from pathlib import Path

from comune import esci, leggi_json, scrivi_json, sotto
from consegna import cartella_nuova, slug

FASI = ["argomento", "script", "voce", "video", "copertina_seo", "consegna"]
TENTATIVI = 2


def adesso() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def registro() -> Path:
    return Path(os.environ["VS_DATA"]) / "topics.json"


def salva(cartella: Path, s: dict):
    tmp = cartella / "state.tmp"
    scrivi_json(tmp, s)
    tmp.replace(cartella / "state.json")  # mai uno stato scritto a metà


def annota(cartella: Path, testo: str):
    with open(cartella / "log.md", "a", encoding="utf-8") as f:
        f.write(f"- {adesso()[11:16]} {' '.join(testo.split())}\n")


def nuovo(argomento: str, formato: str, durata: float, opzioni: str, base: Path) -> Path:
    c = cartella_nuova(base.resolve(), f"{datetime.date.today().isoformat()}-{slug(argomento)}")
    salva(c, {"argomento": argomento, "formato": formato, "durata": durata, "opzioni": opzioni.split(), "creato": adesso(),
              "fasi": {f: {"stato": "da fare", "tentativi": 0} for f in FASI}})
    (c / "log.md").write_text(f"# {argomento}\n\n", encoding="utf-8")
    usati = leggi_json(registro()) if registro().exists() else []
    scrivi_json(registro(), usati + [{"data": datetime.date.today().isoformat(), "argomento": argomento, "cartella": str(c)}])
    return c


def fase(cartella: Path, nome: str, azione: str, nota: str) -> dict:
    s = leggi_json(cartella / "state.json")
    if nome not in FASI:
        esci(f"fase sconosciuta: {nome}. Ammesse: {', '.join(FASI)}")
    f = s["fasi"][nome]
    prima = FASI[:FASI.index(nome)]
    if azione == "inizia":
        mancano = [p for p in prima if s["fasi"][p]["stato"] != "finita"]
        if mancano:
            esci(f"prima di {nome} va completata: {', '.join(mancano)}")
        if f["tentativi"] >= TENTATIVI and f["stato"] != "finita":
            esci(f"{nome}: già {TENTATIVI} tentativi. Fermati e spiega il problema all'utente.")
        f.update(stato="in corso", tentativi=f["tentativi"] + 1, inizio=adesso())
    elif f["stato"] != "in corso":
        esci(f"{nome} non è in corso")
    else:
        f.update(stato=azione, fine=adesso(), minuti=round((datetime.datetime.now() - datetime.datetime.fromisoformat(f["inizio"])).total_seconds() / 60, 1))
    if nota:
        f["nota"] = nota
        annota(cartella, f"{nome}: {nota}")
    salva(cartella, s)
    return {nome: f}


def riprendi(cartella: Path | None, base: Path) -> dict:
    if cartella is None:
        tutti = sorted(base.resolve().glob("*/state.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        incompleti = [p for p in tutti if any(f["stato"] != "finita" for f in leggi_json(p)["fasi"].values())]
        if not incompleti:
            esci(f"nessun lavoro da riprendere in {base}")
        cartella = incompleti[0].parent
    s = leggi_json(cartella / "state.json")
    prossima = next((f for f in FASI if s["fasi"][f]["stato"] != "finita"), None)
    if prossima and s["fasi"][prossima]["stato"] == "in corso":  # interrotta a metà: non è un tentativo fallito
        s["fasi"][prossima].update(stato="da fare", tentativi=max(0, s["fasi"][prossima]["tentativi"] - 1))
        salva(cartella, s)
    return {"cartella": str(cartella), "argomento": s["argomento"], "formato": s["formato"], "durata": s["durata"], "opzioni": s["opzioni"],
            "finite": [f for f in FASI if s["fasi"][f]["stato"] == "finita"], "prossima": prossima}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("nuovo"); x.add_argument("argomento"); x.add_argument("--format", dest="formato", choices=["9:16", "16:9", "both"], default="9:16"); x.add_argument("--duration", dest="durata", type=float, default=60); x.add_argument("--options", dest="opzioni", default=""); x.add_argument("--in", dest="base", type=Path, default=sotto(Path("."), "video-projects"))
    x = s.add_parser("fase"); x.add_argument("cartella", type=Path); x.add_argument("nome"); x.add_argument("azione", choices=["inizia", "finita", "fallita"]); x.add_argument("--note", dest="nota", default="")
    x = s.add_parser("riprendi"); x.add_argument("cartella", type=Path, nargs="?"); x.add_argument("--in", dest="base", type=Path, default=sotto(Path("."), "video-projects"))
    x = s.add_parser("log"); x.add_argument("cartella", type=Path); x.add_argument("testo")
    s.add_parser("argomenti")
    a = p.parse_args()
    if a.cmd == "nuovo":
        r = {"cartella": str(nuovo(a.argomento, a.formato, a.durata, a.opzioni, a.base))}
    elif a.cmd == "fase":
        r = fase(a.cartella, a.nome, a.azione, a.nota)
    elif a.cmd == "riprendi":
        r = riprendi(a.cartella, a.base)
    elif a.cmd == "log":
        annota(a.cartella, a.testo)
        r = {"ok": True}
    else:
        r = leggi_json(registro()) if registro().exists() else []
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Raccoglie i file finali in AAAA-MM-GG/titolo-breve/, in locale e, se possibile, su Google Drive. Non sovrascrive mai.

  vs DATI consegna LAVORO [LAVORO-ALTRO-FORMATO] --title "Titolo breve" [--in CARTELLA] [--drive CARTELLA]

Google Drive: usa la cartella dell'app Google Drive per Mac, se installata. --drive indica una sottocartella o un percorso completo.
"""
import argparse
import datetime
import json
import platform
import re
import shutil
import unicodedata
from pathlib import Path

from comune import esci, leggi_json

FISSI = ["copertina-prompt.txt", "copertina-riferimento.png", "seo.txt"]


def slug(t: str) -> str:
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:50].strip("-") or "video"


def cartella_nuova(base: Path, nome: str) -> Path:
    for i in range(1, 100):
        d = base / (nome if i == 1 else f"{nome}-{i}")
        try:
            d.mkdir(parents=True, exist_ok=False)
            return d
        except FileExistsError:
            continue
    esci(f"troppe cartelle con lo stesso nome in {base}")


def radice_drive() -> Path | None:
    for conto in sorted((Path.home() / "Library/CloudStorage").glob("GoogleDrive-*")):
        for nome in ("Il mio Drive", "My Drive"):
            if (conto / nome).is_dir():
                return conto / nome
    return None


def copia(file: dict, d: Path) -> list:
    for nome, f in file.items():
        shutil.copy2(f, d / nome)
    return [n for n, f in file.items() if not (d / n).exists() or (d / n).stat().st_size != f.stat().st_size]


def raccogli(lavori: list) -> dict:
    file = {}
    for l in lavori:
        nome = f"video-{leggi_json(l / 'style.json')['formato'].replace(':', 'x')}.mp4"
        if nome in file:
            esci("i due lavori hanno lo stesso formato")
        file[nome] = l / nome
        for c in l.glob("copertina-*x*.png"):  # copertine di Canva, se ci sono
            file[c.name] = c
    file.update({n: lavori[0] / n for n in FISSI})
    mancano = [str(f) for f in file.values() if not f.exists()]
    if mancano:
        esci("mancano file da consegnare: " + ", ".join(mancano))
    return file


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lavori", nargs="+", type=Path)
    p.add_argument("--title", dest="titolo", required=True)
    p.add_argument("--in", dest="base", type=Path)
    p.add_argument("--drive")
    a = p.parse_args()
    file = raccogli([l.resolve() for l in a.lavori])
    base = a.base or Path.home() / ("Movies" if platform.system() == "Darwin" else "Videos") / "video-studio/consegne"
    giorno, nome = datetime.date.today().isoformat(), slug(a.titolo)
    locale = cartella_nuova(base.resolve() / giorno, nome)
    rotti = copia(file, locale)
    r = {"locale": str(locale), "file": sorted(file), "copia_locale_ok": not rotti, "drive": None}
    radice = Path(a.drive) if a.drive and Path(a.drive).is_absolute() else radice_drive()
    if radice is None or not radice.is_dir():
        r["nota_drive"] = "Google Drive per Mac non trovato: i file restano nella copia locale."
    else:
        dest = radice if a.drive and Path(a.drive).is_absolute() else radice / (a.drive or "video-studio")
        try:
            d = cartella_nuova(dest / giorno, nome)
            rotti = copia(file, d)
            r["drive"] = str(d)
            r["nota_drive"] = f"file incompleti: {rotti}" if rotti else "File copiati nella cartella sincronizzata: il caricamento online lo completa l'app."
        except OSError as e:
            r["nota_drive"] = f"copia su Drive non riuscita ({e}): usa la copia locale."
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

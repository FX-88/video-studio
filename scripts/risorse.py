#!/usr/bin/env python3
"""Risorse in più per lo stile cartoon-3d: materiali, modelli e luci di Poly Haven (CC0), immagini di pubblico dominio da Wikimedia Commons.

  vs DATI risorse stato                               che cosa è installato
  vs DATI risorse peso                                quanto pesa ciò che manca, senza scaricarlo
  vs DATI risorse installa [--only id,id]             scarica la selezione di modelli/cartoon-3d/selezione.json
  vs DATI risorse cerca "parole in inglese"           immagini libere, con autore e licenza
  vs DATI risorse immagine LAVORO nome "File:..."     la salva in scene/images/nome.jpg e scrive la fonte in credits.md

Si accendono con /setup --hd-assets on. Le immagini si accettano solo di pubblico dominio o CC0.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

import profilo
from comune import esci, leggi_json, scrivi_json

COMMONS = "https://commons.wikimedia.org/w/api.php"
LIBERE = re.compile(r"public domain|cc0|pdm", re.I)


def apri(url: str) -> bytes:
    for attesa in (3, 10, 25, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=60) as r:
                return r.read()
        except OSError as e:  # comprende HTTPError: 429 e 5xx passano da soli, gli altri no
            if attesa is None or getattr(e, "code", 500) not in (429, 500, 502, 503, 504):
                esci(f"{urllib.parse.urlsplit(url).netloc} non risponde ({e})")
            time.sleep(attesa)


def base() -> Path:
    return Path(os.environ["VS_DATA"]) / "hd-assets"


def selezione() -> dict:
    return leggi_json(Path(os.environ["VS_ROOT"]) / "modelli/cartoon-3d/selezione.json")


def file_di(tipo: str, ident: str) -> dict:
    """Percorso locale -> {url, md5, size} dei file di una risorsa, a 1k."""
    d = json.loads(apri(f"https://api.polyhaven.com/files/{ident}"))
    if tipo == "luci":
        return {"luce.hdr": d["hdri"]["1k"]["hdr"]}
    if tipo == "superfici":
        return {f"{n}.jpg": d[k]["1k"]["jpg"] for n, k in (("colore", "Diffuse"), ("rilievo", "nor_gl"), ("ruvido", "Rough")) if k in d}
    g = d["gltf"]["1k"]["gltf"]
    return {"modello.gltf": g, **g["include"]}


def voci(solo: str | None = None) -> list:
    s = selezione()
    tutte = [("superfici", i) for i in s["superfici"]] + [("modelli", i) for i in s["modelli"]] + [("luci", i) for i in s["luci"].values()]
    scelte = set(solo.split(",")) if solo else None
    if scelte and (ignote := scelte - {i for _, i in tutte}):
        esci(f"non sono nella selezione: {', '.join(sorted(ignote))}")
    return [v for v in tutte if not scelte or v[1] in scelte]


def scarica(voce: tuple) -> int:
    tipo, ident = voce
    d, tmp, totale = base() / ident, base() / f".{ident}", 0
    if d.exists():
        return 0
    shutil.rmtree(tmp, ignore_errors=True)
    for nome, f in file_di(tipo, ident).items():
        dest = (tmp / nome).resolve()
        if not dest.is_relative_to(tmp.resolve()):
            esci(f"{ident}: percorso non valido, {nome}")
        dati = apri(f["url"])
        if hashlib.md5(dati).hexdigest() != f["md5"]:
            esci(f"{ident}: {nome} è arrivato rovinato, riprova")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(dati)
        totale += len(dati)
    tmp.rename(d)  # mai una risorsa a metà
    return totale


def commons(**k) -> list:
    k = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280, **k}
    for attesa in (3, 8, 15, None):
        r = json.loads(apri(COMMONS + "?" + urllib.parse.urlencode(k)))
        if "error" not in r:
            break
        if attesa is None:
            esci(f"Wikimedia Commons non risponde: {r['error'].get('info', '')} Riprova più tardi, o usa un disegno.")
        time.sleep(attesa)  # la ricerca è spesso sovraccarica per qualche secondo
    pagine = r.get("query", {}).get("pages", {}).values()
    testo = lambda m, c: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(m.get(c, {}).get("value", "")))).strip()
    out = []
    for p in sorted(pagine, key=lambda p: p.get("index", 0)):
        if i := (p.get("imageinfo") or [None])[0]:
            m = i["extmetadata"]
            out.append({"file": p["title"], "misure": f"{i['width']}x{i['height']}", "tipo": i["mime"], "licenza": testo(m, "LicenseShortName"), "autore": testo(m, "Artist")[:120],
                        "descrizione": testo(m, "ImageDescription")[:160], "pagina": i["descriptionurl"], "url": i.get("thumburl") or i["url"]})
    return out


def immagine(lavoro: Path, nome: str, titolo: str) -> dict:
    if not re.fullmatch(r"[a-z0-9-]+", nome):
        esci("il nome dell'immagine può avere solo lettere minuscole, numeri e trattini")
    trovate = commons(titles=titolo)
    if not trovate:
        esci(f"\"{titolo}\" non esiste su Wikimedia Commons")
    i = trovate[0]
    if not LIBERE.search(i["licenza"]):
        esci(f"licenza \"{i['licenza'] or 'non dichiarata'}\": si usano solo immagini di pubblico dominio o CC0")
    dest = lavoro / f"scene/images/{nome}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(apri(i["url"]))).convert("RGB").save(dest, quality=88)  # anche i PNG: un quadro in PNG pesa sei volte tanto
    crediti = lavoro / "credits.md"
    riga = f"- `{nome}.jpg`: {i['file'].removeprefix('File:')}, {i['autore'] or 'unknown author'}, {i['licenza']}, {i['pagina']}\n"
    testo = crediti.read_text(encoding="utf-8") if crediti.exists() else "# Image credits\n\n"
    crediti.write_text(re.sub(rf"^- `{re.escape(nome)}\.jpg`:.*\n", "", testo, flags=re.M) + riga, encoding="utf-8")
    return {**i, "salvata": str(dest)}


def prepara(cartella: Path, progetto: Path):
    """Copia nel progetto Remotion solo le risorse che le scene nominano, e ne scrive l'elenco. Senza --hd-assets l'elenco resta vuoto e valgono le riserve."""
    testo = "\n".join(f.read_text(encoding="utf-8") for f in sorted((cartella / "scene").glob("*.ts*")))
    usata = lambda nome: re.search(rf"[\"'`]{re.escape(nome)}[\"'`]", testo)
    pub, e = progetto / "public/hd", {"superfici": {}, "modelli": {}, "luci": {}, "immagini": {}}
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir(parents=True)
    if profilo.leggi().get("hd_assets") == "si":
        s = selezione()
        for tipo, coppie in (("superfici", [(i, i) for i in s["superfici"]]), ("modelli", [(i, i) for i in s["modelli"]]), ("luci", s["luci"].items())):
            for nome, ident in coppie:
                if usata(nome) and (base() / ident).is_dir():
                    shutil.copytree(base() / ident, pub / ident, dirs_exist_ok=True)
                    e[tipo][nome] = {f.stem: f"hd/{ident}/{f.name}" for f in sorted((base() / ident).glob("*.jpg"))} if tipo == "superfici" else f"hd/{ident}/{'modello.gltf' if tipo == 'modelli' else 'luce.hdr'}"
    for f in sorted((cartella / "scene/images").glob("*.jpg")):
        if "immagine(" in testo:  # tutte: il nome può essere composto nella scena
            shutil.copy(f, pub / f.name)
            e["immagini"][f.stem] = f"hd/{f.name}"
    scrivi_json(progetto / "src/risorse.json", e)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("stato")
    for n in ("peso", "installa"):
        x = s.add_parser(n); x.add_argument("--only", dest="solo")
    x = s.add_parser("cerca"); x.add_argument("parole")
    x = s.add_parser("immagine"); x.add_argument("lavoro", type=Path); x.add_argument("nome"); x.add_argument("file")
    a = p.parse_args()
    if a.cmd == "stato":
        r = {"accese": profilo.leggi().get("hd_assets") == "si", "installate": [i for _, i in voci() if (base() / i).is_dir()], "mancano": [i for _, i in voci() if not (base() / i).is_dir()]}
    elif a.cmd in ("peso", "installa"):
        mancano = [v for v in voci(a.solo) if not (base() / v[1]).is_dir()]
        with ThreadPoolExecutor(4) as ex:
            byte = list(ex.map(scarica if a.cmd == "installa" else lambda v: sum(f["size"] for f in file_di(*v).values()), mancano))
        r = {"risorse": {v[1]: round(b / 1e6, 1) for v, b in zip(mancano, byte)}, "MB": round(sum(byte) / 1e6, 1)}
    elif a.cmd == "cerca":
        r = commons(generator="search", gsrnamespace=6, gsrlimit=8, gsrsearch=f"filetype:bitmap haslicense:unrestricted {a.parole}")
    else:
        r = immagine(a.lavoro.resolve(), a.nome, a.file)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

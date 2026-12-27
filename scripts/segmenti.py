#!/usr/bin/env python3
"""Divide la voce in segmenti di 10-20 secondi, solo a fine frase, su fotogrammi interi a 30 fps.

  vs DATI segmenti CARTELLA [--format 9:16|16:9] [--whole] [--engine whiteboard|cartoon|cutout|cartoon-3d]
  vs DATI segmenti CARTELLA --parts 3     video lungo: crea parte-1/, parte-2/, parte-3/, una per agente
  vs DATI segmenti CARTELLA --merge       riporta nella cartella principale scene, effetti e segmenti delle parti

--whole: un solo pezzo. --engine: chi disegna le scene, se non è explainer-video.

Legge captions.json. Scrive segments.json (descrizione, immagini ed effetti li completa l'agente)
e, se non esiste, un style.json di partenza. Rilanciandolo, i segmenti rimasti uguali conservano i dati già scritti.
"""
import argparse
import shutil
from pathlib import Path

import profilo
from comune import FORMATI, FPS, esci, leggi_json, scrivi_json, sotto
from voce import FINE_FRASE, norm

MINIMO, IDEALE, MASSIMO = 10.0, 15.0, 20.0


def tagli(parole: list, durata: float) -> list:
    """Fotogrammi di confine, 0 e fine compresi. Ogni taglio sta a metà della pausa dopo una frase."""
    totale = round(durata * FPS)
    if durata <= MASSIMO:
        return [0, totale]
    punti = [0]
    for a, b in zip(parole, parole[1:]):
        if FINE_FRASE.search(a["text"]) and b["start"] > a["end"]:
            f = round((a["end"] + b["start"]) / 2 * FPS)
            if a["end"] * FPS <= f <= b["start"] * FPS:  # il fotogramma intero deve cadere dentro la pausa
                punti.append(f)
    punti.append(totale)
    migliori = {0: (0.0, None)}
    for i, fine in enumerate(punti[1:], 1):
        opzioni = []
        for j in range(i):
            s = (fine - punti[j]) / FPS
            if j in migliori and s > 0:
                fuori = max(0.0, MINIMO - s, s - MASSIMO)  # fuori misura solo se non c'è alternativa
                opzioni.append((migliori[j][0] + (s - IDEALE) ** 2 + 1000 * fuori, j))
        if opzioni:
            migliori[i] = min(opzioni)
    catena, i = [], len(punti) - 1
    while i is not None:
        catena.append(punti[i])
        i = migliori[i][1]
    return catena[::-1]


def inizi_parti(seg: list, parole: list, quante: int) -> list:
    """Indice del primo segmento di ogni parte dopo la prima: vicino alla divisione in parti uguali, dove la voce fa la pausa più lunga."""
    totale, scelti = seg[-1]["fine"], []

    def pausa(i):
        prima = max((w["end"] for w in parole if w["start"] < seg[i]["inizio"]), default=0)
        return min((w["start"] for w in parole if w["start"] >= seg[i]["inizio"]), default=totale) - prima

    for k in range(1, quante):
        ideale = totale * k / quante
        liberi = [i for i in range((scelti[-1] if scelti else 0) + 1, len(seg) - (quante - k) + 1)]
        vicini = [i for i in liberi if abs(seg[i]["inizio"] - ideale) <= totale / quante / 4]
        scelti.append(max(vicini, key=pausa) if vicini else min(liberi, key=lambda i: abs(seg[i]["inizio"] - ideale)))
    return scelti


def parti(cartella: Path) -> list:
    return sorted([*cartella.glob("part-*"), *cartella.glob("parte-*")])


def dividi(cartella: Path, quante: int):
    """Una cartella per agente, così nessuno scrive sui file di un altro. drawings.js è comune e non va modificato."""
    seg, disegni = leggi_json(cartella / "segments.json"), sotto(cartella / "scene", "drawings.js")
    if quante < 2 or len(seg) < quante * 2:
        esci(f"{len(seg)} segmenti sono pochi per {quante} parti")
    if not disegni.exists():
        esci("manca scene/drawings.js: prima la scena campione")
    if parti(cartella):
        esci("le parti esistono già: riprendi da quelle")
    tagli_parti = [0, *inizi_parti(seg, leggi_json(cartella / "captions.json")["words"], quante), len(seg)]
    for k, (a, b) in enumerate(zip(tagli_parti, tagli_parti[1:]), 1):
        d = cartella / f"part-{k}"
        (d / "scene").mkdir(parents=True)
        for f in ("captions.json", "style.json", "script.txt"):
            shutil.copy2(cartella / f, d / f)
        shutil.copy2(disegni, d / "scene" / disegni.name)
        for s in seg[a:b]:  # la scena campione, se è di questa parte
            f = cartella / f"scene/seg-{s['numero']:02d}.html"
            if f.exists():
                shutil.copy2(f, d / "scene" / f.name)
        scrivi_json(d / "segments.json", seg[a:b])
        print(f"part-{k}: segmenti {seg[a]['numero']}-{seg[b - 1]['numero']}, {seg[a]['inizio']:.1f}-{seg[b - 1]['fine']:.1f} s")


def riunisci(cartella: Path):
    seg = {s["numero"]: s for s in leggi_json(cartella / "segments.json")}
    cartelle = parti(cartella)
    trovati, problemi = {}, []
    for d in cartelle:
        if sotto(d / "scene", "drawings.js").read_bytes() != sotto(cartella / "scene", "drawings.js").read_bytes():
            problemi.append(f"{d.name}: drawings.js è stato modificato, i disegni nuovi vanno in drawings-{d.name}.js")
        for s in leggi_json(d / "segments.json"):
            nn = f"seg-{s['numero']:02d}"
            trovati[s["numero"]] = (d, s)
            problemi += [f"{d.name}: manca {f.relative_to(d)}" for f in (d / f"scene/{nn}.html", sotto(d, "segments") / f"{nn}.mp4") if not f.exists()]
    problemi += [f"segmento {n}: in nessuna parte" for n in seg if n not in trovati]
    if problemi:
        esci("; ".join(problemi))
    tempi = {}
    for d in cartelle:
        for da, a, quali in ((d / "scene", cartella / "scene", "seg-*.html"), (d / "scene", cartella / "scene", "drawings-*.js"), (d / "scene", cartella / "scene", "disegni-*.js"),
                             (sotto(d, "segments"), sotto(cartella, "segments"), "seg-*.mp4"), (sotto(d, "previews"), sotto(cartella, "previews"), "seg-*.jpg")):
            a.mkdir(exist_ok=True)
            for f in da.glob(quali):
                shutil.copy2(f, a / f.name)
        tempi.update(leggi_json(f) if (f := sotto(d, "render-times.json")).exists() else {})
    scrivi_json(cartella / "segments.json", [trovati[n][1] for n in sorted(seg)])
    scrivi_json(sotto(cartella, "render-times.json"), tempi)
    print(f"{len(seg)} segmenti riuniti da {len(cartelle)} parti: ora unisci")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cartella", type=Path)
    p.add_argument("--format", dest="formato", choices=list(FORMATI), default="9:16")
    p.add_argument("--whole", dest="intero", action="store_true")
    p.add_argument("--engine", dest="motore", choices=["whiteboard", "cartoon", "cutout", "cartoon-3d"])
    p.add_argument("--parts", dest="parti", type=int)
    p.add_argument("--merge", dest="riunisci", action="store_true")
    a = p.parse_args()
    if a.parti or a.riunisci:
        return riunisci(a.cartella) if a.riunisci else dividi(a.cartella, a.parti)
    cap = leggi_json(a.cartella / "captions.json")
    f_seg, f_stile = a.cartella / "segments.json", a.cartella / "style.json"
    if f_stile.exists() and leggi_json(f_stile)["formato"] != a.formato:
        esci(f"style.json è per il formato {leggi_json(f_stile)['formato']}: usa una cartella separata per {a.formato}")
    vecchi = {norm(s["testo"]): s for s in leggi_json(f_seg)} if f_seg.exists() else {}
    confini = [0, round(cap["duration"] * FPS)] if a.intero else tagli(cap["words"], cap["duration"])
    seg = []
    for n, (da, al) in enumerate(zip(confini, confini[1:]), 1):
        testo = " ".join(w["text"] for w in cap["words"] if da / FPS <= w["start"] < al / FPS)
        v = vecchi.get(norm(testo), {})  # la punteggiatura può cambiare senza perdere il lavoro
        seg.append({"numero": n, "tipo": v.get("tipo", "scena"), "inizio": round(da / FPS, 4), "fine": round(al / FPS, 4),
                    "fotogrammi": al - da, "testo": testo, "descrizione": v.get("descrizione", ""), "immagini": v.get("immagini", []),
                    "effetti": v.get("effetti", []), "transizione": "stacco"})
    scrivi_json(f_seg, seg)
    if not f_stile.exists():
        prof = profilo.leggi()
        scrivi_json(f_stile, {"formato": a.formato, "lingua": cap.get("lingua", "it"), "stile": "", "colori": prof.get("colori", "nessuno"), "font": prof.get("font", "nessuno"),
                              "sottotitoli": {"preset": "kinetic_pop"}, "musica": "arpege", "volume_musica_db": 0, "elementi_ricorrenti": [], **({"motore": a.motore, "stile": a.motore if a.motore in ("cutout", "cartoon-3d") else f"stickman-{a.motore}"} if a.motore else {})})
    (a.cartella / "scene").mkdir(exist_ok=True)
    for s in seg:
        d = s["fotogrammi"] / FPS
        nota = "" if len(seg) == 1 or MINIMO <= d <= MASSIMO else "  <- fuori da 10-20 s: nessuna fine frase utile"
        print(f"{s['numero']:>2}  {s['inizio']:7.2f} -> {s['fine']:7.2f}  {d:5.2f} s{nota}")


if __name__ == "__main__":
    main()

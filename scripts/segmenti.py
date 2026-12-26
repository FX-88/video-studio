#!/usr/bin/env python3
"""Divide la voce in segmenti di 10-20 secondi, solo a fine frase, su fotogrammi interi a 30 fps.

  vs DATI segmenti CARTELLA [--format 9:16|16:9] [--whole] [--engine whiteboard|cartoon]

--whole: un solo pezzo. --engine: chi disegna le scene, se non è explainer-video (stili stickman).

Legge captions.json. Scrive segments.json (descrizione, immagini ed effetti li completa l'agente)
e, se non esiste, un style.json di partenza. Rilanciandolo, i segmenti rimasti uguali conservano i dati già scritti.
"""
import argparse
from pathlib import Path

import profilo
from comune import FORMATI, FPS, esci, leggi_json, scrivi_json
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


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cartella", type=Path)
    p.add_argument("--format", dest="formato", choices=list(FORMATI), default="9:16")
    p.add_argument("--whole", dest="intero", action="store_true")
    p.add_argument("--engine", dest="motore", choices=["whiteboard", "cartoon"])
    a = p.parse_args()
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
                              "sottotitoli": {"preset": "kinetic_pop"}, "musica": "arpege", "volume_musica_db": 0, "elementi_ricorrenti": [], **({"motore": a.motore, "stile": f"stickman-{a.motore}"} if a.motore else {})})
    (a.cartella / "scene").mkdir(exist_ok=True)
    for s in seg:
        d = s["fotogrammi"] / FPS
        nota = "" if len(seg) == 1 or MINIMO <= d <= MASSIMO else "  <- fuori da 10-20 s: nessuna fine frase utile"
        print(f"{s['numero']:>2}  {s['inizio']:7.2f} -> {s['fine']:7.2f}  {d:5.2f} s{nota}")


if __name__ == "__main__":
    main()

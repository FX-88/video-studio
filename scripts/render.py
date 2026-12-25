#!/usr/bin/env python3
"""Controlla e renderizza le scene di un lavoro, un segmento alla volta.

  vs DATI render CARTELLA prova  [--solo 1,3]   readcheck + foglio di fotogrammi per ogni segmento
  vs DATI render CARTELLA finale [--solo 1,3]   render 1080p a 30 fps, senza audio

Ogni scena è scene/seg-NN.html. Prima di ogni passaggio aggiorna base.js, dettagli.js, tred.js e dati.js in scene/ (stile, tempi e sottotitoli locali).
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

from comune import FORMATI, FPS, coda, esci, esegui, leggi_json, motore, probe, scrivi_json


def locali(voci: list, da: float, al: float) -> list:
    """Voci che iniziano nel segmento, con i tempi riportati a zero e chiusi dentro il segmento."""
    out = []
    for v in voci:
        if da <= v["start"] < al:
            n = {**v, "start": round(v["start"] - da, 3), "end": round(min(v["end"], al) - da, 3)}
            if "words" in v:
                n["words"] = locali(v["words"], da, al)
            out.append(n)
    return out


def scrivi_dati(cartella: Path, seg: list, stile: dict):
    for f in ("base.js", "dettagli.js", "tred.js"):
        shutil.copy(Path(os.environ["VS_ROOT"]) / "modelli" / f, cartella / "scene" / f)
    cap = leggi_json(cartella / "captions.json")
    dati = [{"numero": s["numero"], "durata": s["fotogrammi"] / FPS, "effetti": s["effetti"],
             "parole": locali(cap["words"], s["inizio"], s["fine"]),
             "sottotitoli": locali(cap["cues"], s["inizio"], s["fine"])} for s in seg]
    (cartella / "scene/dati.js").write_text(
        "// Generato da render.py: non modificare.\n"
        f"export const STILE = {json.dumps(stile, ensure_ascii=False)};\n"
        f"export const SEGMENTI = {json.dumps(dati, ensure_ascii=False)};\n", encoding="utf-8")


def prova(cartella: Path, s: dict, formato: str) -> tuple:
    n, scena = s["numero"], cartella / f"scene/seg-{s['numero']:02d}.html"
    durata = s["fotogrammi"] / FPS
    rc = subprocess.run(["node", str(motore() / "core/render/readcheck.mjs"), str(scena), "--aspect", formato], capture_output=True, text=True)
    try:
        problemi = json.loads(rc.stdout)["aspects"][formato]["issues"]
    except (json.JSONDecodeError, KeyError):
        problemi = [rc.stderr.strip()[-600:] or "readcheck non ha risposto"]
    # Primo e ultimo fotogramma compresi: servono a controllare le giunture.
    q = max(6, round(durata / 1.5))
    tempi = [round(i * (durata - 1 / FPS) / (q - 1), 3) for i in range(q)]
    foglio = cartella / f"provini/seg-{n:02d}.jpg"
    foglio.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run(["node", str(Path(os.environ["VS_ROOT"]) / "scripts/provini.mjs"), str(motore()), str(scena), formato, tmp,
                            ",".join(map(str, tempi))], capture_output=True, text=True)
        if r.returncode:
            problemi.append(f"provini: {r.stderr.strip()[-600:]}")
        else:
            colonne = 6 if formato == "9:16" else 4
            larghezza = 300 if formato == "9:16" else 480
            righe = -(-q // colonne)
            esegui(["ffmpeg", "-y", "-i", f"{tmp}/p-%03d.jpg", "-vf", f"scale={larghezza}:-1,tile={colonne}x{righe}:padding=6", "-frames:v", "1", foglio])
    return n, problemi, f"{foglio} (tempi: {', '.join(map(str, tempi))})"


def finale(cartella: Path, s: dict, formato: str, puliti: bool = False) -> tuple:
    n = s["numero"]
    out = cartella / f"{'segmenti-puliti' if puliti else 'segmenti'}/seg-{n:02d}.mp4"
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_suffix(".parziale.mp4")
    inizio = time.time()
    r = subprocess.run(["node", str(motore() / "core/render/render-video.mjs"), str(cartella / f"scene/seg-{n:02d}.html") + ("?senza=sottotitoli" if puliti else ""), "--aspect", formato,
                        "--fps", str(FPS), "--duration", str(s["fotogrammi"] / FPS), "--out", str(tmp)], capture_output=True, text=True)
    problemi = []
    if r.returncode:
        problemi.append(r.stderr.strip()[-600:])
    else:
        p = probe(tmp)
        if p["audio"]:
            problemi.append("il segmento contiene audio")
        if p["fotogrammi"] != s["fotogrammi"]:
            problemi.append(f"fotogrammi {p['fotogrammi']} invece di {s['fotogrammi']}")
        if (p["video"]["width"], p["video"]["height"]) != FORMATI[formato]:
            problemi.append(f"risoluzione {p['video']['width']}x{p['video']['height']}")
    if problemi:
        tmp.unlink(missing_ok=True)
    else:
        shutil.move(tmp, out)
    return n, problemi, round(time.time() - inizio, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cartella", type=Path)
    p.add_argument("azione", choices=["prova", "finale"])
    p.add_argument("--solo", help="numeri dei segmenti, separati da virgola")
    p.add_argument("--insieme", type=int, default=3, help="render contemporanei (predefinito 3)")
    p.add_argument("--senza-sottotitoli", action="store_true", help="con finale: scrive in segmenti-puliti/")
    a = p.parse_args()
    cartella = a.cartella.resolve()
    seg, stile = leggi_json(cartella / "segments.json"), leggi_json(cartella / "style.json")
    scrivi_dati(cartella, seg, stile)
    scelti = {int(x) for x in a.solo.split(",")} if a.solo else {s["numero"] for s in seg}
    lavori = [s for s in seg if s["numero"] in scelti and s["tipo"] == "scena"]
    mancanti = [s["numero"] for s in lavori if not (cartella / f"scene/seg-{s['numero']:02d}.html").exists()]
    if mancanti or not lavori:
        esci(f"scene mancanti: {mancanti or a.solo}")
    os.nice(10)  # il computer resta utilizzabile durante il render
    with coda("render"), ThreadPoolExecutor(a.insieme) as ex:
        esiti = list(ex.map(lambda s: prova(cartella, s, stile["formato"]) if a.azione == "prova" else finale(cartella, s, stile["formato"], a.senza_sottotitoli), lavori))
    if a.azione == "finale" and not a.senza_sottotitoli:
        f = cartella / "tempi-render.json"
        scrivi_json(f, {**(leggi_json(f) if f.exists() else {}), **{str(n): t for n, pr, t in esiti if not pr}})
    for n, problemi, info in esiti:
        print(f"seg {n:02d}: {'PROBLEMI' if problemi else 'ok'} | {info}{' s di render' if a.azione == 'finale' else ''}")
        for x in problemi:
            print(f"   - {x}")
    if a.azione == "finale" and len(esiti) > 1:
        print(f"Più lento: seg {max(esiti, key=lambda e: e[2])[0]:02d}")
    raise SystemExit(any(pr for _, pr, _ in esiti))


if __name__ == "__main__":
    main()

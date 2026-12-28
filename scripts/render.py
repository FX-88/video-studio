#!/usr/bin/env python3
"""Controlla e renderizza le scene di un lavoro, un segmento alla volta.

  vs DATI render CARTELLA prova  [--only 1,3]   readcheck + foglio di fotogrammi per ogni segmento
  vs DATI render CARTELLA finale [--only 1,3]   render 1080p a 30 fps, senza audio

Ogni scena è scene/seg-NN.html. Prima di ogni passaggio aggiorna base.js, details.js, threed.js e data.js in scene/ (stile, tempi e sottotitoli locali).
Con "motore" in style.json cambia chi disegna: "whiteboard" (scene/seg-NN.py, vedi lavagna.py), "cartoon" (scene/seg-NN.tsx, vedi modelli/cartoon.tsx),
"cutout" (scene/seg-NN.py, vedi ritagli.py) o "cartoon-3d" (scene/seg-NN.tsx, vedi modelli/cartoon-3d/).
"""
import argparse
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

import lingue
import risorse
from comune import FORMATI, FPS, coda, esci, esegui, leggi_json, motore, probe, scrivi_json, sotto

SCENE = {None: "html", "whiteboard": "py", "cartoon": "tsx", "cutout": "py", "cartoon-3d": "tsx"}
PYTHON = {"whiteboard": "lavagna.py", "cutout": "ritagli.py"}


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


def righe_corte(cap: dict, formato: str, massimo: int = 22) -> list:
    """I sottotitoli del formato. In 9:16 una riga lunga si divide: rimpicciolita per starci tutta, su un telefono non si legge."""
    if formato != "9:16":
        return cap["cues"]
    legate = set(lingue.LINGUE[cap.get("lingua", "it")][4].split())

    def dividi(c: dict) -> list:
        p, testo = c["words"], lambda w: " ".join(x["text"] for x in w)
        if len(testo(p)) <= massimo or len(p) < 2:
            return [c]
        k = min(range(1, len(p)), key=lambda i: abs(len(testo(p[:i])) - len(testo(p[i:]))) + 8 * (p[i - 1]["text"].lower() in legate))
        return [*dividi({**c, "end": p[k]["start"], "text": testo(p[:k]), "words": p[:k]}), *dividi({**c, "start": p[k]["start"], "text": testo(p[k:]), "words": p[k:]})]
    return [d for c in cap["cues"] for d in dividi(c)]


def dati_segmenti(cartella: Path, seg: list, formato: str) -> list:
    cap = leggi_json(cartella / "captions.json")
    cue = righe_corte(cap, formato)
    return [{"numero": s["numero"], "durata": s["fotogrammi"] / FPS, "effetti": s["effetti"],
             "parole": locali(cap["words"], s["inizio"], s["fine"]),
             "sottotitoli": locali(cue, s["inizio"], s["fine"])} for s in seg]


def scrivi_dati(cartella: Path, seg: list, stile: dict):
    for f in ("base.js", "details.js", "threed.js"):
        shutil.copy(Path(os.environ["VS_ROOT"]) / "modelli" / f, cartella / "scene" / f)
    for f, vecchio in (("details.js", "dettagli.js"), ("threed.js", "tred.js")):  # le scene scritte fino alla 0.8 importano questi nomi
        if (cartella / "scene" / vecchio).exists():
            shutil.copy(cartella / "scene" / f, cartella / "scene" / vecchio)
    dati = dati_segmenti(cartella, seg, stile["formato"])
    (cartella / "scene/data.js").write_text(
        "// Generato da render.py: non modificare.\n"
        f"export const STILE = {json.dumps(stile, ensure_ascii=False)};\n"
        f"export const SEGMENTI = {json.dumps(dati, ensure_ascii=False)};\n", encoding="utf-8")


def prepara_cartoon(cartella: Path, seg: list, stile: dict, tre_d: bool = False):
    """Progetto Remotion del lavoro: kit e scene copiati, librerie condivise nella cartella dati."""
    radice, kit = Path(os.environ["VS_ROOT"]), Path(os.environ["VS_ROOT"]) / "vendor/stickman-shorts"
    libs = Path(os.environ["VS_DATA"]) / ("cartoon-3d" if tre_d else "stickman-shorts") / "node_modules"
    if not (libs / "remotion").is_dir():
        esci("motore non installato: esegui prima  vs DATI " + ("stili cartoon-3d" if tre_d else "stickman cartoon"))
    p = cartella / "remotion"
    for d in ("kit", "sets"):
        shutil.copytree(kit / "src" / d, p / "src" / d, dirs_exist_ok=True)
    shutil.copytree(cartella / "scene", p / "src/scene", dirs_exist_ok=True)
    shutil.copy(kit / "tsconfig.json", p)
    shutil.copy(kit / "package.json", p)
    shutil.copy(radice / "modelli/cartoon.tsx", p / "src/base.tsx")
    if tre_d:
        (p / "src/kit3d").mkdir(exist_ok=True)
        for f in ("cardshade", "chars", "lensblur", "rig", "shade", "tex", "toon"):
            shutil.copy(radice / f"vendor/cartoon-3d/skills/cartoon-3d-short/templates/diorama/{f}.ts", p / "src/kit3d")
        for f in ("diorama.tsx", "peso.ts", "oggetti.ts", "cose.ts", "effetti.ts", "citta.ts", "animali.ts", "officina.ts", "epoche.ts", "costumi.ts", "risorse.ts"):
            shutil.copy(radice / "modelli/cartoon-3d" / f, p / "src" / f)
        risorse.prepara(cartella, p)
    if not (p / "node_modules").exists():
        (p / "node_modules").symlink_to(libs)
    scrivi_json(p / "src/data.json", {"stile": stile, "segmenti": dati_segmenti(cartella, seg, stile["formato"])})
    pronte = [s["numero"] for s in seg if (cartella / f"scene/seg-{s['numero']:02d}.tsx").exists()]
    (p / "src/index.tsx").write_text('import { registerRoot } from "remotion";\nimport { radice } from "./base";\n'
                                     + "".join(f'import S{n} from "./scene/seg-{n:02d}";\n' for n in pronte)
                                     + f"registerRoot(radice({{ {', '.join(f'{n}: S{n}' for n in pronte)} }}));\n", encoding="utf-8")
    r = subprocess.run(["node", str(libs / "typescript/bin/tsc"), "--noEmit", "-p", str(p)], capture_output=True, text=True, cwd=p)
    if r.returncode:
        esci("errori nelle scene (i percorsi remotion/src/scene sono copie di scene/):\n" + r.stdout[-3000:])


def altro_motore(cartella: Path, s: dict, formato: str, nome: str, azione: str, out: Path, puliti: bool = False) -> tuple:
    """Prova o render con un motore diverso da explainer-video. Restituisce problemi e tempi dei fotogrammi."""
    n, qui = s["numero"], Path(__file__).parent
    cmd = ([sys.executable, str(qui / PYTHON[nome]), str(cartella), str(n), azione, str(out)] if nome in PYTHON
           else ["node", str(qui / "cartoon.mjs"), str(cartella / "remotion"), str(motore()), str(n), azione, str(out), formato])
    r = subprocess.run(cmd + (["--clean"] if puliti else []), capture_output=True, text=True)
    if r.returncode:
        out.unlink(missing_ok=True)  # mai un file a metà scambiato per buono
        return [(r.stderr or r.stdout).strip()[-900:]], []
    e = json.loads(r.stdout.strip().splitlines()[-1])
    return e["problemi"], e["tempi"]


def prova(cartella: Path, s: dict, formato: str, nome: str | None = None) -> tuple:
    if nome:
        foglio = sotto(cartella, "previews") / f"seg-{s['numero']:02d}.jpg"
        foglio.parent.mkdir(exist_ok=True)
        problemi, tempi = altro_motore(cartella, s, formato, nome, "prova", foglio)
        if nome == "cartoon-3d" and tempi:
            if not any('"../oggetti"' in f.read_text(encoding="utf-8") for f in (cartella / "scene").glob("*.tsx")):
                problemi = problemi + ["nessuna scena usa la libreria: importa ../oggetti (muri, arredi, cielo, mare, costa)"]
            problemi = problemi + scene_spoglie((cartella / f"scene/seg-{s['numero']:02d}.tsx").read_text(encoding="utf-8"), foglio, tempi, s["fotogrammi"] / FPS, formato)
        return s["numero"], problemi, f"{foglio} (tempi: {', '.join(f'{t:.2f}' for t in tempi)})"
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
    foglio = sotto(cartella, "previews") / f"seg-{n:02d}.jpg"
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


def finale(cartella: Path, s: dict, formato: str, puliti: bool = False, nome: str | None = None) -> tuple:
    n = s["numero"]
    out = sotto(cartella, "segments-clean" if puliti else "segments") / f"seg-{n:02d}.mp4"
    out.parent.mkdir(exist_ok=True)
    tmp = out.with_suffix(".partial.mp4")
    inizio = time.time()
    if nome:
        note = altro_motore(cartella, s, formato, nome, "finale", tmp, puliti)[0]
        r = subprocess.CompletedProcess([], 0 if tmp.exists() else 1, "", "\n".join(note))  # con il video fatto le note sono avvisi, già visti nella prova
    else:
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


VUOTO = 0.4  # nel video della Gioconda, pieno di dettagli, nessun fotogramma supera 0,3; in uno giudicato spoglio la metà supera 0,4


def vuoto(q) -> float:
    """Parte del fotogramma (grigio, largo 300 px in verticale o 480 in orizzontale) senza nulla dentro: riquadri quasi di un colore solo."""
    a, l = q.shape[0] // 33, q.shape[1] // 33
    return float((q[:a * 33, :l * 33].astype(float).reshape(a, 33, l, 33).std(axis=(1, 3)) < 4).mean())


def scene_spoglie(testo: str, foglio: Path, tempi: list, secondi: float, formato: str) -> list:
    """Cosa manca a un segmento cartoon-3d per essere ricco: inquadrature, personaggi, ambiente."""
    import numpy as np
    from PIL import Image
    out, riprese = [], re.split(r"\bda:[^{}]*?,\s*disegna", testo)[1:]
    if len(riprese) < secondi / 2.5:
        out.append(f"{len(riprese)} inquadrature in {secondi:.0f} s: ne servono almeno {math.ceil(secondi / 2.5)}, meglio {math.ceil(secondi / 2)}")
    senza = sum(not re.search(r"attori|vestito", r) for r in riprese)
    if senza > len(riprese) / 3:
        out.append(f"{senza} inquadrature su {len(riprese)} senza personaggi: al massimo una su tre (se gli attori stanno in una funzione di drawings.tsx, contali tu)")
    if riprese and not re.search(r"\b(oggetti|azioni|cade|tiro)\s*[:(]", testo):
        out.append("nessun personaggio tocca, porta, spinge o subisce qualcosa: usa oggetti e azioni degli attori, o O.cade (se stanno in una funzione di drawings.tsx, ignora)")
    im, (l, a), colonne = np.asarray(Image.open(foglio).convert("L")), (300, 533) if formato == "9:16" else (480, 270), 6 if formato == "9:16" else 4
    for i, t in enumerate(tempi):
        y, x = i // colonne * (a + 6), i % colonne * (l + 6)
        if (v := vuoto(im[y:y + a, x:x + l])) > VUOTO:
            out.append(f"a {t:.1f} s il {v:.0%} dell'immagine è vuoto: avvicina la camera e riempi sfondo, terreno e primo piano")
    return out


def fotogrammi_strani(video: Path) -> list:
    """Fotogrammi, da soli o fino a 3 di fila, diversi sia da quello prima sia da quello dopo, che invece si somigliano. Uno stacco non torna indietro, quindi non conta."""
    import numpy as np
    grezzi = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=64:64,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    q = np.frombuffer(grezzi, np.uint8).reshape(-1, 64, 64).astype(float)
    q -= q.mean((1, 2), keepdims=True)  # un lampo voluto schiarisce tutto ma non cambia il disegno
    diverso = lambda a, b: np.abs(q[a] - q[b]).mean()
    strani, i = [], 1
    while i < len(q) - 1:
        for n in range(1, min(3, len(q) - 1 - i) + 1):
            salto = min(diverso(i - 1, i), diverso(i + n - 1, i + n))
            if salto > 6 and diverso(i - 1, i + n) < salto / 2:
                strani += range(i, i + n)
                i += n
                break
        i += 1
    return strani


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cartella", type=Path)
    p.add_argument("azione", choices=["prova", "finale"])
    p.add_argument("--only", dest="solo", help="numeri dei segmenti, separati da virgola")
    p.add_argument("--jobs", dest="insieme", type=int, help="render contemporanei (predefinito 3, 1 per cartoon-3d)")
    p.add_argument("--no-captions", dest="senza_sottotitoli", action="store_true", help="con finale: scrive in segments-clean/")
    a = p.parse_args()
    cartella = a.cartella.resolve()
    seg, stile = leggi_json(cartella / "segments.json"), leggi_json(cartella / "style.json")
    nome = stile.get("motore")
    if nome not in SCENE:
        esci(f"motore sconosciuto in style.json: {nome}. Ammessi: {', '.join(filter(None, SCENE))}")
    scelti = {int(x) for x in a.solo.split(",")} if a.solo else {s["numero"] for s in seg}
    lavori = [s for s in seg if s["numero"] in scelti and s["tipo"] == "scena"]
    mancanti = [s["numero"] for s in lavori if not (cartella / f"scene/seg-{s['numero']:02d}.{SCENE[nome]}").exists()]
    if mancanti or not lavori:
        esci(f"scene .{SCENE[nome]} mancanti: {mancanti or a.solo}")
    if nome in ("cartoon", "cartoon-3d"):
        prepara_cartoon(cartella, seg, stile, nome == "cartoon-3d")
    elif not nome:
        scrivi_dati(cartella, seg, stile)
    insieme = a.insieme or (1 if nome == "cartoon-3d" else 3)  # più render 3D insieme si contendono la scheda grafica: qualche fotogramma esce rotto, a mosaico
    os.nice(10)  # il computer resta utilizzabile durante il render
    with coda("render"), ThreadPoolExecutor(insieme) as ex:
        esiti = list(ex.map(lambda s: prova(cartella, s, stile["formato"], nome) if a.azione == "prova" else finale(cartella, s, stile["formato"], a.senza_sottotitoli, nome), lavori))
    if a.azione == "finale" and not a.senza_sottotitoli:
        f = sotto(cartella, "render-times.json")
        scrivi_json(f, {**(leggi_json(f) if f.exists() else {}), **{str(n): t for n, pr, t in esiti if not pr}})
    for n, problemi, info in esiti:
        print(f"seg {n:02d}: {'PROBLEMI' if problemi else 'ok'} | {info}{' s di render' if a.azione == 'finale' else ''}")
        for x in problemi:
            print(f"   - {x}")
        if nome == "cartoon-3d" and a.azione == "finale" and not problemi:
            strani = fotogrammi_strani(sotto(cartella, "segments-clean" if a.senza_sottotitoli else "segments") / f"seg-{n:02d}.mp4")
            if strani:
                print(f"   AVVISO: fotogrammi forse rotti, da guardare: {', '.join(map(str, strani))}")
    if a.azione == "finale" and len(esiti) > 1:
        print(f"Più lento: seg {max(esiti, key=lambda e: e[2])[0]:02d}")
    raise SystemExit(any(pr for _, pr, _ in esiti))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Verifica dipendenze e profilo senza modificare nulla. Esce con 1 se manca qualcosa di necessario."""
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import profilo

MAC = platform.system() == "Darwin"


def uscita(*cmd) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def browser() -> str:
    if not (Path(os.environ["VS_ENGINE"]) / "node_modules").exists():
        return ""
    js = "import(process.argv[1]).then(m => console.log(m.findChromeExecutable() || ''))"
    return uscita("node", "-e", js, str(Path(os.environ["VS_ENGINE"]) / "core/render/browser.mjs")).strip()


def main():
    dati = Path(os.environ["VS_DATA"])
    filtri = uscita("ffmpeg", "-hide_banner", "-filters")
    node = uscita("node", "--version").strip()
    motore = (dati / "explainer-video/node_modules/three").exists()
    ff = "brew install ffmpeg-full" if MAC else "sudo apt install ffmpeg"
    voci = [  # nome, presente, rimedio, necessario
        ("Python 3.12+", sys.version_info >= (3, 12), "brew install python" if MAC else "serve Ubuntu 24.04, Debian 13 o successivi", True),
        ("Node 20.11+", bool(node) and tuple(map(int, node[1:].split(".")[:2])) >= (20, 11), "brew install node" if MAC else "installa nodejs 20.11 o successivo", True),
        ("ffmpeg e ffprobe", bool(shutil.which("ffmpeg") and shutil.which("ffprobe")), ff, True),
        ("ffmpeg con sottotitoli", " subtitles " in filtri, ff, True),
        ("ffmpeg con libvmaf (giudice video)", " libvmaf " in filtri, "brew install ffmpeg-full" if MAC else "facoltativo: i video si creano lo stesso. Il pacchetto di Ubuntu 24.04 non lo contiene", False),
        ("Librerie Python", (dati / "venv/bin/edge-tts").exists(), "/setup le installa", True),
        ("Motore video", motore, "/setup lo installa", True),
        ("Browser per il render", not motore or bool(browser()), "installa Chrome, Chromium, Brave o Edge", True),
    ]
    for nome, ok, rimedio, necessario in voci:
        print(f"{'OK    ' if ok else 'MANCA ' if necessario else 'AVVISO'} {nome}" + ("" if ok else f" -> {rimedio}"))
    p = profilo.leggi()
    mancano = [k for k in profilo.OBBLIGATORI if not p.get(k)]
    print(f"{'OK    ' if p and not mancano else 'MANCA '} Profilo" + (f" -> da completare: {', '.join(mancano)}" if mancano else ""))
    raise SystemExit(any(n and not ok for _, ok, _, n in voci) or bool(mancano))


if __name__ == "__main__":
    main()

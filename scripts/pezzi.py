#!/usr/bin/env python3
"""Prepara i pezzi separati di un video, da rifinire a mano in Edits o in un altro programma.

  vs DATI pezzi LAVORO [--title "Nome"] [--no-captions] [--in CARTELLA]

--no-captions rifà il render dei segmenti senza testo parlato a schermo: serve circa un minuto ogni 3 di video.
"""
import argparse
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from comune import esci, leggi_json
from consegna import cartella_nuova, slug
from testi import video_di


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lavoro", type=Path)
    p.add_argument("--title", dest="titolo")
    p.add_argument("--no-captions", dest="senza_sottotitoli", action="store_true")
    p.add_argument("--in", dest="base", type=Path)
    a = p.parse_args()
    l = a.lavoro.resolve()
    seg, video, suoni = leggi_json(l / "segments.json"), video_di(l), l / "unione/mix_stems"
    if a.senza_sottotitoli and subprocess.run([sys.executable, str(Path(__file__).parent / "render.py"), str(l), "finale", "--no-captions"]).returncode:
        esci("render senza sottotitoli non riuscito")
    origine = l / ("segmenti-puliti" if a.senza_sottotitoli else "segmenti")
    base = a.base or Path.home() / ("Movies" if platform.system() == "Darwin" else "Videos") / "video-studio"
    copie = {f"segmenti/{s['numero']:02d}.mp4": origine / f"seg-{s['numero']:02d}.mp4" for s in seg}
    copie.update({"audio/voce.wav": suoni / "voice.wav", "audio/musica.wav": suoni / "music.wav", "audio/effetti.wav": suoni / "sfx.wav", "sottotitoli.srt": l / "captions.srt", "riferimento.mp4": video})
    for f in sorted((l / "scene/immagini").glob("*")) if (l / "scene/immagini").is_dir() else []:
        copie[f"immagini/{f.name}"] = f
    mancano = [str(f) for f in copie.values() if not f.exists()]
    if mancano:
        esci("mancano: " + ", ".join(mancano) + ". Rifai prima l'unione.")
    d = cartella_nuova(base.resolve(), slug(a.titolo or l.name))
    for nome, f in copie.items():
        (d / nome).parent.mkdir(exist_ok=True)
        shutil.copy2(f, d / nome)
    righe = [f"{s['numero']:02d}.mp4   da {s['inizio']:7.2f} s a {s['fine']:7.2f} s   {s['testo']}" for s in seg]
    (d / "ordine.txt").write_text("Metti i segmenti in quest'ordine, senza spazi. Le tre tracce audio partono tutte da 0.\n"
                                  + ("I sottotitoli non sono nel video: importa sottotitoli.srt.\n" if a.senza_sottotitoli else "I sottotitoli sono già nel video: non aggiungere sottotitoli.srt.\n")
                                  + "Volume: le tracce sono quelle del mix, prima della regolazione finale. Alzale tutte insieme.\n\n" + "\n".join(righe) + "\n", encoding="utf-8")
    print(json.dumps({"cartella": str(d), "file": len(copie) + 1, "sottotitoli_nei_segmenti": not a.senza_sottotitoli}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

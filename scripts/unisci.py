#!/usr/bin/env python3
"""Unisce i segmenti, aggiunge voce, musica ed effetti e verifica il video finale.

  vs DATI unisci CARTELLA [--out video.mp4]

shortcut: solo stacchi netti tra segmenti, le dissolvenze si fanno dentro la scena; aggiungere xfade se servirà sovrapporre due segmenti.
"""
import argparse
import json
import os
import re
from pathlib import Path

import numpy as np

import audio
import stato
from comune import FPS, coda, esci, esegui, leggi_json, probe, scrivi_json, sotto

LUFS = -14.0
SR = 16000


def volume(p) -> dict:
    err = esegui(["ffmpeg", "-hide_banner", "-i", p, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
    d = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    return {"lufs": float(d["input_i"]), "picco": float(d["input_tp"])}


def mono(p) -> np.ndarray:
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def ritardi_voce(voce: np.ndarray, finale: np.ndarray) -> list:
    """Scarto in ms tra la voce originale e quella nel video, a inizio, metà e fine: scopre salti e slittamenti."""
    out, largo, margine = [], 3 * SR, SR // 5
    n = min(len(voce), len(finale))
    for q in (0.05, 0.5, 0.92):
        c = int(max(margine, min(n - largo - margine, q * n)))
        rif, zona = voce[c:c + largo], finale[c - margine:c + largo + margine]
        if len(zona) < largo + 2 * margine:
            continue
        corr = np.fft.irfft(np.fft.rfft(zona, 2 ** 17) * np.conj(np.fft.rfft(rif, 2 ** 17)), 2 ** 17)[:2 * margine + 1]
        out.append(round((int(np.argmax(corr)) - margine) / SR * 1000, 1))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cartella", type=Path)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    os.nice(10)
    with coda("render"):
        lavora(a)


def lavora(a):
    c = a.cartella.resolve()
    seg, stile = leggi_json(c / "segments.json"), leggi_json(c / "style.json")
    out = (a.out or c / f"video-{stile['formato'].replace(':', 'x')}.mp4").resolve()
    file = [sotto(c, "segments") / f"seg-{s['numero']:02d}.mp4" for s in seg]
    assenti = [f.name for f in file if not f.exists()]
    if assenti:
        esci(f"segmenti non ancora pronti: {', '.join(assenti)}")

    # 1. Stesse caratteristiche per tutti
    info = [probe(f) for f in file]
    for f, i, s in zip(file, info, seg):
        if i["video"] != info[0]["video"]:
            esci(f"{f.name} è diverso da {file[0].name}: {i['video']} / {info[0]['video']}")
        if i["fotogrammi"] != s["fotogrammi"]:
            esci(f"{f.name} non è aggiornato: {i['fotogrammi']} fotogrammi invece di {s['fotogrammi']}")

    # 2. Video senza audio
    lavoro = sotto(c, "mix")
    lavoro.mkdir(exist_ok=True)
    (lavoro / "list.txt").write_text("".join(f"file '../{f.parent.name}/{f.name}'\n" for f in file))
    muto = lavoro / "silent.mp4"
    esegui(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lavoro / "list.txt", "-map", "0:v", "-c", "copy", muto])
    durata = sum(s["fotogrammi"] for s in seg) / FPS

    # 3. Colonna sonora unica, lunga esattamente quanto il video
    mix = audio.mixa(c, seg, stile, durata, lavoro)
    esegui(["ffmpeg", "-y", "-i", muto, "-i", mix, "-map", "0:v", "-map", "1:a",
            # Il motore produce colori a gamma completa bt601: i social si aspettano gamma tv bt709.
            "-vf", "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,"
                   "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17",
            "-af", f"atrim=0:{durata:.4f}",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])

    # 4. Verifiche
    v, voce = probe(out), probe(c / "voice.wav")["durata"]
    neri = re.findall(r"black_start:([\d.]+)", esegui(["ffmpeg", "-hide_banner", "-i", out, "-an", "-vf", "blackdetect=d=0.03:pic_th=0.99:pix_th=0.06", "-f", "null", "-"]).stderr)
    vol, ritardi = volume(out), ritardi_voce(mono(c / "voice.wav"), mono(out))
    esiti = {
        "durata uguale alla voce (max 0,1 s)": (abs(v["durata_video"] - voce) <= 0.1 and abs(v["durata_audio"] - voce) <= 0.1, f"video {v['durata_video']:.3f}, audio {v['durata_audio']:.3f}, voce {voce:.3f}"),
        "H.264 + AAC, 30 fps, colori standard": (v["video"]["codec_name"] == "h264" and v["video"]["pix_fmt"] == "yuv420p" and v["audio"] == "aac" and v["video"]["r_frame_rate"] == "30/1", f"{v['video']['width']}x{v['video']['height']} {v['video']['pix_fmt']}"),
        "nessun fotogramma perso": (v["fotogrammi"] == sum(s["fotogrammi"] for s in seg), str(v["fotogrammi"])),
        "nessun fotogramma nero": (not neri, ", ".join(neri) or "0"),
        "volume -14 LUFS (±1), picco sotto -1 dBTP": (abs(vol["lufs"] - LUFS) <= 1 and vol["picco"] <= -1, f"{vol['lufs']} LUFS, {vol['picco']} dBTP"),
        "voce allineata a inizio, metà e fine (max 40 ms)": (bool(ritardi) and all(abs(r) <= 40 for r in ritardi), f"{ritardi} ms"),
        **audio.verifica(mix),
    }
    # 5. Foglio per controllare a occhio sottotitoli e giunture
    cue = leggi_json(c / "captions.json")["cues"]
    punti = [("sottotitolo: " + cue[i]["text"], (cue[i]["start"] + cue[i]["end"]) / 2) for i in (0, len(cue) // 2, len(cue) - 1)]
    for s in seg[1:]:
        punti += [(f"giuntura prima di seg {s['numero']}", s["inizio"] - 1 / FPS), (f"giuntura dopo, seg {s['numero']}", s["inizio"])]
    sel = "+".join(f"eq(n\\,{min(int(t * FPS + 0.5), v['fotogrammi'] - 1)})" for _, t in punti)
    lato = "300:-1" if stile["formato"] == "9:16" else "480:-1"
    controllo = sotto(sotto(c, "previews"), "final-check.jpg")
    controllo.parent.mkdir(exist_ok=True)  # manca se si è saltata la prova
    esegui(["ffmpeg", "-y", "-i", out, "-vf", f"select='{sel}',scale={lato}:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,tile={min(6, len(punti))}x{-(-len(punti) // 6)}:padding=6", "-fps_mode", "vfr", "-frames:v", "1", controllo])
    scrivi_json(sotto(c, "checks.json"), {k: {"ok": bool(ok), "misura": m} for k, (ok, m) in esiti.items()})
    print(out)
    for k, (ok, m) in esiti.items():
        print(f"{'OK    ' if ok else 'ERRORE'} {k}: {m}")
    print(f"Da guardare: {controllo.relative_to(c)}, in ordine di tempo:")
    for nome, t in sorted(punti, key=lambda x: x[1]):
        print(f"   {t:6.2f} s  {nome}")
    riuscito = all(ok for ok, _ in esiti.values())
    if riuscito:
        stato.ricorda(c)  # ogni video passa da qui: così nessun comando può dimenticare di segnare l'argomento
    raise SystemExit(not riuscito)


if __name__ == "__main__":
    main()

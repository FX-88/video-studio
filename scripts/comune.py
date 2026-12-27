"""Funzioni condivise dagli script del plugin."""
import contextlib
import fcntl
import json
import os
import subprocess
import sys
from pathlib import Path

FPS = 30
FORMATI = {"9:16": (1080, 1920), "16:9": (1920, 1080)}


# Nomi di cartelle e file fino alla versione 0.8: i lavori già fatti continuano a usarli.
VECCHI = {"video-projects": "lavori", "deliveries": "consegne", "segments": "segmenti", "segments-clean": "segmenti-puliti", "previews": "provini",
          "mix": "unione", "review": "giudizio", "music": "musica", "sfx": "effetti",
          "thumbnail-prompt.txt": "copertina-prompt.txt", "thumbnail-reference.png": "copertina-riferimento.png", "thumbnail-candidates.jpg": "copertina-candidati.jpg",
          "thumbnail-9x16.png": "copertina-9x16.png", "thumbnail-16x9.png": "copertina-16x9.png", "drawings.js": "disegni.js", "final-check.jpg": "controllo-finale.jpg",
          "checks.json": "verifica.json", "render-times.json": "tempi-render.json", "measurements.json": "misure.json", "script-checks.json": "controlli.json",
          "key.json": "chiave.json", "result.json": "risultato.json"}


def sotto(base: Path, nome: str) -> Path:
    """La cartella o il file "nome" dentro base, oppure quello con il vecchio nome italiano se c'è già."""
    nuova, vecchia = base / nome, base / VECCHI.get(nome, nome)
    return vecchia if vecchia.is_dir() or (vecchia.exists() and not nuova.exists()) else nuova


def esci(messaggio: str):
    print(f"ERRORE: {messaggio}", file=sys.stderr)
    raise SystemExit(1)


def leggi_json(p):
    if not Path(p).exists():
        esci(f"manca {p}")
    return json.loads(Path(p).read_text(encoding="utf-8"))


def scrivi_json(p, dati):
    Path(p).write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def esegui(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        esci(f"{Path(str(cmd[0])).name} non riuscito:\n{(r.stderr or r.stdout)[-1500:]}")
    return r


@contextlib.contextmanager
def coda(nome: str):
    """Un solo processo alla volta: più agenti in parallelo si mettono in fila invece di contendersi computer o rete."""
    with open(Path(os.environ["VS_DATA"]) / f"{nome}.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # si libera da solo se il processo termina
        yield


def motore() -> Path:
    return Path(os.environ["VS_ENGINE"])


def probe(p) -> dict:
    """Caratteristiche del primo flusso video e audio, con durata in secondi."""
    d = json.loads(esegui(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    return {
        "durata": float(d["format"]["duration"]),
        "video": v and {k: v.get(k) for k in ("codec_name", "width", "height", "r_frame_rate", "pix_fmt", "color_range", "time_base")},
        "fotogrammi": int(v["nb_frames"]) if v and v.get("nb_frames") else None,
        "durata_video": float(v["duration"]) if v and v.get("duration") else None,
        "audio": a and a["codec_name"],
        "durata_audio": float(a["duration"]) if a and a.get("duration") else None,
    }

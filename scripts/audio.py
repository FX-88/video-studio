"""Colonna sonora: brani ed effetti generati in codice, mixati con sound.py di video-sound."""
import json
import os
import shutil
import sys
from pathlib import Path

from comune import esci, esegui, leggi_json, probe, scrivi_json, sotto

RADICE = Path(__file__).resolve().parent.parent
MUSICA = RADICE / "vendor/music-engine/skills/short-editing/engine/music.mjs"
MIXER = RADICE / "vendor/video-sound/video-sound/scripts/sound.py"

# Nomi del generatore, con ciò che trasmettono.
BRANI = {
    "arpege": "tecnologia, come funziona qualcosa", "neon": "energia, successo", "bali": "leggero, solare, curioso", "labo": "esperimento, scoperta",
    "enquete": "mistero, rivelazione", "filature": "trucco nascosto, giocoso", "thriller": "dramma, allarme", "compte-a-rebours": "conto alla rovescia, sfida",
    "code-noir": "costruire, programmare", "sonar": "profondo, riflessivo", "nuit-blanche": "notte, tensione calma", "nostalgie": "emozione, ricordo",
    "piano-feutre": "intimo, pianoforte", "nappe": "atmosfera, spazio", "lofi-nuit": "rilassato", "dub": "rilassato, ritmo", "trip-hop": "lento, urbano", "jazz-feutre": "elegante",
}
VOCE_LUFS = -18.0
MUSICA_DB = -8.0      # brani a -16 LUFS: -24 nelle pause, circa 13 dB sotto la voce quando si parla
ABBASSA_DB = 7.0
INTRO = 10.0          # i brani iniziano radi: si parte da quando entra il ritmo
CODA = 14.0
INCROCIO = 2.0
# Picco di ogni effetto rispetto alla voce già livellata. I colpi importanti spiccano, il resto accompagna.
LIVELLI = {"impact": -4, "stamp": -6, "sub_drop": -6, "riser": -12, "whoosh": -11, "paper_flip": -11, "pop": -9, "chime": -11, "sparkle": -13,
           "radar_ping": -11, "marker": -13, "data_tick": -16, "click": -12, "keystroke": -14, "shutter": -11, "glitch": -13}
AL_PICCO = {"whoosh", "riser", "paper_flip"}  # crescono: il punto più forte deve cadere sull'evento


def dati() -> Path:
    return Path(os.environ["VS_DATA"])


def brano(nome: str, cartella: Path) -> Path:
    """Un brano del generatore, creato la prima volta, oppure un file dell'utente."""
    if nome in BRANI:
        f = sotto(dati(), "music") / f"{nome}.mp3"
        if not f.exists():
            esegui(["node", MUSICA, nome, "--out", f.parent])
        return f
    f = Path(nome).expanduser()
    f = f if f.is_absolute() else cartella / f
    if not f.exists():
        esci(f"musica '{nome}' sconosciuta: usa un file audio oppure uno tra {', '.join(BRANI)}")
    return f


def effetti() -> tuple:
    d, ricette = sotto(dati(), "sfx"), RADICE / "scripts/effetti.mjs"
    if not (d / "peaks.json").exists() or (d / "peaks.json").stat().st_mtime < ricette.stat().st_mtime:
        esegui(["node", ricette, d])
    return d, leggi_json(d / "peaks.json")


def capitoli(musica, durata: float) -> list:
    """style.json accetta "arpege", "file.mp3", "none" oppure [{"da": 0, "brano": "arpege"}, {"da": 95, "brano": "neon"}]."""
    if not musica or musica == "none":
        return []
    lista = [{"da": 0, "brano": musica}] if isinstance(musica, str) else sorted(musica, key=lambda x: x["da"])
    return [(x["brano"], x["da"], b["da"] if b else durata, x.get("inizio")) for x, b in zip(lista, lista[1:] + [None]) if x["da"] < durata]


def tracce_musica(musica, durata: float, cartella: Path, correzione: float) -> list:
    out = []
    for nome, da, a, inizio in capitoli(musica, durata):
        f = brano(nome, cartella)
        generato = nome in BRANI
        inizio = (INTRO if generato else 0.0) if inizio is None else inizio
        volume = MUSICA_DB if generato else MUSICA_DB - 16.0 - misura_lufs(f)
        utile = probe(f)["durata"] - inizio - (CODA if generato else 0.0)
        if utile < 2 * INCROCIO + 1:
            esci(f"il brano {nome} è troppo corto dopo il secondo {inizio}")
        t = da
        while t < a - 0.05:  # un capitolo più lungo del brano lo ripete, con una dissolvenza
            inizio_vero = max(0.0, t - (INCROCIO if t > 0 else 0))
            lung = min(utile, a - inizio_vero)
            fine = inizio_vero + lung >= durata - 0.05
            out.append({"id": f"musica{len(out) + 1}", "role": "music", "file": str(f), "start": round(inizio_vero, 3), "trim_start": inizio, "length": round(lung, 3),
                        "gain_db": round(volume + correzione, 1), "fade_in": INCROCIO if inizio_vero > 0 else 0.15, "fade_out": 1.2 if fine else INCROCIO})
            t = inizio_vero + lung
    return out


def misura_lufs(p) -> float:
    return float(json.loads(esegui([sys.executable, MIXER, "measure", p]).stdout)["lufs"])


def frasi_voce(cue: list, durata: float) -> list:
    """Intervalli di parlato: la musica può risalire nelle pause, non durante l'intera traccia."""
    out = []
    for c in cue:
        a, b = max(0.0, c["start"] - 0.12), min(durata, c["words"][-1]["end"] + 0.25)
        if out and a - out[-1][1] < 0.35:
            out[-1][1] = b
        else:
            out.append([a, b])
    return out


def istante(e: dict, s: dict, parole: list) -> float:
    """Quando suona un effetto: "t" in secondi dal segmento, oppure "parola" detta dalla voce ("n": quale volta, "scarto": secondi)."""
    if "parola" not in e:
        return s["inizio"] + e["t"]
    pulita = lambda x: "".join(c for c in x if c.isalnum())
    esatta = e["parola"] != e["parola"].lower()  # come quando() nelle scene
    chiave = pulita if esatta else (lambda x: pulita(x).lower())
    trovate = [p["start"] for p in parole if s["inizio"] <= p["start"] < s["fine"] and chiave(p["text"]) == chiave(e["parola"])]
    n = e.get("n", 1)
    if len(trovate) < n:
        esci(f"segmento {s['numero']}: la voce non dice \"{e['parola']}\" ({n})")
    return max(s["inizio"] + .02, trovate[n - 1] + e.get("scarto", 0.0))


def mixa(cartella: Path, seg: list, stile: dict, durata: float, lavoro: Path) -> Path:
    voce, cap = cartella / "voice.wav", leggi_json(cartella / "captions.json")
    alza = round(VOCE_LUFS - misura_lufs(voce), 1)
    tracce = [{"id": f"voce{i}", "role": "voice", "file": str(voce), "start": round(a, 3), "trim_start": round(a, 3), "length": round(b - a, 3), "gain_db": alza, "fade_in": 0.02}
              for i, (a, b) in enumerate(frasi_voce(cap["cues"], durata), 1)]
    tracce += tracce_musica(stile.get("musica"), durata, cartella, float(stile.get("volume_musica_db", 0)))
    d, picchi = effetti()
    for s in seg:
        for e in s["effetti"]:
            if e["sfx"] not in LIVELLI:
                esci(f"effetto '{e['sfx']}' sconosciuto nel segmento {s['numero']}: usa {', '.join(LIVELLI)}")
            t = istante(e, s, cap["words"])
            anticipo = picchi[e["sfx"]] if e["sfx"] in AL_PICCO else 0.01
            taglio = max(0.0, anticipo - t)  # effetto a ridosso dell'inizio del video
            tracce.append({**({"align": "peak"} if e["sfx"] in AL_PICCO else {}), "id": f"{e['sfx']}@{t:.2f}", "role": "sfx", "file": str(d / f"{e['sfx']}.wav"), "start": round(max(0.0, t - anticipo), 3), "at": round(t, 3),
                           "trim_lead": False, "trim_start": round(taglio, 3), "gain_db": LIVELLI[e["sfx"]] + float(e.get("db", 0))})
    cues = lavoro / "cues.json"
    scrivi_json(cues, {"duration": round(durata, 4), "fps": 30, "target": {"lufs": -14, "true_peak": -1.0}, "duck": {"depth_db": ABBASSA_DB}, "tracks": tracce})
    mix = lavoro / "mix.wav"
    shutil.rmtree(lavoro / "mix_stems", ignore_errors=True)
    esegui([sys.executable, MIXER, "mix", cues, "-o", mix])
    return mix


def verifica(mix: Path) -> dict:
    """Controlli di sound.py: voce sopra la musica, effetti sul momento giusto, vuoti, ascolto in mono."""
    import subprocess
    r = subprocess.run([sys.executable, str(MIXER), "check", str(mix), "--cues", str(mix.parent / "cues.json")], capture_output=True, text=True)
    try:
        righe = {x["check"]: x for x in json.loads(r.stdout)["checks"]}
    except (json.JSONDecodeError, KeyError):
        esci(f"controllo del mix non riuscito: {r.stderr[-500:]}")
    nomi = {"voice above music": "musica udibile ma sotto la voce (min 10 dB)", "sfx on their moments": "effetti sul momento giusto",
            "no dead air": "nessun vuoto audio", "mono safe": "ascolto da un solo altoparlante"}
    return {it: (righe[en]["pass"], righe[en]["value"] + (f" ({righe[en]['note']})" if not righe[en]["pass"] else "")) for en, it in nomi.items() if en in righe}

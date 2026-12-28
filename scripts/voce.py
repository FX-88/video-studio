#!/usr/bin/env python3
"""Voce con i tempi di ogni parola, sopra tts_align.py di explainer-video. Lingue in lingue.py.

  vs DATI voce --list [--lang en]                    voci disponibili adesso
  vs DATI voce --samples CARTELLA [--lang en] [--extra VOCE ...]   stessa frase letta da ogni voce
  vs DATI voce --text script.txt --out CARTELLA [--lang en] [--voice it-IT-...] [--pronunciation pronunciation.json]

Senza --lang vale quella del profilo. La voce del profilo si usa solo per la lingua del profilo.

--pronunciation: {"NASA": "Nasa"} cambia solo ciò che legge la voce, mai i sottotitoli.

Regia: nel testo, [tono] vale dalla frase che segue fino al prossimo tono, [pause 0.8] aggiunge silenzio in quel punto.
Le indicazioni non vengono lette e non compaiono nei sottotitoli. Toni: vedi TONI.
"""
import argparse
import asyncio
import re
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import lingue
import profilo
from comune import coda, esci, esegui, leggi_json, scrivi_json

FINE_FRASE = re.compile(r"[.!?…][\"'»”’)]*$")
# velocità %, volume %, durata delle pause (1 = normale). Niente altezza né effetti: rovinano la qualità della voce.
TONI = {
    "neutral": (0, 0, 1.0), "curious": (2, 0, 1.0), "energetic": (6, 5, .85), "urgent": (9, 3, .75), "ironic": (1, 0, 1.1),
    "mysterious": (-7, -8, 1.25), "reveal": (-8, 2, 1.3), "serious": (-6, 0, 1.2), "intimate": (-4, -12, 1.15),
}
# Nomi negli script scritti fino alla versione 0.13.
VECCHI_TONI = {"neutro": "neutral", "curioso": "curious", "energico": "energetic", "incalzante": "urgent", "ironico": "ironic",
               "misterioso": "mysterious", "rivelazione": "reveal", "grave": "serious", "intimo": "intimate"}
# secondi di silenzio reale dopo ogni segno
SILENZI = [(re.compile(r"(\.\.\.|…)[\"'»”’)]*$"), .85), (re.compile(r"\?[\"'»”’)]*$"), .70), (re.compile(r"![\"'»”’)]*$"), .60), (re.compile(r"\.[\"'»”’)]*$"), .62),
           (re.compile(r"[:;][\"'»”’)]*$"), .42), (re.compile(r"[–—]$"), .36), (re.compile(r",[\"'»”’)]*$"), .27)]
REGIA = re.compile(r"\[([^\]]*)\]")
SR = 48000
PAUSA = re.compile(r"[,;:–—][\"'»”’)]*$")


def norm(s: str) -> str:
    return "".join(c for c in s.lower() if c.isalnum())


def pronuncia(token: str, mappa: dict) -> str:
    m = re.match(r"^(\W*)(.*?)(\W*)$", token, re.S)
    return m[1] + mappa.get(m[2], m[2]) + m[3]


def allinea(originali: list, letti: list, parole: list) -> list:
    """Dà a ogni parola del testo originale (con punteggiatura) i tempi restituiti dalla voce."""
    lettere = [i for i, t in enumerate(letti) for _ in norm(t)]
    testo = "".join(norm(t) for t in letti)
    tempi, cursore = {}, 0
    for p in parole:
        n = norm(p["text"])
        pos = testo.find(n, cursore, cursore + len(n) + 40) if n else -1
        if pos < 0:
            continue
        for i in {lettere[k] for k in range(pos, pos + len(n))}:
            a, b = tempi.get(i, (p["start"], p["end"]))
            tempi[i] = (min(a, p["start"]), max(b, p["end"]))
        cursore = pos + len(n)
    persi = [originali[i] for i, t in enumerate(letti) if norm(t) and i not in tempi]
    if persi:
        raise ValueError(f"parole senza tempi: {' '.join(persi[:8])}")
    out = []
    for i, t in enumerate(originali):
        if i in tempi:
            out.append({"text": t, "start": tempi[i][0], "end": tempi[i][1]})
        elif out:  # un trattino isolato resta attaccato alla parola prima
            out[-1]["text"] += " " + t
    return out


def sottotitoli(parole: list, massimo: int = 5, lingua: str = "it") -> list:
    """Gruppi brevi che rispettano la punteggiatura, senza parole isolate né articoli a fine riga."""
    legate = set(lingue.LINGUE[lingua][4].split())
    frasi, frase = [], []
    for i, p in enumerate(parole):
        frase.append(p)
        if FINE_FRASE.search(p["text"]) or (PAUSA.search(p["text"]) and len(frase) >= 2) or i == len(parole) - 1:
            frasi.append(frase)
            frase = []
    gruppi = []
    for frase in frasi:
        righe, inizio = -(-len(frase) // massimo), 0
        for r in range(righe, 0, -1):
            fine = inizio + round((len(frase) - inizio) / r)
            while r > 1 and fine - inizio > 2 and norm(frase[fine - 1]["text"]) in legate:
                fine -= 1
            gruppi.append(frase[inizio:fine])
            inizio = fine
    cue = [{"start": g[0]["start"], "end": g[-1]["end"], "text": " ".join(x["text"] for x in g), "words": g} for g in gruppi]
    for a, b in zip(cue, cue[1:]):  # niente sfarfallio tra due sottotitoli vicini
        if b["start"] - a["end"] < 0.4:
            a["end"] = b["start"]
    return cue


def srt(cue: list) -> str:
    def t(s):
        ms = round(s * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{t(c['start'])} --> {t(c['end'])}\n{c['text']}\n" for i, c in enumerate(cue, 1))


def battute(testo: str) -> list:
    """Blocchi di testo con lo stesso tono: letti insieme, così la voce conserva il filo del discorso."""
    out, tono = [], "neutral"
    for pezzo in re.split(r"(\[[^\]]*\])", testo):
        m = REGIA.fullmatch(pezzo)
        if not m:
            token = []
            for t in pezzo.split():
                if norm(t) or not token:
                    token.append(t)
                else:  # segno isolato, come "?" in francese: resta con la parola prima
                    token[-1] += " " + t
            if token:
                out.append({"token": token, "tono": tono, "extra": {}})
            continue
        nome = VECCHI_TONI.get(m[1].strip().lower(), m[1].strip().lower())
        pausa = re.fullmatch(r"paus[ae] (\d+(?:\.\d+)?)", nome)
        if pausa and out:
            out[-1]["extra"][len(out[-1]["token"]) - 1] = float(pausa[1])
        elif nome in TONI:
            tono = nome
        else:
            raise ValueError(f"indicazione sconosciuta [{m[1]}]: usa {', '.join(TONI)} oppure pause SECONDI dopo una frase")
    return out


def silenzio_dopo(token: str, tono: str) -> float:
    return next((s * TONI[tono][2] for r, s in SILENZI if r.search(token)), 0.0)


def zona_muta(y: np.ndarray, da: float, al: float) -> tuple:
    """Tratto davvero silenzioso tra due parole, in campioni. I tempi del servizio sono approssimati: decide l'energia."""
    passo = SR // 200
    a, b = max(0, int(da * SR)), min(len(y), int(al * SR))
    e = np.array([np.sqrt(np.mean(y[i:i + passo] ** 2)) for i in range(a, max(a + 1, b - passo), passo)])
    muti, inizio, meglio = e < max(1e-4, .012 * np.abs(y).max()), None, (0, 0)
    for i, m in enumerate(np.append(muti, False)):
        if m and inizio is None:
            inizio = i
        elif not m and inizio is not None:
            meglio, inizio = max(meglio, (i - inizio, inizio)), None
    if meglio[0] == 0:  # nessun silenzio: il punto più debole
        k = a + int(np.argmin(e)) * passo + passo // 2
        return k, k
    return a + meglio[1] * passo, a + (meglio[1] + meglio[0]) * passo


def respira(y: np.ndarray, parole: list, tono: str, extra: dict) -> tuple:
    """Porta ogni pausa alla durata voluta aggiungendo o togliendo solo silenzio: il parlato resta intatto."""
    pezzi, nuove, letto, spostamento = [], [], 0, 0.0
    for i, p in enumerate(parole):
        nuove.append({**p, "start": p["start"] + spostamento, "end": p["end"] + spostamento})
        voluto = silenzio_dopo(p["text"], tono) + extra.get(i, 0.0)
        if not voluto or i == len(parole) - 1:
            continue
        a, b = zona_muta(y, p["end"] - .12, parole[i + 1]["start"] + .10)
        meta, delta = (a + b) // 2, int(voluto * SR) - (b - a)
        if delta >= 0:
            sfuma = np.ones(len(y[letto:meta]))
            if b - a < SR // 50:  # stacco senza silenzio naturale: sfumatura brevissima
                n = min(SR // 80, len(sfuma))
                sfuma[-n:] = np.linspace(1, 0, n)
            pezzi += [y[letto:meta] * sfuma, np.zeros(delta)]
            letto = meta
        else:
            pezzi.append(y[letto:meta + delta // 2])
            letto = meta + delta // 2 - delta
        spostamento += delta / SR
    pezzi.append(y[letto:])
    return np.concatenate(pezzi), nuove


def leggi_blocco(i: int, b: dict, voce: str, mappa: dict, tmp: Path) -> tuple:
    from scipy.io import wavfile
    velocita, volume, _ = TONI[b["tono"]]
    letti = [pronuncia(t, mappa) for t in b["token"]]
    mp3, wav = tmp / f"{i}.mp3", tmp / f"{i}.wav"

    async def scarica():
        import edge_tts
        parole = []
        with open(mp3, "wb") as f:
            async for c in edge_tts.Communicate(" ".join(letti), voice=voce, rate=f"{velocita:+d}%", volume=f"{volume:+d}%", boundary="WordBoundary").stream():
                if c["type"] == "audio":
                    f.write(c["data"])
                elif c["type"] == "WordBoundary":
                    parole.append({"text": c["text"], "start": c["offset"] / 1e7, "end": (c["offset"] + c["duration"]) / 1e7})
        if not parole:
            raise RuntimeError("tempi delle parole assenti")
        return parole

    for tentativo in range(4):
        try:
            parole = asyncio.run(scarica())
            break
        except Exception as e:
            if tentativo == 3:
                raise RuntimeError(f"{type(e).__name__}: {str(e)[:200]}") from e
            time.sleep(2 + 4 * tentativo)  # il servizio rifiuta per qualche secondo chi chiede troppo in fretta
    esegui(["ffmpeg", "-y", "-i", mp3, "-ar", SR, "-ac", "1", "-c:a", "pcm_f32le", wav])
    y = wavfile.read(wav)[1].astype(np.float64)
    parole = allinea(b["token"], letti, parole)
    y, parole = respira(y, parole, b["tono"], b["extra"])
    da, al = max(0.0, parole[0]["start"] - .04), min(len(y) / SR, parole[-1]["end"] + .14)
    y = y[int(da * SR):int(al * SR)].copy()
    n = int(.01 * SR)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y, [{**p, "start": p["start"] - da, "end": min(p["end"], al) - da} for p in parole]


def genera(testo: str, cartella: Path, voce: str, mappa: dict, lingua: str = "it") -> dict:
    from scipy.io import wavfile
    cartella.mkdir(parents=True, exist_ok=True)
    try:
        frasi = battute(testo)
    except ValueError as e:
        esci(str(e))
    if not frasi:
        esci("il testo è vuoto")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            with coda("voice"), ThreadPoolExecutor(2) as ex:
                pezzi = list(ex.map(lambda x: leggi_blocco(x[0], x[1], voce, mappa, Path(tmp)), enumerate(frasi)))
        except (RuntimeError, ValueError) as e:
            esci(f"la voce {voce} non ha risposto correttamente ({e}). Nessuna voce di riserva usata: controlla la connessione e riprova.")
        traccia, parole, t = [np.zeros(int(.08 * SR))], [], .08
        for (y, w), b in zip(pezzi, frasi):
            parole += [{"text": p["text"], "start": round(p["start"] + t, 3), "end": round(p["end"] + t, 3)} for p in w]
            ultimo = len(b["token"]) - 1
            dopo = max(.06, silenzio_dopo(b["token"][ultimo], b["tono"]) - .12) + b["extra"].get(ultimo, 0.0)  # .12: coda già presente nel blocco
            silenzio = int((dopo if b is not frasi[-1] else .5) * SR)
            traccia += [y, np.zeros(silenzio)]
            t += (len(y) + silenzio) / SR
        grezzo = Path(tmp) / "voce.wav"
        wavfile.write(grezzo, SR, np.concatenate(traccia).astype(np.float32))
        esegui(["ffmpeg", "-y", "-i", grezzo, "-af", f"aformat=channel_layouts=stereo,apad,atrim=0:{t:.4f}", "-ar", SR, "-c:a", "pcm_s16le", cartella / "voice.wav"])
    cue = sottotitoli(parole, lingua=lingua)
    scrivi_json(cartella / "captions.json", {"voice": voce, "lingua": lingua, "duration": round(t, 3), "words": parole, "cues": cue})
    (cartella / "captions.srt").write_text(srt(cue), encoding="utf-8")
    return {"durata": round(t, 2), "parole": len(parole), "parole_al_minuto": round(len(parole) / t * 60), "blocchi": len(frasi), "voce": voce, "lingua": lingua}


def voci(lingua: str) -> list:
    import edge_tts
    try:
        return [v for v in asyncio.run(edge_tts.list_voices()) if v["Locale"].startswith(lingua + "-")]
    except Exception as e:  # rete assente o servizio cambiato
        esci(f"elenco delle voci non disponibile ({type(e).__name__}: {e})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--list", dest="elenco", action="store_true")
    p.add_argument("--samples", dest="prove", type=Path)
    p.add_argument("--extra", nargs="*", default=[])
    p.add_argument("--text", dest="testo", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--voice", dest="voce", default=None)
    p.add_argument("--lang", dest="lingua", help="predefinita: quella del profilo")
    p.add_argument("--pronunciation", dest="pronuncia", type=Path)
    a = p.parse_args()
    try:
        lingua, voce = lingue.scegli(a.lingua, profilo.leggi())
    except ValueError as e:
        esci(str(e))
    if a.elenco:
        for v in voci(lingua):
            print(v["ShortName"], v["Gender"])
    elif a.prove:
        a.prove.mkdir(parents=True, exist_ok=True)
        locale = lingue.LINGUE[lingua][2][:5]  # solo il paese predefinito: l'inglese ha decine di voci
        for v in [v["ShortName"] for v in voci(lingua) if v["Locale"] == locale] + a.extra:
            genera(lingue.LINGUE[lingua][3], a.prove / v, v, {}, lingua)
            esegui(["ffmpeg", "-y", "-i", a.prove / v / "voice.wav", "-b:a", "160k", a.prove / f"{v}.mp3"])
            print(a.prove / f"{v}.mp3")
    elif a.testo and a.out:
        testo = a.testo.read_text(encoding="utf-8").strip()
        if not testo:
            esci(f"{a.testo} è vuoto")
        print(genera(testo, a.out, a.voce or voce, leggi_json(a.pronuncia) if a.pronuncia else {}, lingua))
    else:
        p.error("indica --list, --samples oppure --text con --out")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Fotogramma di riferimento e controlli su thumbnail-prompt.txt e seo.txt.

  vs DATI testi fotogrammi LAVORO           foglio di fotogrammi candidati, con il tempo di ognuno
  vs DATI testi riferimento LAVORO --t 12.5 salva thumbnail-reference.png
  vs DATI testi copertina LAVORO            controlla thumbnail-prompt.txt
  vs DATI testi seo LAVORO                  controlla seo.txt
"""
import argparse
import re
from pathlib import Path

from comune import FPS, esci, esegui, leggi_json, probe, sotto

CAMPI = ["PROMPT", "THUMBNAIL TEXT", "TEXT POSITION, FONT AND COLOR", "COLORS", "WHAT TO AVOID"]
CONCETTO = re.compile(r"^CONCEPT (\d+)( \(RECOMMENDED\))? - FORMAT (16:9, 1920x1080|9:16, 1080x1920)$", re.M)
VOCI_SEO = ["TITLE", "ALTERNATIVE TITLES", "YOUTUBE DESCRIPTION", "CHAPTERS", "HASHTAGS", "MAIN KEYWORD", "SECONDARY KEYWORDS", "YOUTUBE TAGS",
            "TIKTOK CAPTION", "INSTAGRAM CAPTION", "LINKEDIN POST", "SOURCES", "REMINDER"]
# Voci dei file scritti fino alla versione 0.8. Fino alla 0.12 i prompt erano due, italiano e inglese: vale quello inglese.
VECCHIE = {"PROMPT INGLESE": "PROMPT", "TESTO SULLA COPERTINA": "THUMBNAIL TEXT", "POSIZIONE, FONT E COLORE DEL TESTO": "TEXT POSITION, FONT AND COLOR",
           "COLORI": "COLORS", "COSA EVITARE": "WHAT TO AVOID", "TITOLO": "TITLE", "TITOLI ALTERNATIVI": "ALTERNATIVE TITLES", "DESCRIZIONE YOUTUBE": "YOUTUBE DESCRIPTION", "CAPITOLI": "CHAPTERS",
           "HASHTAG": "HASHTAGS", "KEYWORD PRINCIPALE": "MAIN KEYWORD", "KEYWORD SECONDARIE": "SECONDARY KEYWORDS", "TAG YOUTUBE": "YOUTUBE TAGS", "DIDASCALIA TIKTOK": "TIKTOK CAPTION",
           "DIDASCALIA INSTAGRAM": "INSTAGRAM CAPTION", "POST LINKEDIN": "LINKEDIN POST", "FONTI": "SOURCES", "PROMEMORIA": "REMINDER"}
MARKDOWN = re.compile(r"^#{1,6} |\*\*|^```|\]\(http", re.M)


def video_di(lavoro: Path) -> Path:
    f = lavoro / f"video-{leggi_json(lavoro / 'style.json')['formato'].replace(':', 'x')}.mp4"
    if not f.exists():
        esci(f"manca {f}: prima unisci i segmenti")
    return f


def attuale(testo: str) -> str:
    """Il testo con le voci di oggi, anche se il file è stato scritto con quelle vecchie in italiano."""
    testo = re.sub(r"^(?:ITALIAN PROMPT|PROMPT ITALIANO)\n.*?^(?:ENGLISH PROMPT|PROMPT INGLESE)$", "PROMPT", testo, flags=re.M | re.S)
    testo = re.sub(r"^CONCETTO (\d+)(?: \((CONSIGLIATO)\))? - FORMATO ", lambda m: f"CONCEPT {m[1]}{' (RECOMMENDED)' if m[2] else ''} - FORMAT ", testo, flags=re.M)
    return re.sub(r"^(" + "|".join(map(re.escape, VECCHIE)) + r")(?= \(|:|$)", lambda m: VECCHIE[m[1]], testo, flags=re.M)


def sezioni(testo: str, titoli: list) -> dict:
    """Testo sotto ogni titolo scritto da solo su una riga, eventualmente seguito da due punti o da una nota tra parentesi."""
    out, corrente = {}, None
    for riga in attuale(testo).splitlines():
        t = next((x for x in sorted(titoli, key=len, reverse=True) if re.fullmatch(re.escape(x) + r"(?: \([^)]*\))?:?", riga.strip())), None)
        promemoria = "REMINDER" in titoli and riga.startswith("REMINDER:")
        if t or promemoria:
            corrente = t or "REMINDER"
            out[corrente] = [riga.split(":", 1)[1].strip()] if promemoria and not t else []
        elif corrente:
            out[corrente].append(riga)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def controlla_copertina(testo: str, formati: list) -> list:
    testo = attuale(testo)
    errori, blocchi = [], list(CONCETTO.finditer(testo))
    visti = {(m[1], m[3][:4].rstrip(",")) for m in blocchi}
    for n in ("1", "2"):
        for f in formati:
            if (n, f) not in visti:
                errori.append(f"manca CONCEPT {n} - FORMAT {f}")
    if len({m[1] for m in blocchi if m[2]}) != 1:
        errori.append("deve essere (RECOMMENDED) un solo concetto")
    if MARKDOWN.search(testo):
        errori.append("contiene markdown: serve testo semplice")
    for i, m in enumerate(blocchi):
        nome = f"concetto {m[1]} {m[3][:4].rstrip(',')}"
        s = sezioni(testo[m.end():blocchi[i + 1].start() if i + 1 < len(blocchi) else len(testo)], CAMPI)
        for c in CAMPI:
            if not s.get(c):
                errori.append(f"{nome}: manca {c}")
        if len(s.get("THUMBNAIL TEXT", "").split()) > 4:
            errori.append(f"{nome}: il testo supera 4 parole")
        if len(re.findall(r"#[0-9A-Fa-f]{6}\b", s.get("COLORS", ""))) < 2:
            errori.append(f"{nome}: servono almeno 2 codici colore HEX")
        if len(s.get("PROMPT", "").split()) < 40:
            errori.append(f"{nome}: PROMPT troppo breve per funzionare da solo")
        if not re.search(r"\bno (?:text|lettering|words)|without (?:any )?text", s.get("PROMPT", ""), re.I):
            errori.append(f"{nome}: PROMPT non dice che l'immagine è senza scritte (\"no text\")")
    return errori


def secondi(t: str) -> int:
    return sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))


def controlla_seo(testo: str, formato: str, durata: float) -> list:
    s, errori = sezioni(testo, VOCI_SEO), []
    lungo = formato == "16:9"
    for v in VOCI_SEO:
        if not s.get(v) and (v != "CHAPTERS" or lungo):
            errori.append(f"manca {v}")
    if not lungo and s.get("CHAPTERS"):
        errori.append("CHAPTERS va solo nei video 16:9")
    if MARKDOWN.search(testo):
        errori.append("contiene markdown: serve testo semplice")
    if len(s.get("TITLE", "")) > 100:
        errori.append(f"titolo di {len(s['TITLE'])} caratteri: il massimo è 100")
    if len([r for r in s.get("ALTERNATIVE TITLES", "").splitlines() if r.strip()]) != 2:
        errori.append("servono 2 titoli alternativi, uno per riga")
    chiave, desc = s.get("MAIN KEYWORD", "").lower(), s.get("YOUTUBE DESCRIPTION", "")
    if chiave and chiave not in s.get("TITLE", "").lower():
        errori.append("la keyword principale non è nel titolo")
    if chiave and chiave not in " ".join([r for r in desc.splitlines() if r.strip()][:2]).lower():
        errori.append("la keyword principale non è nelle prime due righe della descrizione")
    if len(desc) > 5000:
        errori.append("descrizione oltre 5.000 caratteri")
    if len(s.get("YOUTUBE TAGS", "")) > 500:
        errori.append(f"tag: {len(s['YOUTUBE TAGS'])} caratteri, il massimo è 500")
    if not 3 <= len(re.findall(r"#\w+", s.get("HASHTAGS", ""))) <= 5:
        errori.append("servono da 3 a 5 hashtag")
    if lungo and s.get("CHAPTERS"):
        tempi = [secondi(m) for m in re.findall(r"^(\d+(?::\d\d)+) ", s["CHAPTERS"], re.M)]
        if len(tempi) < 3 or tempi[0] != 0 or any(b - a < 10 for a, b in zip(tempi, tempi[1:])) or tempi[-1] > durata - 10:
            errori.append("capitoli: almeno 3, il primo a 0:00, distanti almeno 10 secondi, dentro la durata del video")
    if not re.search(r"https?://", s.get("SOURCES", "")):
        errori.append("SOURCES senza link")
    return errori


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("azione", choices=["fotogrammi", "riferimento", "copertina", "seo"])
    p.add_argument("lavoro", type=Path)
    p.add_argument("--t", type=float)
    a = p.parse_args()
    lavoro, stile = a.lavoro.resolve(), leggi_json(a.lavoro / "style.json")
    if a.azione == "fotogrammi":
        from giudica import foglio
        v = video_di(lavoro)
        d = probe(v)["durata"]
        n = 24
        foglio(v, [round(d * (i + .5) / n, 2) for i in range(n)], sotto(lavoro, "thumbnail-candidates.jpg"), 6, 320 if stile["formato"] == "9:16" else 560)
        print(sotto(lavoro, "thumbnail-candidates.jpg"))
        return
    if a.azione == "riferimento":
        v = video_di(lavoro)
        if a.t is None or not 0 <= a.t < probe(v)["durata"]:
            esci("indica con --t un secondo dentro il video")
        out = sotto(lavoro, "thumbnail-reference.png")
        esegui(["ffmpeg", "-y", "-i", v, "-vf", f"select=eq(n\\,{round(a.t * FPS)}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", "-frames:v", "1", out])
        print(out)
        return
    f = sotto(lavoro, "thumbnail-prompt.txt" if a.azione == "copertina" else "seo.txt")
    if not f.exists():
        esci(f"manca {f}")
    testo = f.read_text(encoding="utf-8")
    errori = controlla_copertina(testo, [stile["formato"]]) if a.azione == "copertina" else controlla_seo(testo, stile["formato"], probe(video_di(lavoro))["durata"])
    for e in errori:
        print(f"ERRORE {e}")
    print("OK" if not errori else f"{len(errori)} da correggere in {f}")
    raise SystemExit(bool(errori))


if __name__ == "__main__":
    main()

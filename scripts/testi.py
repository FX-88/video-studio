#!/usr/bin/env python3
"""Fotogramma di riferimento e controlli su copertina-prompt.txt e seo.txt.

  vs DATI testi fotogrammi LAVORO           foglio di fotogrammi candidati, con il tempo di ognuno
  vs DATI testi riferimento LAVORO --t 12.5 salva copertina-riferimento.png
  vs DATI testi copertina LAVORO            controlla copertina-prompt.txt
  vs DATI testi seo LAVORO                  controlla seo.txt
"""
import argparse
import re
from pathlib import Path

from comune import FPS, esci, esegui, leggi_json, probe

CAMPI = ["PROMPT ITALIANO", "PROMPT INGLESE", "TESTO SULLA COPERTINA", "POSIZIONE, FONT E COLORE DEL TESTO", "COLORI", "COSA EVITARE"]
CONCETTO = re.compile(r"^CONCETTO (\d+)( \(CONSIGLIATO\))? - FORMATO (16:9, 1920x1080|9:16, 1080x1920)$", re.M)
VOCI_SEO = ["TITOLO", "TITOLI ALTERNATIVI", "DESCRIZIONE YOUTUBE", "CAPITOLI", "HASHTAG", "KEYWORD PRINCIPALE", "KEYWORD SECONDARIE", "TAG YOUTUBE",
            "DIDASCALIA TIKTOK", "DIDASCALIA INSTAGRAM", "POST LINKEDIN", "FONTI", "PROMEMORIA"]
MARKDOWN = re.compile(r"^#{1,6} |\*\*|^```|\]\(http", re.M)


def video_di(lavoro: Path) -> Path:
    f = lavoro / f"video-{leggi_json(lavoro / 'style.json')['formato'].replace(':', 'x')}.mp4"
    if not f.exists():
        esci(f"manca {f}: prima unisci i segmenti")
    return f


def sezioni(testo: str, titoli: list) -> dict:
    """Testo sotto ogni titolo scritto da solo su una riga, eventualmente seguito da due punti o da una nota tra parentesi."""
    out, corrente = {}, None
    for riga in testo.splitlines():
        t = next((x for x in sorted(titoli, key=len, reverse=True) if re.fullmatch(re.escape(x) + r"(?: \([^)]*\))?:?", riga.strip())), None)
        promemoria = "PROMEMORIA" in titoli and riga.startswith("PROMEMORIA:")
        if t or promemoria:
            corrente = t or "PROMEMORIA"
            out[corrente] = [riga.split(":", 1)[1].strip()] if promemoria and not t else []
        elif corrente:
            out[corrente].append(riga)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def controlla_copertina(testo: str, formati: list) -> list:
    errori, blocchi = [], list(CONCETTO.finditer(testo))
    visti = {(m[1], m[3][:4].rstrip(",")) for m in blocchi}
    for n in ("1", "2"):
        for f in formati:
            if (n, f) not in visti:
                errori.append(f"manca CONCETTO {n} - FORMATO {f}")
    if len({m[1] for m in blocchi if m[2]}) != 1:
        errori.append("deve essere (CONSIGLIATO) un solo concetto")
    if MARKDOWN.search(testo):
        errori.append("contiene markdown: serve testo semplice")
    for i, m in enumerate(blocchi):
        nome = f"concetto {m[1]} {m[3][:4].rstrip(',')}"
        s = sezioni(testo[m.end():blocchi[i + 1].start() if i + 1 < len(blocchi) else len(testo)], CAMPI)
        for c in CAMPI:
            if not s.get(c):
                errori.append(f"{nome}: manca {c}")
        if len(s.get("TESTO SULLA COPERTINA", "").split()) > 4:
            errori.append(f"{nome}: il testo supera 4 parole")
        if len(re.findall(r"#[0-9A-Fa-f]{6}\b", s.get("COLORI", ""))) < 2:
            errori.append(f"{nome}: servono almeno 2 codici colore HEX")
        for lingua, frase in (("PROMPT ITALIANO", r"senza (?:alcuna )?(?:scritt|test)"), ("PROMPT INGLESE", r"\bno (?:text|lettering|words)|without (?:any )?text")):
            if len(s.get(lingua, "").split()) < 40:
                errori.append(f"{nome}: {lingua} troppo breve per funzionare da solo")
            if not re.search(frase, s.get(lingua, ""), re.I):
                errori.append(f"{nome}: {lingua} non dice che l'immagine è senza scritte")
    return errori


def secondi(t: str) -> int:
    return sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))


def controlla_seo(testo: str, formato: str, durata: float) -> list:
    s, errori = sezioni(testo, VOCI_SEO), []
    lungo = formato == "16:9"
    for v in VOCI_SEO:
        if not s.get(v) and (v != "CAPITOLI" or lungo):
            errori.append(f"manca {v}")
    if not lungo and s.get("CAPITOLI"):
        errori.append("CAPITOLI va solo nei video 16:9")
    if MARKDOWN.search(testo):
        errori.append("contiene markdown: serve testo semplice")
    if len(s.get("TITOLO", "")) > 100:
        errori.append(f"titolo di {len(s['TITOLO'])} caratteri: il massimo è 100")
    if len([r for r in s.get("TITOLI ALTERNATIVI", "").splitlines() if r.strip()]) != 2:
        errori.append("servono 2 titoli alternativi, uno per riga")
    chiave, desc = s.get("KEYWORD PRINCIPALE", "").lower(), s.get("DESCRIZIONE YOUTUBE", "")
    if chiave and chiave not in s.get("TITOLO", "").lower():
        errori.append("la keyword principale non è nel titolo")
    if chiave and chiave not in " ".join([r for r in desc.splitlines() if r.strip()][:2]).lower():
        errori.append("la keyword principale non è nelle prime due righe della descrizione")
    if len(desc) > 5000:
        errori.append("descrizione oltre 5.000 caratteri")
    if len(s.get("TAG YOUTUBE", "")) > 500:
        errori.append(f"tag: {len(s['TAG YOUTUBE'])} caratteri, il massimo è 500")
    if not 3 <= len(re.findall(r"#\w+", s.get("HASHTAG", ""))) <= 5:
        errori.append("servono da 3 a 5 hashtag")
    if lungo and s.get("CAPITOLI"):
        tempi = [secondi(m) for m in re.findall(r"^(\d+(?::\d\d)+) ", s["CAPITOLI"], re.M)]
        if len(tempi) < 3 or tempi[0] != 0 or any(b - a < 10 for a, b in zip(tempi, tempi[1:])) or tempi[-1] > durata - 10:
            errori.append("capitoli: almeno 3, il primo a 0:00, distanti almeno 10 secondi, dentro la durata del video")
    if not re.search(r"https?://", s.get("FONTI", "")):
        errori.append("FONTI senza link")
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
        foglio(v, [round(d * (i + .5) / n, 2) for i in range(n)], lavoro / "copertina-candidati.jpg", 6, 320 if stile["formato"] == "9:16" else 560)
        print(lavoro / "copertina-candidati.jpg")
        return
    if a.azione == "riferimento":
        v = video_di(lavoro)
        if a.t is None or not 0 <= a.t < probe(v)["durata"]:
            esci("indica con --t un secondo dentro il video")
        out = lavoro / "copertina-riferimento.png"
        esegui(["ffmpeg", "-y", "-i", v, "-vf", f"select=eq(n\\,{round(a.t * FPS)}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24", "-frames:v", "1", out])
        print(out)
        return
    f = lavoro / ("copertina-prompt.txt" if a.azione == "copertina" else "seo.txt")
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

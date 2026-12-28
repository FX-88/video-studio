#!/usr/bin/env python3
"""Motore "cutout": personaggi piatti ritagliati, ambienti a strati, etichette e fumetti. Usa il kit growkaz-cutout-tales.

  ritagli.py CARTELLA N prova  sheet.jpg
  ritagli.py CARTELLA N finale video.mp4 [--clean]

Lo chiama render.py quando style.json ha "motore": "cutout". La scena è scene/seg-NN.py con una funzione scena(R); vedi Ritagli e modelli/cutout.md.
La tavola è sempre quella originale, 1920x1080. In 9:16 se ne vede la fascia centrale, larga 608 e ingrandita: personaggi e scritte restano grandi.
"""
import argparse
import importlib.util
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

try:
    import cairo
except ImportError:
    sys.exit("motore cutout non installato: esegui prima  vs DATI stili cutout")
from PIL import Image

KIT = Path(__file__).resolve().parent.parent / "vendor/cutout-tales/skills/growkaz-cutout-tales"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render import locali, righe_corte  # noqa: E402  # prima del kit, che ha un suo render.py
sys.path[1:1] = [str(KIT / "scripts"), str(KIT / "examples")]
sys.dont_write_bytecode = True
os.environ["TIMING"] = str(KIT / "examples/sample_timing.json")  # gli esempi lo leggono appena importati
import engine as kit  # noqa: E402
import dustwater_western as western  # noqa: E402
import money_explainer as spiega  # noqa: E402
from audio import istante  # noqa: E402
from comune import FORMATI, FPS, leggi_json  # noqa: E402

C, CAST, MOODS = spiega.C, kit.CAST, kit.MOODS
SFONDI = {**spiega.SETS, "town": western.town, "camp": western.camp, "sunset": western.sil_bg}
CENTRO = kit.W / 2


class Tela(cairo.Context):
    """Contesto che annota dove finiscono le scritte, in pixel del video: serve ai controlli della prova."""
    scritte = None

    def show_text(self, testo):
        if self.scritte is not None and testo.strip():
            e, (x, y) = kit.te(self, testo), self.get_current_point()
            angoli = [self.user_to_device(x + e.x_bearing + dx, y + e.y_bearing + dy) for dx in (0, e.width) for dy in (0, e.height)]
            xs, ys = [a for a, _ in angoli], [b for _, b in angoli]
            self.scritte.append((testo, min(xs), min(ys), max(xs), max(ys)))
        super().show_text(testo)


class Ritagli:
    """Una scena: inquadrature in ordine. Tutti i tempi sono secondi del segmento, anche nei gesti dei personaggi e nelle scritte."""

    def __init__(self, seg: dict, parole: list, formato: str):
        self.w, self.h = FORMATI[formato]
        self.k = self.h / kit.H
        meta = self.w / self.k / 2
        self.sx, self.dx = CENTRO - meta, CENTRO + meta  # bordi visibili della tavola
        self.basso = 735 if formato == "9:16" else 860    # sotto ci sono i sottotitoli
        self.durata = seg["fotogrammi"] / FPS
        self._seg, self._parole, self.lista = seg, parole, []

    def quando(self, parola: str, n: int = 1) -> float:
        """Secondo del segmento in cui la voce dice quella parola (n: quale volta). Con la maiuscola trova solo maiuscole."""
        return istante({"parola": parola, "n": n}, self._seg, self._parole) - self._seg["inizio"]

    def inquadratura(self, da: float, sfondo, personaggi=(), sopra=None, davanti=None, centro: float = CENTRO, zoom=(1.02, 1.14), stacco: bool = False, **opzioni):
        """sfondo: un nome di SFONDI o una funzione (c, t). sopra(c, t): scritte e icone. davanti(c, t): oggetti davanti ai personaggi.
        centro: quale x dell'ambiente sta al centro. opzioni: quelle dell'ambiente, ad esempio mood="night"."""
        if (da != 0) if not self.lista else (da <= self.lista[-1]["da"]):
            raise ValueError(f"inquadratura {len(self.lista) + 1}: la prima inizia a 0 e le altre in ordine (qui {da:.2f})")
        if da >= self.durata:
            raise ValueError(f"inquadratura {len(self.lista) + 1}: inizia a {da:.2f} s, dopo la fine")
        if isinstance(sfondo, str) and sfondo not in SFONDI:
            raise ValueError(f"ambiente sconosciuto: {sfondo}. Ammessi: {', '.join(SFONDI)}, oppure una funzione (c, t)")
        for p in personaggi:
            if p["n"] not in CAST:
                raise ValueError(f"personaggio sconosciuto: {p['n']}. Aggiungilo a CAST in drawings.py")
        self.lista.append(dict(da=da, sfondo=SFONDI.get(sfondo, sfondo) if isinstance(sfondo, str) else sfondo, personaggi=list(personaggi), sopra=sopra,
                               davanti=davanti, centro=centro, zoom=zoom, stacco=stacco, opzioni=opzioni))

    def fumetto(self, c, t, personaggio, da, al, testo, dx=0, dy=-130, pensa=False, size=30, largo=None):
        """Battuta sopra la testa del personaggio, tenuta dentro l'inquadratura."""
        largo = largo or (380 if self.w < self.h else 560)
        righe = kit.wrap(c, testo, size, largo)
        kit.font(c, size)
        meta = max(kit.te(c, r).x_advance for r in righe) / 2 + 40 + 30
        x, y = personaggio["x"], spiega.head_y(personaggio) - 40
        bx = kit.clamp(x + dx, self.sx + meta, self.dx - meta)
        by = max(60 + len(righe) * size * .65, y + dy)
        kit.bubble(c, t, da, al, bx, by, testo, tip=(x - bx, y - by - 20), size=size, maxw=largo, think=pensa)

    # fotogrammi
    def _fine(self, i: int) -> float:
        return self.lista[i + 1]["da"] if i + 1 < len(self.lista) else self.durata

    def fotogramma(self, t: float, sottotitoli: list, scritte: list | None = None) -> cairo.ImageSurface:
        foglio = cairo.ImageSurface(cairo.FORMAT_RGB24, self.w, self.h)
        c = Tela(foglio)
        i = max(n for n, q in enumerate(self.lista) if q["da"] <= t)
        q, da, al = self.lista[i], self.lista[i]["da"], self._fine(i)
        z = kit.lerp(*q["zoom"], kit.ease((t - da) / (al - da)))

        def camera(profondita):
            s = 1 + (z - 1) * profondita
            c.translate(CENTRO, kit.H * .55); c.scale(s, s); c.translate(-CENTRO - min(t - da, 5) * 5 * profondita, -kit.H * .55)

        c.save(); c.scale(self.k, self.k); c.translate(-self.sx, 0)
        c.save(); camera(.6); c.translate(CENTRO - q["centro"], 0); q["sfondo"](c, t, **q["opzioni"]); c.restore()
        c.save(); camera(1)
        for n, p in enumerate(q["personaggi"]):
            c.save(); spiega.draw_char(c, p, t, t, n + int(p["x"])); c.restore()
        if q["davanti"]:
            q["davanti"](c, t)
        c.restore()
        umore = MOODS.get(q["opzioni"].get("mood"), MOODS["dusk"])
        kit.dust(c, t, umore["dust"]); kit.vignette(c, .6)
        if q["sopra"]:
            c.scritte = scritte
            c.save(); camera(.85); q["sopra"](c, t); c.restore()
            c.scritte = None
        # Passaggio breve e appena scurito tra un'inquadratura e l'altra, mai all'inizio o alla fine del segmento: lì il taglio lo decide il montaggio.
        buio = 0 if i == 0 or q["stacco"] else 1 - kit.ease((t - da) / .12)
        if i + 1 < len(self.lista) and not self.lista[i + 1]["stacco"]:
            buio = max(buio, kit.ease((t - (al - .1)) / .1))
        if buio > 0:
            c.set_source_rgba(0, 0, 0, buio * .5); c.paint()
        c.restore()
        self._sottotitolo(c, t, sottotitoli)
        return foglio

    def _sottotitolo(self, c, t, sottotitoli):
        cue = next((s for s in sottotitoli if s["start"] <= t < s["end"]), None)
        if not cue:
            return
        parole, alto = [w["text"].upper() for w in cue["words"]], self.w < self.h
        attiva = sum(t >= w["start"] for w in cue["words"]) - 1
        size, spazio = 74 if alto else 58, .3
        misura = lambda: [kit.te(c, p).x_advance for p in parole]
        kit.font(c, size)
        largo = sum(misura()) + spazio * size * (len(parole) - 1)
        massimo = self.w - (240 if alto else 120)  # in verticale a destra ci sono i pulsanti delle app
        if largo > massimo:
            size *= massimo / largo
            kit.font(c, size)
        lati = misura()
        x, y = (self.w - sum(lati) - spazio * size * (len(parole) - 1)) / 2, 1400 if alto else 960
        for n, (p, l) in enumerate(zip(parole, lati)):
            c.move_to(x, y); c.text_path(p)
            c.set_source_rgb(0, 0, 0); c.set_line_width(size * .2); c.set_line_join(1); c.stroke_preserve()
            c.set_source_rgb(*((1, .84, .2) if n == attiva else (1, 1, 1))); c.fill()
            x += l + spazio * size

    # controlli
    def controlla(self, t: float, scritte: list) -> list:
        """Scritte fuori dall'inquadratura, sui sottotitoli o sopra un volto, nel fotogramma t."""
        q, out = self.lista[max(n for n, q in enumerate(self.lista) if q["da"] <= t)], []
        X = lambda x: (x - self.sx) * self.k
        volti = [(X(p["x"] - 48 * p["s"]), (spiega.head_y(p) + 10 * p["s"]) * self.k, X(p["x"] + 48 * p["s"]), (spiega.head_y(p) + 90 * p["s"]) * self.k, p["n"]) for p in q["personaggi"]]
        for testo, x0, y0, x1, y1 in scritte:
            if x0 < 8 or y0 < 8 or x1 > self.w - 8:
                out.append(f"\"{testo}\" esce dall'inquadratura")
            elif y1 > self.basso * self.k:
                out.append(f"\"{testo}\" finisce sotto y {self.basso}, dove ci sono i sottotitoli")
            out += [f"\"{testo}\" copre il volto di {nome}" for a, b, c, d, nome in volti if x0 < c and x1 > a and y0 < d and y1 > b]
        return out


def carica(cartella: Path, n: int) -> tuple:
    seg = next(s for s in leggi_json(cartella / "segments.json") if s["numero"] == n)
    cap, stile = leggi_json(cartella / "captions.json"), leggi_json(cartella / "style.json")
    # Poppins, il font originale, spesso non c'è: su Mac se ne usa uno di sistema simile, su Linux sceglie fontconfig.
    scelto = stile.get("font")
    kit.FONT = scelto if scelto not in (None, "", "nessuno") else os.environ.get("GROWKAZ_FONT") or ("Arial Rounded MT Bold" if platform.system() == "Darwin" else "Poppins")
    f = cartella / f"scene/seg-{n:02d}.py"
    sys.path.insert(0, str(f.parent))  # scene/drawings.py: personaggi e ambienti condivisi
    spec = importlib.util.spec_from_file_location(f"seg{n}", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    R = Ritagli(seg, cap["words"], stile["formato"])
    m.scena(R)
    if not R.lista:
        raise ValueError("la scena è vuota")
    return R, locali(righe_corte(cap, stile["formato"]), seg["inizio"], seg["fine"]), seg["fotogrammi"]


def immagine(foglio: cairo.ImageSurface) -> Image.Image:
    return Image.frombuffer("RGBA", (foglio.get_width(), foglio.get_height()), bytes(foglio.get_data()), "raw", "BGRA", foglio.get_stride(), 1).convert("RGB")


def prova(R: Ritagli, cue: list, fotogrammi: int, out: Path) -> tuple:
    q, alto = max(6, round(fotogrammi / FPS / 1.5)), R.w < R.h
    tempi = [round(i * (fotogrammi - 1) / (q - 1)) / FPS for i in range(q)]
    larghezza, colonne, pezzi, problemi = (300, 6, [], []) if alto else (480, 4, [], [])
    for t in tempi:
        pezzi.append(immagine(R.fotogramma(t, cue)).resize((larghezza, round(larghezza * R.h / R.w)), Image.Resampling.LANCZOS))
    for i in range(0, fotogrammi, 6):  # le scritte si controllano più fitte dei fotogrammi del foglio
        scritte = []
        R.fotogramma(i / FPS, [], scritte)
        problemi += [p for p in R.controlla(i / FPS, scritte)]
    a = pezzi[0].height
    foglio = Image.new("RGB", (colonne * (larghezza + 6), -(-q // colonne) * (a + 6)), (40, 40, 40))
    for i, im in enumerate(pezzi):
        foglio.paste(im, (i % colonne * (larghezza + 6), i // colonne * (a + 6)))
    foglio.save(out, quality=90)
    return tempi, list(dict.fromkeys(problemi))


def finale(R: Ritagli, cue: list, fotogrammi: int, out: Path):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{R.w}x{R.h}", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt601:out_range=pc,format=yuvj420p", "-colorspace", "bt470bg", "-color_range", "pc",  # come i segmenti di explainer-video
                           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-video_track_timescale", "15360", str(out)], stdin=subprocess.PIPE)
    for i in range(fotogrammi):
        ff.stdin.write(R.fotogramma(i / FPS, cue).get_data())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg non riuscito")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cartella", type=Path); a.add_argument("n", type=int); a.add_argument("azione", choices=["prova", "finale"]); a.add_argument("out", type=Path); a.add_argument("--clean", dest="puliti", action="store_true")
    a = a.parse_args()
    R, cue, fotogrammi = carica(a.cartella.resolve(), a.n)
    tempi, problemi = [], []
    if a.azione == "finale":
        finale(R, [] if a.puliti else cue, fotogrammi, a.out)
    else:
        tempi, problemi = prova(R, cue, fotogrammi, a.out)
    print(json.dumps({"problemi": problemi, "tempi": tempi}, ensure_ascii=False))


if __name__ == "__main__":
    sys.modules["ritagli"] = sys.modules["__main__"]  # le scene importano questo stesso modulo, non una seconda copia
    main()

#!/usr/bin/env python3
"""Motore "lavagna": omini e schemi disegnati un tratto alla volta su fondo bianco. Usa il kit B9 di stickman-video-director.

  lavagna.py CARTELLA N prova  sheet.jpg
  lavagna.py CARTELLA N finale video.mp4 [--clean]

Lo chiama render.py quando style.json ha "motore": "whiteboard". La scena è scene/seg-NN.py con una funzione scena(L); vedi Lavagna.
"""
import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw

SKILL = Path(__file__).resolve().parent.parent / "vendor/stickman-director/skills/directing-stickman-videos"
sys.path[:0] = [str(Path(__file__).resolve().parent), str(SKILL / "scripts")]
import b9_sketch_kit as kit  # noqa: E402
from audio import istante  # noqa: E402
from b9_check_stroke_schedule import check_schedule  # noqa: E402
from comune import FORMATI, FPS, leggi_json  # noqa: E402

NERO, ROSSO, GRIGIO = kit.INK, kit.RED, kit.GRAY
K, SS = 1.5, 2  # la tavola ha il lato lungo di 1280 unità; si disegna al doppio e si riduce
CURSORE = int(K * SS)  # il kit vuole un intero


# ---------------------------------------------------------------- lettere mancanti nell'alfabeto originale
def _segni() -> dict:
    """Accenti (centrati in x=0, sopra una minuscola) e simboli assenti: il kit copre solo l'inglese."""
    arco = lambda cx, cy, rx, ry, a, b, n=10: [list(p) for p in kit.arc_pts(cx, cy, rx, ry, a, b, n)]
    accenti = {"\u0300": [[[-.11, .07], [.07, .23]]], "\u0301": [[[.11, .07], [-.07, .23]]], "\u0302": [[[-.13, .23], [0, .08], [.13, .23]]],
               "\u0303": [[[-.15, .19], [-.07, .12], [.07, .19], [.15, .12]]], "\u0308": [arco(-.1, .15, .025, .025, 0, 360, 6), arco(.1, .15, .025, .025, 0, 360, 6)],
               "\u030a": [arco(0, .15, .07, .07, 0, 360)], "\u0327": [[[0, 1.0], [.05, 1.09], [-.05, 1.17]]]}
    simboli = {"(": ([arco(.34, .5, .24, .62, 235, 125)], .4), ")": ([arco(.02, .5, .24, .62, -55, 55)], .4), "°": ([arco(.16, .14, .11, .12, 0, 360)], .4),
               "=": ([[[.06, .46], [.5, .46]], [[.06, .68], [.5, .68]]], .62), "€": ([arco(.42, .5, .34, .48, -50, -310, 14), [[0, .42], [.46, .42]], [[0, .6], [.42, .6]]], .82),
               "<": ([[[.46, .42], [.08, .64], [.46, .86]]], .56), ">": ([[[.08, .42], [.46, .64], [.08, .86]]], .56),
               "×": ([[[.08, .42], [.48, .86]], [[.48, .42], [.08, .86]]], .6)}
    return {"accenti": accenti, "simboli": simboli}


def glifo(ch: str, base: dict | None = None) -> tuple:
    """(tratti, larghezza) di un carattere, componendo lettera e accento quando serve. base: alfabeto di partenza, di norma quello dei sottotitoli."""
    base, seg = base or kit._letters(), _segni()
    if ch in base:
        return base[ch]
    if ch in seg["simboli"]:
        return seg["simboli"][ch]
    if ch == ";":
        return [base[":"][0][0], *base[","][0]], base[":"][1]
    if ch in "¿¡":
        tratti, largo = base["?" if ch == "¿" else "!"]
        return [[[largo - x, 1.2 - y] for x, y in t] for t in tratti], largo
    parti = unicodedata.normalize("NFD", ch)
    if len(parti) != 2 or parti[0] not in base or parti[1] not in seg["accenti"]:
        raise ValueError(f"il carattere {ch!r} non si può scrivere a mano: usa parole o cifre")
    lettera, accento = parti
    tratti, largo = base[lettera]
    if lettera == "i" and accento != "\u0327":
        tratti = [t for t in tratti if min(y for _, y in t) > .3]  # senza il puntino
    xs = [x for t in tratti for x, _ in t]
    centro, su = (min(xs) + max(xs)) / 2, -.3 if lettera.isupper() and accento != "\u0327" else 0
    return [*tratti, *[[[centro + x, y + su] for x, y in t] for t in seg["accenti"][accento]]], largo


def curva(punti: list, passi: int = 8) -> list:
    """Linea morbida che passa per tutti i punti (Catmull-Rom). Se il primo e l'ultimo coincidono, si chiude senza spigolo."""
    if len(punti) < 3:
        return punti
    chiusa = math.dist(punti[0], punti[-1]) < 1
    p = [punti[-2] if chiusa else punti[0], *punti, punti[1] if chiusa else punti[-1]]
    out = [punti[0]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(1, passi + 1):
            t = k / passi
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t ** 2 + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out


def pulisci(testo: str) -> str:
    for a, b in {"…": "...", "«": '"', "»": '"', "„": '"', "“": '"', "”": '"', "’": "'", "‘": "'", "–": "-", "—": "-", "ß": "ss", "œ": "oe", "Œ": "OE", "æ": "ae", "Æ": "AE", "&": "+", "\u00a0": " ", "\u202f": " "}.items():
        testo = testo.replace(a, b)
    return testo


def _etichetta(ch: str) -> tuple:
    if ch in _STAMPATELLO or ch == " ":
        return _originale(ch)
    tratti, largo = glifo(ch, {**kit._letters(), **{c: _originale(c)[::-1] for c in _STAMPATELLO}})
    return largo, [[tuple(p) for p in t] for t in tratti]


_originale = kit.build_rounded_glyph
_STAMPATELLO = {c for c in map(chr, range(33, 127)) if _originale(c)[1]}  # le altre il kit le lascia bianche
kit.build_rounded_glyph = _etichetta  # il kit la cerca per nome: così l'originale resta intatto


for _tratti, _ in kit._letters().values():  # i puntini dell'alfabeto sono segmenti di lunghezza quasi nulla: non si vedrebbero
    for _k, _t in enumerate(_tratti):
        _x, _y = [p[0] for p in _t], [p[1] for p in _t]
        if max(_x) - min(_x) < .06 and max(_y) - min(_y) < .06:
            _tratti[_k] = [list(p) for p in kit.arc_pts(sum(_x) / len(_x), sum(_y) / len(_y), .03, .03, 0, 360, 6)]


# ---------------------------------------------------------------- scena
# Posizioni delle articolazioni in frazioni dell'altezza; x verso destra, y verso l'alto dai piedi.
_GAMBE = [[(0, .42), (-.05, .21), (-.09, 0), (-.13, 0)], [(0, .42), (.05, .21), (.09, 0), (.13, 0)]]
POSE = {
    "fermo": [[(0, .68), (-.10, .55), (-.12, .40)], [(0, .68), (.10, .55), (.12, .40)]],
    "saluta": [[(0, .68), (-.10, .55), (-.12, .40)], [(0, .68), (.14, .72), (.20, .90)]],
    "indica": [[(0, .68), (-.10, .55), (-.05, .43)], [(0, .68), (.15, .67), (.30, .70)]],
    "pensa": [[(0, .68), (-.12, .56), (.03, .52)], [(0, .68), (.13, .56), (.07, .72)]],
    "esulta": [[(0, .68), (-.13, .78), (-.18, .96)], [(0, .68), (.13, .78), (.18, .96)]],
    "tiene": [[(0, .68), (.06, .55), (.22, .56)], [(0, .68), (.12, .60), (.24, .62)]],
}


class Lavagna:
    """Una sola penna: ogni tratto comincia quando finisce il precedente. Tavola 1280x720 (16:9) o 720x1280 (9:16), origine in alto a sinistra."""

    def __init__(self, seg: dict, parole: list, formato: str):
        self.W, self.H = (720, 1280) if formato == "9:16" else (1280, 720)
        self.basso = 870 if formato == "9:16" else 620  # sotto ci sono i sottotitoli
        self.durata = seg["fotogrammi"] / FPS
        self._seg, self._parole, self.tratti, self.pagine, self.mosse, self.avvisi = seg, parole, [], [], [], []
        self._testi = []

    # tempo
    def quando(self, parola: str, n: int = 1) -> float:
        """Secondo del segmento in cui la voce dice quella parola (n: quale volta). Con la maiuscola trova solo maiuscole."""
        return istante({"parola": parola, "n": n}, self._seg, self._parole) - self._seg["inizio"]

    def pagina(self, t: float):
        """Foglio nuovo dal secondo t. Con t negativo i primi tratti risultano già disegnati all'inizio."""
        if self.pagine and self.penna.t > t + .05:
            self.avvisi.append(f"pagina a {t:.2f} s: la precedente finisce di disegnarsi a {self.penna.t:.2f} s, quindi alcuni tratti si perdono")
        if self.pagine and t <= self.pagine[-1]:
            raise ValueError(f"pagina a {t:.2f} s: non segue la precedente")
        self.pagine.append(t)
        self.penna = kit.SerialPen(self.tratti, len(self.pagine), t)

    def al(self, t: float):
        """Aspetta il secondo t prima del prossimo tratto."""
        if self.penna.t > t + .3:
            self.avvisi.append(f"a {t:.2f} s la penna è in ritardo di {self.penna.t - t:.2f} s: disegna meno, o più in fretta, prima di quel punto")
        self.penna.advance_to(t)

    # disegno
    def tratto(self, gruppo: str, punti: list, durata: float, colore=NERO, ruolo: str = "object", morbida: bool = False):
        """Linea che passa per i punti; morbida la rende curva. ruolo: contour, scenery, object, detail, fine."""
        self.penna.add_path(gruppo, curva(punti) if morbida else punti, durata, color=colore, role=ruolo)

    def cerchio(self, gruppo: str, x: float, y: float, r: float, durata: float, ry: float | None = None, colore=NERO, ruolo: str = "object"):
        self.tratto(gruppo, kit.make_circle(x, y, r, ry, seed=len(self.tratti)), durata, colore, ruolo)

    def freccia(self, gruppo: str, a: tuple, b: tuple, durata: float, colore=NERO):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        punta = [(b[0] - 20 * math.cos(ang + s), b[1] - 20 * math.sin(ang + s)) for s in (.5, -.5)]
        self.tratto(gruppo, [a, b], durata * .7, colore, "detail")
        self.tratto(gruppo, [punta[0], b, punta[1]], durata * .3, colore, "detail")

    def scrivi(self, gruppo: str, testo: str, x: float, y: float, altezza: float, durata: float, colore=NERO, sinistra: bool = False):
        """Testo a mano: y è il bordo alto delle maiuscole, x il centro (o il bordo sinistro)."""
        testo = pulisci(testo)
        largo = kit.layout_rounded_text(testo, 0, 0, altezza)[0]
        self.penna.add_label(gruppo, testo, x if sinistra else x - largo / 2, y, altezza, durata, color=colore, width=max(2.25, altezza * .085))
        if altezza < 24:
            self.avvisi.append(f"\"{testo}\": alto {altezza}, su un telefono si legge da 24 in su")

    def omino(self, gruppo: str, x: float, y: float, altezza: float, durata: float, posa: str | list = "fermo", volto: str = "neutro", verso: int = 1, colore=NERO):
        """Omino con i piedi in (x, y). posa: un nome di POSE o le due braccia come liste di (x, y); volto: neutro, felice, triste, sorpreso; verso -1 lo gira."""
        P = lambda p: (x + verso * p[0] * altezza, y - p[1] * altezza)
        r, cx, cy = altezza * .115, x, y - altezza * .855
        occhi = [[(cx + s * r * .36 - 1.5, cy - r * .12), (cx + s * r * .36 + 1.5, cy + r * .1)] for s in (-1, 1)]
        bocca = {"neutro": [(cx - r * .3, cy + r * .42), (cx + r * .3, cy + r * .42)], "felice": kit.arc_pts(cx, cy + r * .2, r * .42, r * .36, 160, 20, 8),
                 "triste": kit.arc_pts(cx, cy + r * .72, r * .4, r * .32, 200, 340, 8), "sorpreso": kit.arc_pts(cx, cy + r * .45, r * .15, r * .2, 0, 360, 8)}[volto]
        linee = [(kit.make_circle(cx, cy, r, seed=len(self.tratti)), "contour"), ([P((0, .74)), P((0, .42))], "contour"),
                 *[([P(p) for p in g], "contour") for g in _GAMBE], *[([P(p) for p in b], "contour") for b in (POSE[posa] if isinstance(posa, str) else posa)],
                 *[(o, "detail") for o in occhi], (bocca, "detail")]
        lunghi = [max(12.0, sum(math.dist(a, b) for a, b in zip(l, l[1:]))) for l, _ in linee]
        netto = max(.3, durata - .03 * len(linee))
        for (l, ruolo), n in zip(linee, lunghi):
            self.tratto(gruppo, l, netto * n / sum(lunghi), colore, ruolo)

    def sposta(self, gruppo: str, dx: float, dy: float, durata: float = .8):
        """Seleziona un gruppo già disegnato e lo trascina, con riquadro e cursore. Intanto la penna sta ferma."""
        if not any(s["gid"] == gruppo and s["scene"] == len(self.pagine) for s in self.tratti):
            raise ValueError(f"sposta: in questa pagina non c'è \"{gruppo}\"")
        t = self.penna.t
        self.mosse.append({"pagina": len(self.pagine), "gruppo": gruppo, "da": t + .2, "al": t + .2 + durata, "fine": t + .4 + durata, "dx": dx, "dy": dy, "inizio": t})
        self.penna.advance_to(t + .4 + durata)

    # controlli
    def problemi(self) -> list:
        out = []
        if not self.tratti:
            return ["la scena è vuota"]
        if self._seg["numero"] == 1 and self.tratti[0]["end"] > 0:
            out.append("il video inizia con il foglio vuoto: usa pagina(-1.5), così un disegno forte c'è già al primo fotogramma")
        if check_schedule(self.tratti)["status"] != "pass":
            out.append("due tratti si disegnano nello stesso momento")
        if self.penna.t > self.durata + .05:
            out.append(f"il disegno finisce a {self.penna.t:.2f} s, il segmento a {self.durata:.2f} s")
        for gruppo in dict.fromkeys((s["scene"], s["gid"]) for s in self.tratti):
            x0, y0, x1, y1 = self.riquadro(*gruppo, self.durata)
            if x0 < 20 or y0 < 20 or x1 > self.W - 20 or y1 > self.basso:
                out.append(f"\"{gruppo[1]}\" (pagina {gruppo[0]}) esce dall'area utile: x {x0:.0f}-{x1:.0f} su {self.W}, y {y0:.0f}-{y1:.0f}, limite {self.basso}")
        for m in self.mosse:
            if any((s["scene"], s["gid"]) == (m["pagina"], m["gruppo"]) and s["start"] >= m["inizio"] for s in self.tratti):
                out.append(f"\"{m['gruppo']}\" riceve tratti dopo essere stato spostato: usa un altro nome di gruppo")
        return out + self.avvisi

    def scarto(self, pagina: int, gruppo: str, t: float) -> tuple:
        dx = dy = 0.0
        for m in self.mosse:
            if (m["pagina"], m["gruppo"]) == (pagina, gruppo) and t > m["da"]:
                u = kit.ease_in_out((t - m["da"]) / (m["al"] - m["da"]))
                dx, dy = dx + m["dx"] * u, dy + m["dy"] * u
        return dx, dy

    def riquadro(self, pagina: int, gruppo: str, t: float) -> tuple:
        dx, dy = self.scarto(pagina, gruppo, t)
        p = [q for s in self.tratti if (s["scene"], s["gid"]) == (pagina, gruppo) for q in s["pts"]]
        return min(x for x, _ in p) + dx, min(y for _, y in p) + dy, max(x for x, _ in p) + dx, max(y for _, y in p) + dy


# ---------------------------------------------------------------- fotogrammi
class Pittore:
    """Tiene il foglio già asciutto e ridisegna solo la zona che cambia."""

    def __init__(self, L: Lavagna, sottotitoli: list):
        self.L, self.sottotitoli, self.dim = L, sottotitoli, (round(L.W * K), round(L.H * K))
        self.chiave, self.fatti, self.fasce = None, set(), {}

    def _dipingi(self, foglio, tratti, t, origine=(0, 0)):
        d = ImageDraw.Draw(foglio)
        for s in tratti:
            dx, dy = self.L.scarto(s["scene"], s["gid"], t)
            kit.draw_stroke(d, s, t, (dx * K - origine[0], dy * K - origine[1]), SS, K)

    def _zona(self, tratti, t, margine=12):
        r = [self.L.riquadro(*g, t) for g in {(s["scene"], s["gid"]) for s in tratti}]
        x0, y0, x1, y1 = min(a[0] for a in r), min(a[1] for a in r), max(a[2] for a in r), max(a[3] for a in r)
        return (max(0, math.floor((x0 - margine) * K)), max(0, math.floor((y0 - margine) * K)), min(self.dim[0], math.ceil((x1 + margine) * K)), min(self.dim[1], math.ceil((y1 + margine) * K)))

    def fotogramma(self, t: float) -> Image.Image:
        L = self.L
        pagina = max((i for i, p in enumerate(L.pagine, 1) if p <= t), default=1)
        miei = [s for s in L.tratti if s["scene"] == pagina]
        mossa = next((m for m in L.mosse if m["pagina"] == pagina and m["inizio"] <= t < m["fine"]), None)
        concluse = sum(m["pagina"] == pagina and m["fine"] <= t for m in L.mosse)
        chiave = (pagina, concluse, mossa and mossa["da"])
        if chiave != self.chiave:  # pagina nuova, o un gruppo si stacca dal foglio per muoversi
            self.chiave, self.fatti = chiave, set()
            self.grande = Image.new("RGB", (self.dim[0] * SS, self.dim[1] * SS), kit.CANVAS_BG)
            self.piccolo = Image.new("RGB", self.dim, kit.CANVAS_BG)
        fissi = [s for s in miei if not (mossa and s["gid"] == mossa["gruppo"])]
        nuovi = [s for s in fissi if s["end"] <= t and s["id"] not in self.fatti]
        if nuovi:
            self._dipingi(self.grande, nuovi, t)
            z = self._zona(nuovi, t)
            self.piccolo.paste(self.grande.crop([v * SS for v in z]).reduce(SS), z[:2])
            self.fatti |= {s["id"] for s in nuovi}
        im = self.piccolo.copy()
        attivi = [s for s in fissi if s["start"] < t < s["end"]] + ([s for s in miei if s["gid"] == mossa["gruppo"] and s["start"] < t] if mossa else [])
        if attivi:
            z = self._zona(attivi, t, 40 if mossa else 12)
            pezzo = self.grande.crop([v * SS for v in z])
            self._dipingi(pezzo, attivi, t, z[:2])
            if mossa:
                x0, y0, x1, y1 = L.riquadro(pagina, mossa["gruppo"], t)
                ox, oy, d = z[0] / K, z[1] / K, ImageDraw.Draw(pezzo)
                kit.draw_handles(d, (x0 - 10 - ox, y0 - 10 - oy, x1 - x0 + 20, y1 - y0 + 20), CURSORE)
                kit.draw_cursor(d, (x0 + x1) / 2 - ox, (y0 + y1) / 2 - oy, ss=CURSORE)
            im.paste(pezzo.reduce(SS), z[:2])
        cue = next((c for c in self.sottotitoli if c["start"] <= t < c["end"]), None)
        if cue:
            fascia, dove = self._fascia(cue["text"])
            im.paste(fascia, dove, fascia)
        return im

    def _fascia(self, testo: str) -> tuple:
        if testo not in self.fasce:
            pulito = pulisci(testo)
            extra = {c: glifo(c) for c in set(pulito) - set(kit._letters())}
            alto = self.dim[0] > self.dim[1]
            h = 48 if alto else 56  # più grandi dell'originale (39): si leggono anche su un telefono
            velo = Image.new("RGBA", (self.dim[0] * 3, round(h * 2.2) * 3))
            for _ in range(8):  # una frase lunga si restringe finché sta nella larghezza
                try:
                    kit.draw_b9_caption(ImageDraw.Draw(velo), pulito, self.dim[0] / 2, h * .4, h, 3, stroke_width=h * .085, glyphs=extra)
                    x0, _, x1, _ = velo.getbbox()
                    if alto or x1 - x0 <= 840 * 3:  # in verticale a destra ci sono i pulsanti delle app
                        break
                    velo = Image.new("RGBA", velo.size)
                except ValueError:
                    pass
                h *= .9
            else:
                raise ValueError(f"sottotitolo troppo lungo: {testo}")
            self.fasce[testo] = velo.reduce(3), (0, round((self.dim[1] - 130) if alto else 1340))
        return self.fasce[testo]


def carica(cartella: Path, n: int) -> tuple:
    from render import locali, righe_corte
    seg = next(s for s in leggi_json(cartella / "segments.json") if s["numero"] == n)
    cap, formato = leggi_json(cartella / "captions.json"), leggi_json(cartella / "style.json")["formato"]
    f = cartella / f"scene/seg-{n:02d}.py"
    sys.path.insert(0, str(f.parent))  # scene/drawings.py: i disegni condivisi
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(f"seg{n}", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    L = Lavagna(seg, cap["words"], formato)
    m.scena(L)
    return L, locali(righe_corte(cap, formato), seg["inizio"], seg["fine"]), seg["fotogrammi"], formato


def prova(L, cue, fotogrammi, formato, out: Path) -> list:
    q = max(6, round(fotogrammi / FPS / 1.5))
    tempi = [round(i * (fotogrammi - 1) / (q - 1)) / FPS for i in range(q)]
    p, larghezza, colonne = Pittore(L, cue), 300 if formato == "9:16" else 480, 6 if formato == "9:16" else 4
    pezzi = [p.fotogramma(t).resize((larghezza, round(larghezza * L.H / L.W)), Image.Resampling.LANCZOS) for t in tempi]
    a = pezzi[0].height
    foglio = Image.new("RGB", (colonne * (larghezza + 6), -(-q // colonne) * (a + 6)), (40, 40, 40))
    for i, im in enumerate(pezzi):
        foglio.paste(im, (i % colonne * (larghezza + 6), i // colonne * (a + 6)))
    foglio.save(out, quality=90)
    return tempi


def finale(L, cue, fotogrammi, formato, out: Path):
    w, h = FORMATI[formato]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                           "-vf", "scale=out_color_matrix=bt601:out_range=pc,format=yuvj420p", "-colorspace", "bt470bg", "-color_range", "pc",  # come i segmenti di explainer-video
                           "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-video_track_timescale", "15360", str(out)], stdin=subprocess.PIPE)
    p = Pittore(L, cue)
    for i in range(fotogrammi):
        ff.stdin.write(p.fotogramma(i / FPS).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg non riuscito")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cartella", type=Path); a.add_argument("n", type=int); a.add_argument("azione", choices=["prova", "finale"]); a.add_argument("out", type=Path); a.add_argument("--clean", dest="puliti", action="store_true")
    a = a.parse_args()
    L, cue, fotogrammi, formato = carica(a.cartella.resolve(), a.n)
    problemi = L.problemi()
    for c in cue:  # meglio saperlo ora che a metà del render
        for ch in set(pulisci(c["text"])):
            try:
                glifo(ch)
            except ValueError as e:
                problemi.append(f"sottotitolo \"{c['text']}\": {e}")
    tempi = []
    if a.azione == "finale":
        finale(L, [] if a.puliti else cue, fotogrammi, formato, a.out)
    elif not any("sottotitolo" in p for p in problemi) and L.tratti:
        tempi = prova(L, cue, fotogrammi, formato, a.out)
    print(json.dumps({"problemi": problemi, "tempi": tempi}, ensure_ascii=False))


if __name__ == "__main__":
    sys.modules["lavagna"] = sys.modules["__main__"]  # le scene importano questo stesso modulo, non una seconda copia
    main()

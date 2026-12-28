import json, os, re, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import consegna, giudica, testi


class Giudizi(unittest.TestCase):
    def test_bloccanti(self):
        ok = giudica.blocchi_script("Una frase intera.", "https://nasa.gov", 60, 60, "Una frase intera e")
        self.assertEqual(ok, [])
        self.assertEqual(len(giudica.blocchi_script("Vale [NEEDS SOURCE: x]", "nessuna", 70, 60, "Vale")), 4)

    def test_accordo_disaccordo_e_terzo_giudice(self):
        self.assertEqual(giudica.decidi([{"A": 80, "B": 70}, {"A": 75, "B": 74}], {})["vincitore"], "A")
        r = giudica.decidi([{"A": 80, "B": 70}, {"A": 60, "B": 90}], {})
        self.assertIsNone(r["vincitore"])
        self.assertEqual(r["serve_terzo_giudice_su"], ["A", "B"])
        r = giudica.decidi([{"A": 80, "B": 70}, {"A": 60, "B": 90}, {"A": 82, "B": 80}], {})
        self.assertEqual((r["vincitore"], r["medie"]), ("A", {"A": 74.0, "B": 80.0}))

    def test_un_difetto_bloccante_conta_piu_del_punteggio(self):
        self.assertEqual(giudica.decidi([{"A": 95, "B": 60}, {"A": 95, "B": 60}], {"A": ["schermo nero"]})["vincitore"], "B")


class Apertura(unittest.TestCase):
    def cartella(self, gancio, **no):
        c = Path(tempfile.mkdtemp())
        voti = {k: {"punti": min(5, m), "prova": "frase"} for k, m in giudica.RUBRICHE["script"].items()}
        voti["gancio"]["punti"] = gancio
        r = {"apertura": {**dict.fromkeys(giudica.APERTURA, True), "domanda": "perché?", **no}, "voti": voti}
        (c / "scores-1.json").write_text(json.dumps({"A": r}))
        return c

    def test_un_no_limita_il_gancio_e_chiede_di_rifare_l_apertura(self):
        self.assertEqual(sum(giudica.RUBRICHE["script"].values()), 100)
        buona, debole = self.cartella(25), self.cartella(10, soggetto=False)
        giudica.leggi_voti(buona, "script"); giudica.leggi_voti(debole, "script")
        self.assertEqual((giudica.aperture_da_rifare(buona), giudica.aperture_da_rifare(debole)), ({}, {"A": ["soggetto"]}))
        for c in (self.cartella(20, soggetto=False), self.cartella(20, attesa="si"), self.cartella(20, domanda="")):
            with self.assertRaises(SystemExit):
                giudica.leggi_voti(c, "script")


PROMPT = " ".join(["parola"] * 45)
COPERTINA = "".join(f"""CONCEPT {n}{' (RECOMMENDED)' if n == 1 else ''} - FORMAT 16:9, 1920x1080
PROMPT
{PROMPT} no text
THUMBNAIL TEXT
Mai visto
TEXT POSITION, FONT AND COLOR
In alto
COLORS
#FFD24A #071028
WHAT TO AVOID
Folla
""" for n in (1, 2))
SEO = """TITLE
Quanto è profondo l'oceano
ALTERNATIVE TITLES (2)
Uno
Due
YOUTUBE DESCRIPTION
Quanto è profondo l'oceano? Scendiamo.
CHAPTERS
0:00 Inizio
0:30 Luce
1:15 Buio
HASHTAGS
#oceano #scienza #mare
MAIN KEYWORD
quanto è profondo l'oceano
SECONDARY KEYWORDS
abisso
YOUTUBE TAGS
oceano, abisso
TIKTOK CAPTION
x
INSTAGRAM CAPTION
x
LINKEDIN POST
x
SOURCES
https://noaa.gov
REMINDER: check whether the platform requires a label for AI-generated content
"""


class Testi(unittest.TestCase):
    def test_copertina(self):
        self.assertEqual(testi.controlla_copertina(COPERTINA, ["16:9"]), [])
        self.assertTrue(testi.controlla_copertina(COPERTINA, ["16:9", "9:16"]))
        self.assertTrue(any("4 parole" in e for e in testi.controlla_copertina(COPERTINA.replace("Mai visto", "Uno due tre quattro cinque"), ["16:9"])))

    def test_seo(self):
        self.assertEqual(testi.controlla_seo(SEO, "16:9", 100), [])
        self.assertTrue(any("capitoli" in e for e in testi.controlla_seo(SEO.replace("0:30", "0:05"), "16:9", 100)))
        self.assertTrue(any("titolo" in e for e in testi.controlla_seo(SEO.replace("TITLE\nQuanto è profondo l'oceano", "TITLE\nAltro"), "16:9", 100)))


class Consegna(unittest.TestCase):
    def test_non_sovrascrive(self):
        b = Path(tempfile.mkdtemp())
        self.assertEqual([consegna.cartella_nuova(b, "x").name for _ in range(3)], ["x", "x-2", "x-3"])
        self.assertEqual(consegna.slug("Perché l'Oceano è così?"), "perche-l-oceano-e-cosi")

    def crea(self, base, *file):
        for f in file:
            (base / f).parent.mkdir(parents=True, exist_ok=True)
            (base / f).write_text("x" * 10)

    def restano(self, base):
        return {str(f.relative_to(base)) for f in base.rglob("*") if f.is_file()}

    def test_legge_i_file_con_le_vecchie_voci(self):
        nuove = {n: v for v, n in testi.VECCHIE.items()}
        vecchio = lambda t: "\n".join(re.sub(r"^CONCEPT (\d)( \(RECOMMENDED\))? - FORMAT ", lambda m: f"CONCETTO {m[1]}{' (CONSIGLIATO)' if m[2] else ''} - FORMATO ", nuove.get(r, r)) for r in t.splitlines())
        self.assertIn("CONCETTO 1 (CONSIGLIATO)", vecchio(COPERTINA))
        self.assertIn("KEYWORD PRINCIPALE", vecchio(SEO))
        self.assertEqual(testi.controlla_copertina(vecchio(COPERTINA), ["16:9"]), [])
        for it, en in (("ITALIAN PROMPT", "ENGLISH PROMPT"), ("PROMPT ITALIANO", "PROMPT INGLESE")):  # due lingue, fino alla 0.12
            self.assertEqual(testi.controlla_copertina(COPERTINA.replace("\nPROMPT\n", f"\n{it}\nbreve\n{en}\n"), ["16:9"]), [])
        self.assertEqual(testi.controlla_seo(vecchio(SEO), "16:9", 100), testi.controlla_seo(SEO, "16:9", 100))

    def test_consegna_un_lavoro_con_i_vecchi_nomi(self):
        c = Path(tempfile.mkdtemp())
        self.crea(c, "video-9x16.mp4", "copertina-prompt.txt", "copertina-riferimento.png", "copertina-9x16.png", "seo.txt", *consegna.DATI)
        (c / "style.json").write_text('{"formato": "9:16"}')
        f = consegna.raccogli([c])
        self.assertEqual({n for n in f if "/" not in n}, {"video-9x16.mp4", "thumbnail-prompt.txt", "thumbnail-reference.png", "thumbnail-9x16.png", "seo.txt"})
        self.crea(c, "thumbnail-prompt.txt")  # rifatta dopo l'aggiornamento: vale quella nuova
        self.assertEqual(consegna.raccogli([c])["thumbnail-prompt.txt"].name, "thumbnail-prompt.txt")

    def test_elimina_solo_gli_intermedi(self):
        c = Path(tempfile.mkdtemp())
        utili = ["state.json", "script/1/script.txt", "voice/voice.wav", "video/voice.wav", "video/captions.json", "video/segments.json", "video/scene/seg-01.html",
                 "video/segments/seg-01.mp4", "video/video-16x9.mp4", "video-3d/segments/seg-01.mp4"]
        self.crea(c, *utili, "video/mix/mix_stems/voice.wav", "video-3d/mix/silent.mp4", "video/part-1/segments/seg-01.mp4", "video/part-1/scene/seg-01.html",
                  "script/1/voice.wav", "script/2/prova/voice.wav", "prova/voice.wav", "script-review/voice-tests/A/voice.wav")
        consegna.pulisci([c / "video"])
        self.assertEqual(self.restano(c), set(utili))

    def test_non_tocca_parti_non_riunite_ne_puntate_vicine(self):
        c = Path(tempfile.mkdtemp())
        self.crea(c, "video/segments/seg-01.mp4", "video/part-2/segments/seg-02.mp4")
        consegna.pulisci([c / "video"])
        self.assertIn("video/part-2/segments/seg-02.mp4", self.restano(c))
        serie = Path(tempfile.mkdtemp())  # /stickman-short chiama part-N le puntate
        self.crea(serie, "part-1/mix/mix.wav", "part-1/voice.wav", "part-2/voice.wav", "part-2/mix/mix.wav")
        consegna.pulisci([serie / "part-1"])
        self.assertEqual(self.restano(serie), {"part-1/voice.wav", "part-2/voice.wav", "part-2/mix/mix.wav"})

    def test_elimina_gli_intermedi_dei_lavori_con_i_vecchi_nomi(self):
        c = Path(tempfile.mkdtemp())
        utili = ["state.json", "script/1/script.txt", "voce/voice.wav", "video/voice.wav", "video/captions.json", "video/segments.json", "video/scene/seg-01.html",
                 "video/segmenti/seg-01.mp4", "video/video-16x9.mp4", "video-3d/segmenti/seg-01.mp4"]
        self.crea(c, *utili, "video/unione/mix_stems/voice.wav", "video-3d/unione/silent.mp4", "video/parte-1/segmenti/seg-01.mp4", "video/parte-1/scene/seg-01.html",
                  "script/1/voice.wav", "script/2/prova/voice.wav", "prova/voice.wav", "giudizio-script/voci-di-prova/A/voice.wav")
        consegna.pulisci([c / "video"])
        self.assertEqual(self.restano(c), set(utili))


if __name__ == "__main__":
    unittest.main()

import os, sys, tempfile, unittest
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


PROMPT = " ".join(["parola"] * 45)
COPERTINA = "".join(f"""CONCETTO {n}{' (CONSIGLIATO)' if n == 1 else ''} - FORMATO 16:9, 1920x1080
PROMPT ITALIANO
{PROMPT} senza scritte
PROMPT INGLESE
{PROMPT} no text
TESTO SULLA COPERTINA
Mai visto
POSIZIONE, FONT E COLORE DEL TESTO
In alto
COLORI
#FFD24A #071028
COSA EVITARE
Folla
""" for n in (1, 2))
SEO = """TITOLO
Quanto è profondo l'oceano
TITOLI ALTERNATIVI (2)
Uno
Due
DESCRIZIONE YOUTUBE
Quanto è profondo l'oceano? Scendiamo.
CAPITOLI
0:00 Inizio
0:30 Luce
1:15 Buio
HASHTAG
#oceano #scienza #mare
KEYWORD PRINCIPALE
quanto è profondo l'oceano
KEYWORD SECONDARIE
abisso
TAG YOUTUBE
oceano, abisso
DIDASCALIA TIKTOK
x
DIDASCALIA INSTAGRAM
x
POST LINKEDIN
x
FONTI
https://noaa.gov
PROMEMORIA: controllare se la piattaforma richiede l'etichetta per contenuti creati con IA
"""


class Testi(unittest.TestCase):
    def test_copertina(self):
        self.assertEqual(testi.controlla_copertina(COPERTINA, ["16:9"]), [])
        self.assertTrue(testi.controlla_copertina(COPERTINA, ["16:9", "9:16"]))
        self.assertTrue(any("4 parole" in e for e in testi.controlla_copertina(COPERTINA.replace("Mai visto", "Uno due tre quattro cinque"), ["16:9"])))

    def test_seo(self):
        self.assertEqual(testi.controlla_seo(SEO, "16:9", 100), [])
        self.assertTrue(any("capitoli" in e for e in testi.controlla_seo(SEO.replace("0:30", "0:05"), "16:9", 100)))
        self.assertTrue(any("titolo" in e for e in testi.controlla_seo(SEO.replace("TITOLO\nQuanto è profondo l'oceano", "TITOLO\nAltro"), "16:9", 100)))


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

    def test_elimina_solo_gli_intermedi(self):
        c = Path(tempfile.mkdtemp())
        utili = ["state.json", "script/1/script.txt", "voce/voice.wav", "video/voice.wav", "video/captions.json", "video/segments.json", "video/scene/seg-01.html",
                 "video/segmenti/seg-01.mp4", "video/video-16x9.mp4", "video-3d/segmenti/seg-01.mp4"]
        self.crea(c, *utili, "video/unione/mix_stems/voice.wav", "video-3d/unione/muto.mp4", "video/parte-1/segmenti/seg-01.mp4", "video/parte-1/scene/seg-01.html",
                  "script/1/voice.wav", "script/2/prova/voice.wav", "prova/voice.wav", "giudizio-script/voci-di-prova/A/voice.wav")
        consegna.pulisci([c / "video"])
        self.assertEqual(self.restano(c), set(utili))

    def test_non_tocca_parti_non_riunite_ne_puntate_vicine(self):
        c = Path(tempfile.mkdtemp())
        self.crea(c, "video/segmenti/seg-01.mp4", "video/parte-2/segmenti/seg-02.mp4")
        consegna.pulisci([c / "video"])
        self.assertIn("video/parte-2/segmenti/seg-02.mp4", self.restano(c))
        serie = Path(tempfile.mkdtemp())  # /stickman-short chiama parte-N le puntate
        self.crea(serie, "parte-1/unione/mix.wav", "parte-1/voice.wav", "parte-2/voice.wav", "parte-2/unione/mix.wav")
        consegna.pulisci([serie / "parte-1"])
        self.assertEqual(self.restano(serie), {"parte-1/voice.wav", "parte-2/voice.wav", "parte-2/unione/mix.wav"})


if __name__ == "__main__":
    unittest.main()

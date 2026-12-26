import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import google_finto, profilo

BASE = {"nicchia": "Storia", "pubblico": "Studenti"}


class Profilo(unittest.TestCase):
    def setUp(self):
        profilo.percorso().unlink(missing_ok=True)

    tearDown = setUp

    def test_dice_tutti_gli_errori_insieme_e_non_salva(self):
        with self.assertRaises(ValueError) as e:
            profilo.salva({**BASE, "formato": "verticale", "durata_9x16": "45", "voce": "Diego", "lingua": "klingon", "canva": "boh"})
        for campo in ("formato", "durata_9x16", "voce", "klingon", "canva"):
            self.assertIn(campo, str(e.exception))
        self.assertFalse(profilo.percorso().exists())

    def test_durate_e_voci_valide(self):
        for d in ("45 secondi", "1,5 minuti", "90s", "5 min", "60 seconds"):
            self.assertEqual(profilo.valida({"durata_9x16": d})["durata_9x16"], d)
        self.assertEqual(profilo.valida({k: v for k, v in profilo.PREDEFINITI.items() if v})["voce"], profilo.PREDEFINITI["voce"])

    def test_la_voce_deve_parlare_la_lingua_dei_video(self):
        with self.assertRaises(ValueError):
            profilo.salva({**BASE, "lingua": "inglese", "voce": "it-IT-DiegoNeural"})
        profilo.salva({**BASE, "lingua": "italiano", "voce": "en-US-AndrewMultilingualNeural"})  # le multilingue leggono anche le altre

    def test_i_documenti_finti_seguono_il_modello(self):
        self.assertIn("| verticale |", google_finto.DOCUMENTI["sbagliato"])
        self.assertIn("| 45 secondi |", google_finto.DOCUMENTI["buono"])


if __name__ == "__main__":
    unittest.main()

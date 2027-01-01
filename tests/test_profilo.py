import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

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

    def test_una_casella_svuotata_si_vede_ma_non_cambia_da_sola(self):
        profilo.salva({**BASE, "argomenti_da_evitare": "politica", "voce": "en-US-AvaNeural", "canva": "si"})
        vuote = {"argomenti_da_evitare": " ", "tono": "", "voce": "", "canva": "", "nicchia": ""}
        self.assertEqual(profilo.confronta(vuote), {"argomenti_da_evitare": {"prima": "politica", "dopo": "nessuno", "vuoto": True}})  # voce e canva si scelgono anche fuori dal documento
        self.assertEqual(profilo.salva(vuote)["profilo"]["argomenti_da_evitare"], "politica")
        self.assertEqual(profilo.confronta({"nicchia": "Cucina"}), {"nicchia": {"prima": "Storia", "dopo": "Cucina"}})

    def test_azzera_solo_con_conferma_e_tiene_una_copia(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"VS_DATA": t}):
            d = Path(t)
            for c in ("google", "comments", "music", "hd-assets"):
                (d / c).mkdir()
            for f in ("google/client.json", "google/token-upload.json", "google/token-comments.json", "comments/drafts.json", "music/brano.mp3"):
                (d / f).write_text("x", encoding="utf-8")
            (d / "channel-lessons.md").write_text("x", encoding="utf-8")
            (d / "topics.json").write_text(json.dumps([{"argomento": "a"}, {"argomento": "b"}]), encoding="utf-8")
            profilo.salva({**BASE, "foglio_idee": "https://esempio"})
            file = lambda: {str(f.relative_to(d)) for f in d.rglob("*") if f.is_file() and f.suffix != ".lock"}
            prima, r = file(), profilo.azzera(False)
            self.assertEqual((r["argomenti_usati"], r["scollega"], file()), (2, ["foglio_idee", "youtube"], prima))
            copia = Path(profilo.azzera(True)["copia"]).relative_to(d)
            self.assertEqual(file(), {"google/client.json", "music/brano.mp3", *(f"{copia}/{n}" for n in ("profile.md", "topics.json", "channel-lessons.md", "comments/drafts.json"))})
            self.assertEqual(profilo.leggi(), {})
            self.assertNotIn("copia", profilo.azzera(True))  # niente da togliere: nessuna copia vuota
            profilo.salva(BASE)
            self.assertNotEqual(Path(profilo.azzera(True)["copia"]).name, copia.name)  # due reset nello stesso giorno


if __name__ == "__main__":
    unittest.main()

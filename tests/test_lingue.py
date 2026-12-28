import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import lingue, profilo, voce


class Lingue(unittest.TestCase):
    def test_nomi_e_codici(self):
        self.assertEqual([lingue.codice(x) for x in ("en", "en-US", "English", "inglese", "Español", "italiano")], ["en", "en", "en", "en", "es", "it"])
        for x in ("klingon", "ita liano", ""):
            with self.assertRaises(ValueError):
                lingue.codice(x)

    def test_la_voce_del_profilo_vale_solo_per_la_sua_lingua(self):
        p = {"lingua": "italiano", "voce": "it-IT-IsabellaNeural"}
        self.assertEqual(lingue.scegli(None, p), ("it", "it-IT-IsabellaNeural"))
        self.assertEqual(lingue.scegli("inglese", p), ("en", lingue.LINGUE["en"][2]))
        self.assertEqual(lingue.scegli(None, {}), ("en", lingue.LINGUE["en"][2]))

    def test_cambiare_lingua_nel_profilo_cambia_la_voce(self):
        base = {"nicchia": "a", "pubblico": "b", "lingua": "it", "voce": "it-IT-DiegoNeural"}
        profilo.percorso().unlink(missing_ok=True)
        profilo.salva(base)
        self.assertEqual(profilo.salva({"lingua": "English"})["profilo"]["voce"], lingue.LINGUE["en"][2])
        self.assertEqual(profilo.leggi()["lingua"], "inglese")
        self.assertEqual(profilo.salva({"lingua": "it", "voce": "it-IT-IsabellaNeural"})["profilo"]["voce"], "it-IT-IsabellaNeural")
        profilo.percorso().unlink()

    def test_profilo_nuovo_in_inglese_e_italiano_su_richiesta(self):
        profilo.percorso().unlink(missing_ok=True)
        p = profilo.salva({"nicchia": "a", "pubblico": "b"})["profilo"]
        self.assertEqual((p["lingua"], p["voce"]), ("inglese", lingue.LINGUE["en"][2]))
        profilo.percorso().unlink()
        p = profilo.salva({"nicchia": "a", "pubblico": "b", "lingua": "italiano"})["profilo"]
        self.assertEqual((p["lingua"], p["voce"]), ("italiano", "it-IT-DiegoNeural"))
        profilo.percorso().unlink()

    def test_segno_isolato_del_francese(self):
        b = voce.battute("C'est vrai ? [pause 0.5] Oui !")
        self.assertEqual([x["token"] for x in b], [["C'est", "vrai ?"], ["Oui !"]])
        self.assertEqual(b[0]["extra"], {1: .5})
        self.assertTrue(voce.silenzio_dopo("vrai ?", "neutral"))

    def test_sottotitoli_inglesi_non_finiscono_con_un_articolo(self):
        w = [{"text": t, "start": i, "end": i + .9} for i, t in enumerate("Venus spins so slowly that the day never seems to end.".split())]
        self.assertTrue(all(c["text"].split()[-1] not in ("the", "that", "to") for c in voce.sottotitoli(w, lingua="en")))


if __name__ == "__main__":
    unittest.main()

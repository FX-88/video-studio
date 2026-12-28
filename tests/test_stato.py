import json
import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import stato


class Stato(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.c = stato.nuovo("Perché il cielo è blu", "9:16", 60, "auto", self.base)

    def test_ordine_tentativi_e_ripresa(self):
        with self.assertRaises(SystemExit):
            stato.fase(self.c, "voce", "inizia", "")
        stato.fase(self.c, "argomento", "inizia", "")
        stato.fase(self.c, "argomento", "finita", "scelto dal foglio")
        stato.fase(self.c, "script", "inizia", "")
        r = stato.riprendi(None, self.base)  # interrotto a metà: riparte dalla stessa fase senza consumare tentativi
        self.assertEqual((r["finite"], r["prossima"]), (["argomento"], "script"))
        for _ in range(2):
            stato.fase(self.c, "script", "inizia", "")
            stato.fase(self.c, "script", "fallita", "rete assente")
        with self.assertRaises(SystemExit):
            stato.fase(self.c, "script", "inizia", "")
        self.assertIn("scelto dal foglio", (self.c / "log.md").read_text())

    def test_ricorda_ogni_lavoro_una_volta_sola(self):
        quanti = lambda: len(stato.leggi_json(stato.registro()))
        prima = quanti()
        for d in ("video-cartoon-3d", "video/part-2"):  # il video di /full-generation è già segnato dalla creazione del lavoro
            self.assertEqual(stato.ricorda(self.c / d)["argomento"], "Perché il cielo è blu")
        self.assertEqual(quanti(), prima)
        singolo = self.base / "2026-12-27-solar-storm-telegraph"
        self.assertEqual(stato.ricorda(singolo)["argomento"], "solar storm telegraph")
        self.assertEqual(stato.ricorda(singolo, "The solar storm of 1859")["argomento"], "The solar storm of 1859")
        self.assertEqual(stato.ricorda(singolo)["argomento"], "The solar storm of 1859")
        self.assertEqual(quanti(), prima + 1)
        elenco = json.loads(stato.registro().read_text(encoding="utf-8"))
        with self.assertRaises(SystemExit):
            stato.dimentica("i")  # più di uno: non toglie nulla
        self.assertEqual(stato.dimentica("parole che non ci sono")["liberati"], [])
        self.assertEqual(json.loads(stato.registro().read_text(encoding="utf-8")), elenco)
        self.assertEqual(stato.dimentica("SOLAR")["liberati"], ["The solar storm of 1859"])
        self.assertEqual(json.loads((stato.registro().parent / "topics-backup.json").read_text(encoding="utf-8")), elenco)
        self.assertEqual(stato.dimentica("all")["restano"], 0)
        self.assertEqual(len(json.loads((stato.registro().parent / "topics-backup.json").read_text(encoding="utf-8"))), len(elenco))

    def test_stesso_argomento_non_sovrascrive(self):
        self.assertNotEqual(self.c, stato.nuovo("Perché il cielo è blu", "9:16", 60, "", self.base))


if __name__ == "__main__":
    unittest.main()

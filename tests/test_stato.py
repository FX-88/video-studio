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

    def test_stesso_argomento_non_sovrascrive(self):
        self.assertNotEqual(self.c, stato.nuovo("Perché il cielo è blu", "9:16", 60, "", self.base))


if __name__ == "__main__":
    unittest.main()

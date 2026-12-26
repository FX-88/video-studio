import importlib.util, os, sys, tempfile, unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "scripts"))
os.environ.setdefault("VS_ROOT", str(RADICE))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
SEG = {"numero": 1, "inizio": 10.0, "fine": 14.0, "fotogrammi": 120}
PAROLE = [{"text": "Sale!", "start": 12.0, "end": 12.4}]


@unittest.skipUnless(importlib.util.find_spec("cairo"), "stile facoltativo: vs DATI stili cutout")
class Ritagli(unittest.TestCase):
    def setUp(self):
        import ritagli
        self.r = ritagli
        self.R = ritagli.Ritagli(SEG, PAROLE, "9:16")

    def problemi(self, sopra, t=1.0):
        self.R.lista = []
        self.R.inquadratura(0, "street", [self.r.C("you", 960)], sopra)
        scritte = []
        self.R.fotogramma(t, [], scritte)
        return " ".join(self.R.controlla(t, scritte))

    def test_tempi_della_voce_e_ordine_delle_inquadrature(self):
        self.assertAlmostEqual(self.R.quando("sale"), 2.0)
        with self.assertRaises(ValueError):
            self.R.inquadratura(1, "street")
        self.R.inquadratura(0, "street")
        for da, sfondo in ((0, "street"), (5, "street"), (1, "luna")):
            with self.assertRaises(ValueError):
                self.R.inquadratura(da, sfondo)

    def test_segnala_scritte_fuori_campo_sui_sottotitoli_e_sui_volti(self):
        kit, volto = self.r.kit, self.r.spiega.head_y(self.r.C("you", 960)) + 50
        prova = lambda x, y, testo="CIAO": self.problemi(lambda c, t: kit.bigword(c, t, 0, x, y, testo, 40))
        self.assertEqual(prova(960, 200), "")
        self.assertIn("esce", prova(680, 200))   # fuori dalla fascia che si vede in verticale
        self.assertIn("sottotitoli", prova(800, 900))
        self.assertIn("volto", prova(960, volto))

    def test_il_fumetto_resta_dentro_e_il_formato_e_giusto(self):
        for x in (700, 1220):
            io = self.r.C("you", x)
            self.assertEqual(self.problemi(lambda c, t: self.R.fumetto(c, t, io, 0, 3, "Una battuta piuttosto lunga da leggere")), "")
        f = self.R.fotogramma(0, [])
        self.assertEqual((f.get_width(), f.get_height()), (1080, 1920))


if __name__ == "__main__":
    unittest.main()

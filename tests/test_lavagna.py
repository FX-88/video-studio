import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import lavagna, lingue

SEG = {"numero": 2, "inizio": 10.0, "fine": 14.0, "fotogrammi": 120}
PAROLE = [{"text": "Perché?", "start": 11.5, "end": 12.0}]


class Lavagna(unittest.TestCase):
    def nuova(self):
        L = lavagna.Lavagna(SEG, PAROLE, "16:9")
        L.pagina(0)
        return L

    def test_tutte_le_lettere_delle_lingue_si_scrivono(self):
        testi = " ".join(v[3] for v in lingue.LINGUE.values()) + " ÀÈÉÌÒÙ àèéìòù ñÑçÇ ãõêâîôû äöüÄÖÜß ¿¡ «sì» 50% 3°C (a) x=2; 9€ 1.000 6789"
        for ch in set(lavagna.pulisci(testi)) - {" "}:
            self.assertTrue(lavagna.glifo(ch)[0], ch)
            self.assertTrue(lavagna.kit.build_rounded_glyph(ch)[1], ch)
        alto = lambda c: min(y for t in lavagna.kit.build_rounded_glyph(c)[1] for _, y in t)
        self.assertLess(alto("Ù"), 0)
        self.assertGreater(alto("ù"), 0)  # non deve diventare maiuscola
        with self.assertRaises(ValueError):
            lavagna.glifo("水")

    def test_in_verticale_i_sottotitoli_stanno_fuori_dai_pulsanti_delle_app(self):
        p = lavagna.Pittore(lavagna.Lavagna(SEG, PAROLE, "9:16"), [])
        for testo in ("Perché?", "WWWWW MMMMM WWWWW MMMMM"):
            fascia, (x, y) = p._fascia(testo)
            x0, y0, x1, y1 = fascia.getbbox()
            self.assertTrue(120 <= x + x0 and x + x1 <= 960 and 870 * 1.5 < y + y0 and y + y1 < 1450, (x0, y + y0, x1, y + y1))

    def test_una_penna_sola_e_tempi_della_voce(self):
        L = self.nuova()
        L.omino("tizio", 300, 500, 300, .9, "saluta", "felice")
        L.al(L.quando("perché"))
        L.scrivi("domanda", "Perché?", 800, 200, 60, .6)
        self.assertEqual(L.problemi(), [])
        self.assertGreaterEqual(next(s for s in L.tratti if s["gid"] == "domanda")["start"], 1.5)

    def test_la_curva_passa_per_i_punti(self):
        p = [(0, 0), (100, 50), (200, 0), (100, -50), (0, 0)]
        c = lavagna.curva(p)
        self.assertTrue(all(min(lavagna.math.dist(q, x) for x in c) < 1e-6 for q in p))
        self.assertTrue(all(-60 < x < 260 and -110 < y < 110 for x, y in c))

    def test_segnala_fuori_area_ritardi_e_disegno_troppo_lungo(self):
        L = self.nuova()
        L.cerchio("sole", 1270, 100, 60, 3)
        L.al(1.0)
        L.tratto("riga", [(100, 700), (300, 700)], 2)
        p = " ".join(L.problemi())
        for atteso in ('"sole"', "ritardo di 2", '"riga"', "finisce a 5"):
            self.assertIn(atteso, p)

    def test_lo_spostamento_porta_il_disegno_e_lascia_vuoto_il_posto_di_prima(self):
        L = self.nuova()
        L.cerchio("palla", 200, 300, 60, .3)
        L.sposta("palla", 500, 0, .5)
        p = lavagna.Pittore(L, [])
        scuri = lambda im, x: sum(1 for v in im.convert("L").crop((round((x - 80) * 1.5), 330, round((x + 80) * 1.5), 570)).getdata() if v < 128)
        prima, dopo = p.fotogramma(.35), p.fotogramma(2.0)
        self.assertTrue(scuri(prima, 200) > 200 and scuri(prima, 700) == 0)
        self.assertTrue(scuri(dopo, 700) > 200 and scuri(dopo, 200) == 0)


if __name__ == "__main__":
    unittest.main()

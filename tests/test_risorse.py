import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "scripts"))
os.environ.setdefault("VS_ROOT", str(RADICE))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import risorse


class Risorse(unittest.TestCase):
    def setUp(self):
        t = Path(tempfile.mkdtemp())
        self.dati, self.c, self.p = t / "dati", t / "lavoro", t / "remotion"
        for d in (self.dati / "hd-assets/marble_01", self.dati / "hd-assets/red_brick", self.c / "scene/images", self.p / "src"):
            d.mkdir(parents=True)
        for i in ("marble_01", "red_brick"):
            (self.dati / f"hd-assets/{i}/colore.jpg").write_bytes(b"x")
        (self.c / "scene/seg-01.tsx").write_text('superficie("marble_01", marmo()); immagine("mona-lisa")')
        (self.c / "scene/images/mona-lisa.jpg").write_bytes(b"x")

    def elenco(self, accese):
        with mock.patch.dict(os.environ, {"VS_DATA": str(self.dati)}), mock.patch.object(risorse.profilo, "leggi", lambda: {"hd_assets": accese}):
            risorse.prepara(self.c, self.p)
        return json.loads((self.p / "src/risorse.json").read_text())

    def test_solo_le_risorse_nominate_e_solo_se_accese(self):
        self.assertEqual(self.elenco("no")["superfici"], {})
        e = self.elenco("si")
        self.assertEqual(e["superfici"], {"marble_01": {"colore": "hd/marble_01/colore.jpg"}})
        self.assertEqual(e["immagini"], {"mona-lisa": "hd/mona-lisa.jpg"})
        self.assertTrue((self.p / "public/hd/marble_01/colore.jpg").exists())
        self.assertFalse((self.p / "public/hd/red_brick").exists())

    def test_rifiuta_le_immagini_non_libere(self):
        for licenza in ("CC BY 2.0", "CC BY-SA 4.0", ""):
            with mock.patch.object(risorse, "commons", lambda **k: [{"file": "File:x.jpg", "licenza": licenza, "autore": "a", "pagina": "p", "url": "u"}]), self.assertRaises(SystemExit):
                risorse.immagine(self.c, "x", "File:x.jpg")
        self.assertFalse((self.c / "scene/images/x.jpg").exists())
        with self.assertRaises(SystemExit):  # il nome diventa un percorso
            risorse.immagine(self.c, "../fuori", "File:x.jpg")


if __name__ == "__main__":
    unittest.main()

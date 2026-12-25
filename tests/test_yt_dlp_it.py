import importlib.machinery, importlib.util, os, unittest
from pathlib import Path

os.environ.setdefault("VS_DATA", "/tmp")
_l = importlib.machinery.SourceFileLoader("yt_dlp_it", str(Path(__file__).resolve().parent.parent / "scripts/yt-dlp-it"))
_s = importlib.util.spec_from_loader("yt_dlp_it", _l)
m = importlib.util.module_from_spec(_s)
_l.exec_module(m)


class Lingue(unittest.TestCase):
    def test_titoli_italiani_e_numeri_inglesi(self):
        it = {"entries": [{"id": "x", "title": "Titolo", "view_count": 14}, {"id": "y", "title": "Altro", "view_count": 3}]}
        r = m.unisci(it, {"entries": [{"id": "x", "title": "Title", "view_count": 1400000}]})["entries"]
        self.assertEqual([(v["title"], v["view_count"]) for v in r], [("Titolo", 1400000), ("Altro", None)])
        self.assertIsNone(m.unisci({"entries": [{"id": "x", "view_count": 14}]}, None)["entries"][0]["view_count"])


if __name__ == "__main__":
    unittest.main()

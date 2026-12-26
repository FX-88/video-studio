import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import consegna, retention

SEG = [{"numero": 1, "inizio": 0, "fine": 15, "testo": "uno"}, {"numero": 2, "inizio": 15, "fine": 30, "testo": "due"}]
PAROLE = [{"text": f"p{i}", "start": i, "end": i + .8} for i in range(30)]


def curva(crollo=None, salita=None):
    """Discesa lenta e regolare, con un crollo di 15 punti o una risalita al secondo indicato, su 30 secondi."""
    out = []
    for i in range(1, 101):
        t = i * .3
        out.append([i / 100, 1 - i * .003 - (.15 if crollo and t > crollo else 0) + (.1 if salita and salita < t < salita + 3 else 0), .5])
    return out


class Retention(unittest.TestCase):
    def test_trova_il_crollo_con_frase_e_segmento(self):
        r = retention.analizza(curva(crollo=20), 30, SEG, PAROLE)
        self.assertEqual(len(r["cali"]), 1)
        c = r["cali"][0]
        self.assertTrue(c["da"] <= 20.4 and c["a"] >= 20)
        self.assertLess(c["punti"], -14)
        self.assertIn("p20", c["frase"])
        self.assertEqual(c["segmenti"], [2])

    def test_una_discesa_regolare_non_e_un_calo(self):
        r = retention.analizza(curva(), 30, SEG, PAROLE)
        self.assertEqual((r["cali"], r["risalite"]), ([], []))

    def test_risalita_e_video_lungo(self):
        self.assertTrue(retention.analizza(curva(salita=12), 30, SEG, PAROLE)["risalite"])
        lungo = retention.analizza([[x, y - (.1 if x > .5 else 0), z] for x, y, z in curva()], 540, [{**s, "inizio": s["inizio"] * 18, "fine": s["fine"] * 18} for s in SEG], [])
        self.assertAlmostEqual(lungo["cali"][0]["da"], 270, delta=6)

    def test_candidati_per_durata_e_titolo(self):
        v = [{"id": "a", "titolo": "Il Sole sparisce", "durata": 32}, {"id": "b", "titolo": "Altro", "durata": 31}, {"id": "c", "titolo": "Il Sole sparisce", "durata": 90}]
        self.assertEqual([x["id"] for x in retention.candidati(v, "Se il Sole sparisse", 31.8)], ["a", "b"])


class Cartella(unittest.TestCase):
    def test_la_consegna_porta_i_dati(self):
        l, d = Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())
        for n in [*consegna.FISSI, *consegna.DATI, "video-9x16.mp4"]:
            (l / n).write_text('{"formato": "9:16"}')
        self.assertEqual(consegna.copia(consegna.raccogli([l]), d), [])
        self.assertTrue((d / "dati/9x16/segments.json").exists())


try:
    import googleapiclient  # noqa: F401
    import youtube
except ImportError:
    youtube = None


@unittest.skipUnless(youtube, "librerie Google non installate")
class Comando(unittest.TestCase):
    """youtube retention con un canale finto: prima propone, poi con l'ID controlla la durata e salva."""

    def setUp(self):
        self.c = Path(tempfile.mkdtemp())
        d = self.c / "dati/9x16"
        d.mkdir(parents=True)
        for n, x in {"segments": SEG, "captions": {"words": PAROLE}, "style": {"formato": "9:16"}}.items():
            (d / f"{n}.json").write_text(json.dumps(x))
        (self.c / "video-9x16.mp4").touch()
        video = [{"id": "giusto", "title": "Il Sole", "duration": 30, "publishedAt": "2026-12-01T10:00:00Z", "views": 90},
                 {"id": "altro", "title": "Il Sole", "duration": 80, "publishedAt": "2026-12-01T10:00:00Z", "views": 9}]
        finto = NS(duration_seconds=lambda x: x, get_recent_videos=lambda yt, c, n, corti: video if corti else [],
                   get_analytics=lambda *a: {"views": 90}, get_traffic_sources=lambda *a: [], get_top_search_terms=lambda *a: [{"term": "sole", "views": 3}])
        self.vecchi = youtube.servizi, youtube.interroga, youtube.probe
        youtube.servizi = lambda: (finto, None, None, {"id": "x", "title": "Canale"})
        youtube.interroga = lambda an, **k: curva(crollo=20)
        youtube.probe = lambda p: {"durata": 30.1}

    def tearDown(self):
        youtube.servizi, youtube.interroga, youtube.probe = self.vecchi

    def lancia(self, video=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            youtube.retention(NS(cartella=self.c, formato=None, video=video))
        return json.loads(out.getvalue())

    def test_propone_poi_salva_e_ricorda(self):
        self.assertEqual([x["id"] for x in self.lancia()["da_confermare"]], ["giusto"])
        self.assertFalse((self.c / "dati/9x16/youtube.json").exists())
        r = self.lancia("giusto")
        self.assertTrue(r["pochi_dati"] and r["cali"] and r["ricerche"])
        self.assertEqual(self.lancia()["video"]["id"], "giusto")  # la seconda volta non chiede più

    def test_rifiuta_un_video_di_durata_diversa(self):
        with self.assertRaises(SystemExit):
            self.lancia("altro")


if __name__ == "__main__":
    unittest.main()

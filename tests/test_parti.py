import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import segmenti

SEG = [{"numero": i + 1, "inizio": i * 15.0, "fine": (i + 1) * 15.0, "fotogrammi": 450, "effetti": []} for i in range(12)]
# una parola per secondo; prima del segmento 6 e del 9 la voce fa una pausa più lunga
PAROLE = [{"text": "x", "start": t + (.9 if t in (75, 120) else .1), "end": t + .95} for t in range(180)]


class Parti(unittest.TestCase):
    def setUp(self):
        self.c = Path(tempfile.mkdtemp())
        (self.c / "scene").mkdir()
        (self.c / "scene/disegni.js").write_text("comuni")
        (self.c / "scene/seg-01.html").write_text("campione")
        for n, x in {"segments.json": SEG, "captions.json": {"words": PAROLE}, "style.json": {}, "script.txt": ""}.items():
            (self.c / n).write_text(json.dumps(x))
        self.silenzio(segmenti.dividi, self.c, 3)

    def silenzio(self, f, *a):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return f(*a)

    def lavora(self):
        for d in self.c.glob("parte-*"):
            (d / "segmenti").mkdir()
            seg = json.loads((d / "segments.json").read_text())
            for s in seg:
                (d / f"scene/seg-{s['numero']:02d}.html").write_text(d.name)
                (d / f"segmenti/seg-{s['numero']:02d}.mp4").write_text(d.name)
                s["effetti"] = [d.name]
            (d / "segments.json").write_text(json.dumps(seg))
            (d / f"scene/disegni-{d.name}.js").write_text("")

    def test_divide_alle_pause_lunghe_e_senza_buchi(self):
        n = [[s["numero"] for s in json.loads((self.c / f"parte-{k}/segments.json").read_text())] for k in (1, 2, 3)]
        self.assertEqual(sum(n, []), list(range(1, 13)))
        self.assertEqual([x[0] for x in n], [1, 6, 9])
        self.assertTrue((self.c / "parte-1/scene/seg-01.html").exists())
        with self.assertRaises(SystemExit):  # non cancella il lavoro già fatto
            self.silenzio(segmenti.dividi, self.c, 3)

    def test_riunisce_tutto(self):
        self.lavora()
        self.silenzio(segmenti.riunisci, self.c)
        s = json.loads((self.c / "segments.json").read_text())
        self.assertEqual([x["effetti"][0] for x in (s[0], s[5], s[11])], ["parte-1", "parte-2", "parte-3"])
        self.assertEqual(len(list((self.c / "segmenti").glob("*.mp4"))), 12)

    def test_si_ferma_se_manca_un_segmento_o_cambiano_i_disegni_comuni(self):
        self.lavora()
        (self.c / "parte-2/segmenti/seg-07.mp4").unlink()
        with self.assertRaises(SystemExit):
            self.silenzio(segmenti.riunisci, self.c)
        (self.c / "parte-2/segmenti/seg-07.mp4").write_text("")
        (self.c / "parte-3/scene/disegni.js").write_text("altro")
        with self.assertRaises(SystemExit):
            self.silenzio(segmenti.riunisci, self.c)


if __name__ == "__main__":
    unittest.main()

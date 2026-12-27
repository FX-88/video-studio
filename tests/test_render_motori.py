import os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RADICE / "scripts"))
os.environ.setdefault("VS_ROOT", str(RADICE))
import render


class Motori(unittest.TestCase):
    def test_file_e_comandi_dichiarati_esistono(self):
        self.assertEqual(set(render.SCENE), {None, "whiteboard", "cartoon", "cutout", "cartoon-3d"})
        for f in (*render.PYTHON.values(), "cartoon.mjs", "stickman.sh", "stili.sh"):
            self.assertTrue((RADICE / "scripts" / f).exists(), f)
        for t in [*(RADICE / "skills").glob("*/SKILL.md"), *(RADICE / "agents").glob("*.md"), *(RADICE / "modelli").glob("*.md")]:
            for rif in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", t.read_text(encoding="utf-8")):
                self.assertTrue((RADICE / rif.rstrip(".")).exists(), f"{t.parent.name}/{t.name}: {rif}")

    def test_sottotitoli_lunghi_divisi_solo_in_verticale(self):
        p = [{"text": w, "start": i / 2, "end": i / 2 + .4} for i, w in enumerate("the story of the scientists at Germany's Max Planck".split())]
        cap = {"lingua": "en", "words": p, "cues": [{"start": 0, "end": 5, "text": " ".join(w["text"] for w in p), "words": p}]}
        self.assertEqual(render.righe_corte(cap, "16:9"), cap["cues"])
        c = render.righe_corte(cap, "9:16")
        self.assertTrue(all(len(x["text"]) <= 24 for x in c), [x["text"] for x in c])
        self.assertEqual([w for x in c for w in x["words"]], p)
        self.assertEqual((c[0]["start"], c[-1]["end"]), (0, 5))
        for x, y in zip(c, c[1:]):
            self.assertEqual(x["end"], y["start"])
            self.assertNotIn(x["words"][-1]["text"], ("the", "of", "at"))
        una = {"lingua": "de", "cues": [{"start": 0, "end": 1, "text": "Geschwindigkeitsbegrenzung", "words": [p[0]]}]}
        self.assertEqual(render.righe_corte(una, "9:16"), una["cues"])

    def test_trova_i_fotogrammi_rotti_ma_non_gli_stacchi(self):
        import numpy as np
        y, x = np.mgrid[0:64, 0:64]
        scena = lambda t, base: np.where((x - 10 - t) ** 2 + (y - 32) ** 2 < 80, 230, base + x / 2).astype(np.uint8)  # un personaggio che si muove
        rotto = np.where((x // 8 + y // 8) % 2, 200, 30).astype(np.uint8)
        q = [scena(t, 60) for t in range(20)] + [scena(t, 140) for t in range(20)]  # stacco al 20
        with tempfile.TemporaryDirectory() as d:
            def video(fotogrammi):
                f = Path(d) / "v.mkv"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "64x64", "-r", "30", "-i", "-", "-c:v", "ffv1", str(f)], input=b"".join(i.tobytes() for i in fotogrammi), check=True)
                return f
            q[12] = q[12] + 25  # un lampo: stesso disegno, più chiaro
            self.assertEqual(render.fotogrammi_strani(video(q)), [])
            for i in (5, 18, 30, 31, 32):  # uno solo, uno vicino allo stacco, tre di fila
                q[i] = rotto
            self.assertEqual(render.fotogrammi_strani(video(q)), [5, 18, 30, 31, 32])


if __name__ == "__main__":
    unittest.main()

import os, re, sys, unittest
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


if __name__ == "__main__":
    unittest.main()

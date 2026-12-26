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


if __name__ == "__main__":
    unittest.main()

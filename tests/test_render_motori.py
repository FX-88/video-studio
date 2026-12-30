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

    def test_i_valori_di_style_descritti_esistono(self):
        leggi = lambda f: (RADICE / f).read_text(encoding="utf-8")
        catalogo = set(re.findall(r"styles/([\w-]+)/STYLE\.md", leggi("vendor/explainer-video/skills/explainer-video/references/style-catalog.md")))
        stili = leggi("skills/full-generation/SKILL.md").split("## `--style`")[1].split("## `--long-video`")[0]
        motori = dict(re.findall(r"^\| `([\w-]+)` \| `([\w-]+)` \|", stili, re.M))
        self.assertEqual(set(motori.values()), set(render.SCENE) - {None})
        ammessi = set(motori) | catalogo | {"B3", "B7"}
        for f, titolo in (("docs/guide.md", "### Values of `--style`"), ("docs/guide.md", "### I valori di `--style`")):
            tabelle = leggi(f).split(titolo)[1].split("\n## ")[0]
            voci = set(re.findall(r"^\| `([\w-]+)` \|", tabelle, re.M))
            self.assertGreater(len(voci), 15)
            self.assertEqual(voci - ammessi, set(), titolo)
        for f in ("README.md", "README.it.md", "docs/guide.md"):
            for riga in leggi(f).splitlines():
                if "/full-generation" in riga and "/stickman-video" not in riga and "/video-segments" not in riga:
                    self.assertEqual(set(re.findall(r"--style ([\w-]+)(?![\w|-])", riga)) - ammessi, set(), f"{f}: {riga[:80]}")

    def test_gli_oggetti_3d_descritti_esistono(self):
        qui = RADICE / "modelli/cartoon-3d"
        esistono = set(re.findall(r"^export const (\w+)", "".join((qui / f).read_text(encoding="utf-8") for f in ("oggetti.ts", "cose.ts", "effetti.ts", "citta.ts", "animali.ts", "officina.ts", "epoche.ts")), re.M))
        elenco = (RADICE / "modelli/cartoon-3d.md").read_text(encoding="utf-8").split("## Oggetti pronti")[1].split("## Risorse HD")[0]
        voci = {n for r in elenco.splitlines() if r.lstrip().startswith("- **") for n in re.findall(r"`(?:O\.)?([a-z]\w+)(?=\(|`)", r)}
        voci -= {"x", "y", "z", "ry", "scala", "schermo", "disegno", "vel", "seme", "luce", "gruppo", "dettaglio", "tubo", "colore", "stile", "da", "quando", "tramonto", "sella", "andatura", "posa"}
        self.assertGreater(len(voci), 150)
        self.assertEqual(voci - esistono, set())
        copiati = (RADICE / "scripts/render.py").read_text(encoding="utf-8")
        self.assertEqual([f.name for f in qui.glob("*.ts*") if f'"{f.name}"' not in copiati], [])

    def test_i_costumi_descritti_esistono(self):
        esistono = set(re.findall(r"^  (\w+): \{ base:", (RADICE / "modelli/cartoon-3d/costumi.ts").read_text(encoding="utf-8"), re.M))
        elenco = (RADICE / "modelli/cartoon-3d.md").read_text(encoding="utf-8").split("## Costumi")[1].split("Un popolo o un mestiere")[0]
        voci = {re.sub(r"\(.*", "", v).strip() for r in elenco.splitlines() if r.startswith("- **") for v in re.sub(r"\([^)]*\)", "", r.split("**:")[1]).strip(" .").split(",")}
        self.assertEqual(voci, esistono)
        testo = (RADICE / "modelli/cartoon-3d/costumi.ts").read_text(encoding="utf-8")
        tinte = re.findall(r'(\w+): "#', testo.split("export const CARNAGIONI = {")[1].split("}")[0])
        self.assertEqual(re.findall(r'"(\w+)"', (RADICE / "modelli/cartoon-3d.md").read_text(encoding="utf-8").split("`carnagione: ")[1].split("`")[0]), tinte)

    def test_le_espressioni_descritte_sono_quelle_del_motore(self):
        toon = (RADICE / "vendor/cartoon-3d/skills/cartoon-3d-short/templates/diorama/toon.ts").read_text(encoding="utf-8")
        ci_sono = set(re.findall(r'"(\w+)"', toon.split("type ExprV2 =")[1].split("export type Expr =")[0]))
        blocco = (RADICE / "modelli/cartoon-3d.md").read_text(encoding="utf-8").split("- **`volti`**")[1].split("- **`gesti`**")[0]
        voci = [re.sub(r" \(.*", "", v).strip() for r in re.sub(r"\([^)]*\)", "", blocco).splitlines()[1:] if ":" in r for v in r.split(":")[1].split(",")]
        self.assertEqual(sorted(voci), sorted(ci_sono))

    def test_segnala_le_scene_3d_spoglie(self):
        import numpy as np
        from PIL import Image
        pieno = np.random.default_rng(1).integers(0, 255, (533, 300), np.uint8)
        piatto = np.full((533, 300), 90, np.uint8)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "foglio.png"
            Image.fromarray(np.hstack([pieno, np.zeros((533, 6), np.uint8), piatto])).save(f)
            con, senza = "{ da: 0, disegna: (d) => <Diorama attori={[{ oggetti: [] }]} /> },", "{ da: where - 6, disegna: (d) => <Diorama /> },"
            self.assertEqual(render.scene_spoglie(con * 5 + senza * 2, f, [0], 14, "9:16"), [])
            p = " ".join(render.scene_spoglie(con + senza * 2, f, [0, 7], 14, "9:16"))
            self.assertIn("nessun personaggio tocca", " ".join(render.scene_spoglie(senza, f, [0], 2, "9:16")))
        self.assertNotIn("nessun personaggio tocca", p)
        for atteso in ("3 inquadrature in 14 s", "2 inquadrature su 3 senza personaggi", "a 7.0 s il 100%"):
            self.assertIn(atteso, p)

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

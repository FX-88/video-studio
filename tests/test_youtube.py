import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
try:
    import googleapiclient  # noqa: F401
except ImportError:
    raise unittest.SkipTest("librerie Google non installate")
import youtube


class YouTube(unittest.TestCase):
    def test_le_risposte_non_partono_senza_conferma(self):
        d = youtube.cartella("commenti")
        (d / "drafts_queue_yt.json").write_text(json.dumps([{"cid": "1", "author": "a", "comment_text": "ciao", "reply_text": "grazie"}]))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            youtube.rispondi(NS(conferma=False, limit=None))
        self.assertIn("DRY-RUN", out.getvalue())
        self.assertFalse((d / "posted_yt.json").exists())

    def test_nessuna_risposta_automatica_dell_autore(self):
        m = youtube.modulo_commenti("monitor_yt")
        self.assertEqual(m.draft_reply_for({"text": "system"}), (None, "manual:no-keyword-match"))
        self.assertEqual(m.INBOX_FILE.parent, youtube.cartella("commenti"))

    def test_senza_credenziali_si_ferma(self):
        for f in (youtube.commenti, lambda a: youtube.statistiche(NS(days=1, video=None, shorts=False)), lambda a: youtube.rispondi(NS(conferma=True, limit=1))):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                f(NS())


if __name__ == "__main__":
    unittest.main()

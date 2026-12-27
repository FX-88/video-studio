import contextlib, io, json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ.setdefault("VS_DATA", tempfile.mkdtemp())
import edits, profilo

SEGRETO = "token-finto-di-prova-123"


class Finto:
    """Imita Edits: schermate, progetti, linea temporale. La prima metà delle risposte è un flusso di eventi, come permette MCP."""
    def __init__(self):
        self.progetti, self.aperto, self.el, self.log, self.errore, self.rovescia = {"Vacanze": []}, None, [], [], None, False

    def usa(self, n, a):
        self.log.append((n, a))
        if n == self.errore:
            return {"ok": False, "error": "Sandbox bookmark unavailable"}
        if n == "appState":
            return {"screen": "editor" if self.aperto else "home"}
        if n == "newProject":
            self.aperto, self.el = "Senza titolo", []
        elif n == "openProject":
            if a["name"] not in self.progetti:
                return {"ok": False, "error": "no project"}
            self.aperto = a["name"]
        elif n == "setTitle":
            self.aperto = a["name"]; self.progetti[a["name"]] = self.el
        elif n == "title":
            return {"title": self.aperto} if self.aperto else {"ok": False, "error": "unknown tool (not in current manifest)"}
        elif n == "addMedia":
            i = f"e{len(self.el)}"; self.el.insert(0 if self.rovescia else len(self.el), {"id": i, "kind": a["audioKind"], "path": a["path"]}); return {"ok": True, "id": i}
        elif n == "reorderClip":
            x = next(e for e in self.el if e["id"] == a["id"]); self.el.remove(x); self.el.insert(a["position"], x)
        elif n in ("clips", "elements"):
            v = [e for e in self.el if n == "elements" or not e["kind"]]
            return {n: [{"id": e["id"], "startTime": float(i), "endTime": i + 1.0} for i, e in enumerate(v)]}
        elif n == "export":
            Path(a["path"]).write_bytes(b"x")
        elif n == "exportStatus":
            return {"state": "complete"}
        return {"ok": True}


def server(f):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.headers["Authorization"] != f"Bearer {SEGRETO}":
                self.send_response(403); self.end_headers(); return
            if "id" not in m:
                self.send_response(202); self.end_headers(); return
            if m["method"] == "tools/call":
                p = m["params"]; r = {"resultType": "complete", "content": [{"type": "text", "text": json.dumps(f.usa(p["name"], p["arguments"]))}]}
            elif m["method"] == "tools/list":
                r = {"tools": [{"name": n, "description": "text", "inputSchema": {"properties": {"id": {"type": "string"}}, "required": ["id"]}} for n in ("editText", "deleteProject")]}
            else:
                r = {}
            b = json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r})
            if m["id"] % 2:
                b = 'event: message\ndata: {"jsonrpc":"2.0","method":"notifications/progress"}\n\ndata: ' + b + "\n\n"
            self.send_response(200); self.send_header("Mcp-Session-Id", "s1"); self.end_headers(); self.wfile.write(b.encode())
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


class ProvaEdits(unittest.TestCase):
    def setUp(self):
        self.f = Finto(); self.s = server(self.f)
        self.p = (Path(tempfile.mkdtemp()) / "venere").resolve()
        for x in ("segments/01.mp4", "segments/02.mp4", "audio/voice.wav", "audio/music.wav"):
            (self.p / x).parent.mkdir(parents=True, exist_ok=True); (self.p / x).write_bytes(b"x")
        video = {"width": 1080, "height": 1920, "codec_name": "hevc", "r_frame_rate": "60/1"}
        for q in (mock.patch.object(edits, "PORTA", self.s.server_address[1]), mock.patch.object(edits, "ascolta", lambda: ""), mock.patch.object(edits, "token", lambda: SEGRETO),
                  mock.patch.object(edits, "probe", lambda f: {"video": video, "audio": "aac", "durata": 4.0}), mock.patch.object(profilo, "leggi", lambda: {"edits": "si"})):
            q.start(); self.addCleanup(q.stop)
        self.addCleanup(self.s.server_close); self.addCleanup(self.s.shutdown)

    def vs(self, *a, dati=None):
        o = io.StringIO()
        with mock.patch.object(sys, "argv", ["edits", *map(str, a)]), mock.patch.object(sys, "stdin", io.StringIO(json.dumps(dati))), contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
            try:
                edits.main(); c = 0
            except SystemExit as e:
                c = e.code or 0
        self.assertNotIn(SEGRETO, o.getvalue())
        return int(c), o.getvalue()

    def nomi(self): return [n for n, _ in self.f.log]

    def test_spento_di_norma(self):
        self.assertEqual(profilo.PREDEFINITI["edits"], "no")
        with mock.patch.object(profilo, "leggi", lambda: {}):
            c, o = self.vs("importa", self.p)
        self.assertEqual((c, self.f.log), (1, [])); self.assertIn("spento", o)

    def test_importa_in_un_progetto_nuovo_e_in_ordine(self):
        self.f.rovescia = True
        c, o = self.vs("importa", self.p)
        self.assertEqual(c, 0, o)
        self.assertEqual([Path(e["path"]).name for e in self.f.el if not e["kind"]], ["01.mp4", "02.mp4"])
        self.assertEqual({e["kind"] for e in self.f.el}, {"", "voiceover", "music"})
        self.assertEqual(self.f.progetti["Vacanze"], [])
        self.assertEqual(self.vs("importa", self.p)[0], 1)  # mai due progetti per la stessa cartella

    def test_non_tocca_altri_progetti(self):
        self.vs("importa", self.p)
        self.f.aperto = "Vacanze"; self.f.log.clear()
        for cmd in (["chiama", self.p], ["esporta", self.p], ["fotogrammi", self.p, "1"]):
            c, o = self.vs(*cmd, dati=[["addText", {"text": "ciao"}]])
            self.assertEqual(c, 1); self.assertIn("unico progetto", o)
        self.assertEqual(set(self.nomi()), {"appState", "title"})
        self.f.aperto = "Vacanze"
        altra = self.p.parent / "altra"; (altra / "segments").mkdir(parents=True); (altra / "segments/01.mp4").write_bytes(b"x")
        self.assertIn("chiudilo tu", self.vs("importa", altra)[1]); self.assertEqual(self.f.aperto, "Vacanze")

    def test_riapre_il_suo_dalla_schermata_iniziale(self):
        self.vs("importa", self.p); self.f.aperto = None
        c, o = self.vs("chiama", self.p, dati=[["addText", {"text": "ciao"}]])
        self.assertEqual(c, 0, o); self.assertIn("addText", self.nomi())

    def test_strumenti_e_file_vietati_fermano_tutto_prima_di_iniziare(self):
        self.vs("importa", self.p); self.f.log.clear()
        for cattiva in (["deleteProject", {"id": "1"}], ["startVoiceoverRecording", {}], ["export", {"path": str(self.p / "x.mp4")}], ["addOverlay", {"path": "/etc/hosts"}], ["addOverlay", {"path": str(self.p / "../fuori.png")}]):
            self.assertEqual(self.vs("chiama", self.p, dati=[["addText", {"text": "a"}], cattiva])[0], 1, cattiva)
        self.assertEqual(self.f.log, [])
        self.assertNotIn("deleteProject", self.vs("strumenti", self.p, "text")[1])

    def test_si_ferma_a_40_e_riprende_solo_con_continua(self):
        self.vs("importa", self.p)
        self.assertEqual(self.vs("chiama", self.p, dati=[["clips", {}]] * 40)[0], 0)
        c, o = self.vs("chiama", self.p, dati=[["clips", {}]])
        self.assertEqual(c, 1); self.assertIn("chiedi se continuare", o)
        self.assertEqual(self.vs("chiama", self.p, "--continue", dati=[["clips", {}]])[0], 0)

    def test_errore_a_meta_ferma_il_gruppo(self):
        self.vs("importa", self.p); self.f.errore = "setVolume"
        c, o = self.vs("chiama", self.p, dati=[["addText", {}], ["setVolume", {}], ["trim", {}]])
        self.assertEqual(c, 1); self.assertIn("1 di 3", o); self.assertNotIn("trim", self.nomi())

    def test_esporta_senza_sovrascrivere(self):
        self.vs("importa", self.p)
        self.assertEqual([self.vs("esporta", self.p)[0] for _ in range(2)], [0, 0])
        self.assertEqual(len(list((self.p / "edits").glob("*.mp4"))), 2)
        imp = next(a for n, a in self.f.log if n == "setExportSettings")
        self.assertTrue({"resolutionType", "aspectRatio", "quality", "resolution"} <= set(imp))

    def test_token_rifiutato_o_programma_sbagliato(self):
        with mock.patch.object(edits, "token", lambda: "vecchio"):
            self.assertIn("rifiuta il token", self.vs("importa", self.p)[1])
        with mock.patch.object(edits, "ascolta", lambda: "non è Edits"), mock.patch.object(edits, "token", side_effect=AssertionError("token letto")):
            self.assertIn("non è Edits", self.vs("importa", self.p)[1])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Ritocchi in Edits per Mac tramite il suo server locale (Settings > Automation). Spento finché il profilo non dice edits: si.

  vs DATI edits stato                            che cosa manca per usarlo
  vs DATI edits importa    PEZZI                 crea un progetto NUOVO con i pezzi di "vs DATI pezzi"
  vs DATI edits strumenti  PEZZI parola          strumenti ammessi che contengono la parola, con gli argomenti
  vs DATI edits chiama     PEZZI [--continue] < x.json    più modifiche in una volta: [["addText", {"text": "Ciao", ...}], ...]
  vs DATI edits fotogrammi PEZZI 1.5,4,9         foglio di controllo del montaggio
  vs DATI edits esporta    PEZZI                 esporta in PEZZI/edits/ e verifica il file

Lavora solo sul progetto creato da "importa" e solo con file dentro PEZZI. Dopo 40 chiamate si ferma: --continue ne concede altre 40.
Il token sta nel Portachiavi (servizio "video-studio-edits"): lo salva l'utente e non viene mai stampato.
Edits non ha documentazione pubblica: nomi e comportamenti vengono dalle versioni 454-455, schema 2026.10.19-1.
"""
import argparse
import base64
import datetime
import http.client
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import profilo
from comune import esci, leggi_json, probe, scrivi_json, sotto

PORTA, LIMITE = 19501, 40
APP, SQUADRA = "com.burbn.basel.mac", "777W53UFB2"  # identificativo di Edits e Team ID di Instagram, Inc.
# Solo questi. Restano fuori apposta: gestione dei progetti, registrazione dal microfono, font dell'account, musica con licenza (muta nell'esportazione) e ciò che non conosciamo.
LETTURA = set("""appState state title clips elements tracks transitions captions getCapabilities getElement getTransform getTransformKeyframes getCanvas getColor getSound getVolume
    getAdjustState getCatalogItem listCatalog listCatalogKinds listCaptionStyles listEffects listFilters listFonts listSpeedCurvePresets listTextAnimations listTextPresets listTransitionsCatalog
    beatMarkers findPauses detectCuts detectSubjects quietPoint loudness audioLevels audioOnsets transcribeClip describeClip jobStatus projectDynamicRange""".split())
SCRITTURA = set("""addText editText setTextFont setTextStyle setTextPosition setTextAnimation setTextVisibility setEmphasis applyTextPreset addShape addOverlay addMedia addTransition addAdjustmentLayer
    generateCaptions editCaption splitCaption mergeCaptions deleteCaptions setCaptionStyle setCaptionHighlights setCaptionHighlightColor
    move moveToLayer reorderClip trim splitAt slipClip duplicate replaceElementMedia selectById clearSelection delete undo redo
    setTransform setTransformKeyframe setTransformKeyframes removeTransformKeyframe setCrop clearCrop setOpacity setMask setFlip setLayerVisibility autoReframe convertToOverlay convertToMain
    setVolume setSound setFade setDucking setSpeed setSpeedCurve applyFilter applyEffect applyLUT removeCatalogItem updateCatalogItem setColorGrade setColorWheel setCurve setHSL""".split())


# ---------------------------------------------------------------- collegamento
def token() -> str:
    r = subprocess.run(["security", "find-generic-password", "-s", "video-studio-edits", "-w"], capture_output=True, text=True)
    return r.stdout.strip()


def installata() -> bool:
    return bool(subprocess.run(["mdfind", f"kMDItemCFBundleIdentifier == '{APP}'"], capture_output=True, text=True).stdout.strip())


def ascolta() -> str:
    """'' se sulla porta risponde davvero Edits, altrimenti il motivo. Un altro programma potrebbe occuparla per farsi dare il token."""
    pid = subprocess.run(["/usr/sbin/lsof", "-nP", f"-iTCP:{PORTA}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True).stdout.split()
    if not pid:
        return "Edits è chiusa, oppure in Settings > Automation il server è spento"
    firma = f'anchor apple generic and identifier "{APP}" and certificate leaf[subject.OU] = "{SQUADRA}"'
    if any(subprocess.run(["/usr/bin/codesign", "--verify", f"-R={firma}", p], capture_output=True).returncode for p in pid):
        return f"sulla porta {PORTA} risponde un programma che non è Edits: il token non è stato inviato"
    return ""


class Edits:
    def __init__(self):
        if motivo := ascolta():
            esci(motivo)
        self._token, self._sessione, self._n = token(), None, 0
        if not self._token:
            esci("nel Portachiavi manca il token di Edits: lo aggiunge l'utente, vedi /setup --edits on")
        self._rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "video-studio", "version": "1"}})
        self._rpc("notifications/initialized", None, avviso=True)

    def _rpc(self, metodo: str, parametri: dict | None, avviso: bool = False) -> dict:
        corpo = {"jsonrpc": "2.0", "method": metodo, **({"params": parametri} if parametri is not None else {})}
        if not avviso:
            self._n += 1
            corpo["id"] = self._n
        testate = {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                   **({"Mcp-Session-Id": self._sessione} if self._sessione else {})}
        c = http.client.HTTPConnection("127.0.0.1", PORTA, timeout=300)  # diretto: nessun proxy e nessun reindirizzamento vede il token
        try:
            c.request("POST", "/mcp", json.dumps(corpo).encode(), testate)
            r = c.getresponse()
            testo = r.read().decode("utf-8", "replace")
        except OSError as e:
            esci(f"Edits non risponde ({type(e).__name__}). Prima di ripetere una modifica controlla se è già stata applicata.")
        finally:
            c.close()
        self._sessione = r.getheader("Mcp-Session-Id") or self._sessione
        if r.status in (401, 403):
            esci("Edits rifiuta il token: probabilmente è stato rigenerato. L'utente deve salvare quello nuovo nel Portachiavi.")
        if r.status >= 400:
            esci(f"Edits ha risposto con l'errore HTTP {r.status}")
        if avviso:
            return {}
        for m in messaggi(testo):
            if m.get("id") == self._n:
                if "error" in m:
                    return {"_errore": m["error"].get("message", str(m["error"]))}
                return m["result"]
        esci("risposta di Edits non riconosciuta: la versione installata potrebbe essere cambiata")

    def strumenti(self) -> list:
        out, cursore = [], None
        while True:
            r = self._rpc("tools/list", {"cursor": cursore} if cursore else {})
            out += r.get("tools", [])
            cursore = r.get("nextCursor")
            if not cursore:
                return out

    def usa(self, nome: str, **argomenti):
        """Esegue uno strumento. Restituisce il risultato già letto, oppure {'_errore': ...}. Le immagini diventano byte."""
        r = self._rpc("tools/call", {"name": nome, "arguments": argomenti})
        if "_errore" in r:
            return r
        testi = [x["text"] for x in r.get("content", []) if x.get("type") == "text"]
        try:
            esito = json.loads(testi[-1]) if testi else {}
        except ValueError:
            esito = testi[-1]
        if r.get("isError") or (isinstance(esito, dict) and (esito.get("ok") is False or esito.get("error"))):
            return {"_errore": esito if isinstance(esito, str) else esito.get("error") or esito.get("message") or json.dumps(esito)}
        immagini = [base64.b64decode(x["data"]) for x in r.get("content", []) if x.get("type") == "image"]
        return {**(esito if isinstance(esito, dict) else {"risultato": esito}), "_immagini": immagini} if immagini else esito

    def deve(self, nome: str, **argomenti):
        r = self.usa(nome, **argomenti)
        if isinstance(r, dict) and "_errore" in r:
            aiuto = " Edits legge solo i file che può aprire: importane uno a mano dalla cartella (File > Import), poi riprova." if any(x in str(r["_errore"]).lower() for x in ("bookmark", "sandbox", "permission")) else ""
            esci(f"{nome}: {r['_errore']}.{aiuto}")
        return r


def messaggi(testo: str) -> list:
    """Messaggi JSON-RPC, da una risposta semplice o da un flusso di eventi."""
    if testo.lstrip().startswith(("{", "[")):
        d = json.loads(testo)
        return d if isinstance(d, list) else [d]
    out, dati = [], []
    for riga in [*testo.splitlines(), ""]:
        if riga.startswith("data:"):
            dati.append(riga[5:].removeprefix(" "))
        elif not riga and dati:
            out.append(json.loads("\n".join(dati)))
            dati = []
    return out


# ---------------------------------------------------------------- regole
def titolo_aperto(e: Edits) -> str:
    r = e.usa("title")
    return str(next((r[k] for k in ("title", "name", "risultato") if k in r), "")) if isinstance(r, dict) else str(r)


def schermata(e: Edits) -> str:
    for _ in range(30):
        r = e.deve("appState")
        if r.get("screen") != "loading":
            return r.get("screen", "")
        time.sleep(1)
    esci("Edits è ancora in caricamento: riprova tra poco")


def solo_nostro(e: Edits, s: dict):
    if titolo_aperto(e) != s["progetto"]:
        esci(f"in Edits non è aperto \"{s['progetto']}\", l'unico progetto che posso modificare. Chiudi quello aperto, oppure rimetti questo nome se l'hai cambiato.")


def progetto(pezzi: Path) -> tuple:
    """Collegamento a Edits con aperto il progetto di questa cartella."""
    s = leggi_json(pezzi / "edits.json") if (pezzi / "edits.json").exists() else esci("prima serve: edits importa PEZZI")
    e = Edits()
    if schermata(e) != "editor":
        e.deve("openProject", name=s["progetto"])
        schermata(e)
    solo_nostro(e, s)  # se è aperto un altro progetto ci si ferma: chiuderlo spetta all'utente
    return e, s


def conta(pezzi: Path, s: dict, quante: int):
    if s["chiamate"] + quante > s["limite"]:
        esci(f"{s['chiamate']} chiamate già fatte su {s['limite']}: ne servono altre {quante}. Fermati, riassumi all'utente e chiedi se continuare; solo dopo il suo sì usa --continue.")
    s["chiamate"] += quante
    scrivi_json(pezzi / "edits.json", s)  # prima di eseguire: un errore a metà conta comunque


def ammessa(nome: str, argomenti: dict, pezzi: Path):
    if nome not in LETTURA | SCRITTURA:
        esci(f"\"{nome}\" non è tra gli strumenti ammessi. Cerca con: edits strumenti PEZZI parola")
    for k, v in argomenti.items():
        if "path" in k.lower() and not Path(str(v)).resolve().is_relative_to(pezzi):
            esci(f"{nome}: {k} deve essere un file dentro {pezzi}")


# ---------------------------------------------------------------- comandi
def stato(a):
    mac = platform.system() == "Darwin" and platform.machine() == "arm64"
    voci = [("Attivo nel profilo", profilo.leggi().get("edits") == "si", "/setup --edits on"), ("Mac con chip Apple", mac, "Edits funziona solo lì")]
    if mac:
        motivo = ascolta()
        voci += [("Edits installata", installata(), "scaricala dal sito ufficiale, edits.instagram.com/desktop"), ("Token nel Portachiavi", bool(token()), "lo aggiunge l'utente, vedi /setup --edits on"), ("Server di Edits acceso", not motivo, motivo)]
    for nome, ok, rimedio in voci:
        print(f"{'OK    ' if ok else 'MANCA '} {nome}" + ("" if ok else f" -> {rimedio}"))
    raise SystemExit(not all(ok for _, ok, _ in voci))


def importa(a):
    p = a.pezzi
    if (p / "edits.json").exists():
        esci(f"questa cartella ha già un progetto in Edits: \"{leggi_json(p / 'edits.json')['progetto']}\"")
    segmenti = sorted(sotto(p, "segments").glob("*.mp4"))
    if not segmenti:
        esci(f"in {p} non ci sono pezzi: prima /edit-handoff")
    verticale = (v := probe(segmenti[0])["video"])["height"] > v["width"]
    e = Edits()
    nome = f"{p.name} video-studio {datetime.datetime.now():%m%d-%H%M%S}"  # unico: è ciò che distingue il nostro progetto dagli altri
    if schermata(e) == "editor":
        esci("in Edits è aperto un progetto: chiudilo tu e riprova, così non rischio di toccarlo")
    e.deve("newProject")
    schermata(e)
    e.deve("setTitle", name=nome)
    s = {"progetto": nome, "chiamate": 0, "limite": LIMITE, "formato": "9:16" if verticale else "16:9"}
    scrivi_json(p / "edits.json", s)
    solo_nostro(e, s)
    e.deve("setCanvas", aspect="nineBySixteen" if verticale else "sixteenByNine", frameRate=30)
    e.deve("setProjectDynamicRange", range="SDR")
    ids = [e.deve("addMedia", path=str(f), audioKind="").get("id") for f in segmenti]
    for nomi, tipo in ((("voice", "voce"), "voiceover"), (("music", "musica"), "music"), (("effects", "effetti"), "soundEffect")):  # il secondo nome è quello fino alla 0.8
        for f in [x for n in nomi if (x := p / f"audio/{n}.wav").exists()][:1]:
            r = e.deve("addMedia", path=str(f), audioKind=tipo)
            e.deve("move", id=r["id"], toSeconds=0)
    clip = lambda: [c["id"] for c in sorted((c for c in e.deve("clips", limit=5000)["clips"] if c["id"] in ids), key=lambda c: c["startTime"])]
    if clip() != ids:
        for i, x in enumerate(ids):
            e.deve("reorderClip", id=x, position=i)
        if clip() != ids:
            esci(f"i segmenti non sono in ordine nel progetto \"{nome}\": sistemali a mano in Edits, seguendo order.txt")
    e.deve("saveProject")
    print(json.dumps({"progetto": nome, "segmenti": len(ids), "formato": s["formato"], "sottotitoli": "non importati: subtitles.srt va aggiunto a mano, oppure generateCaptions"}, ensure_ascii=False, indent=1))


def strumenti(a):
    e, _ = progetto(a.pezzi)
    for t in e.strumenti():
        if t["name"] in LETTURA | SCRITTURA and a.parola.lower() in (t["name"] + t.get("description", "")).lower():
            sch = t.get("inputSchema", {})
            arg = ", ".join(f"{k}{'' if k in sch.get('required', []) else '?'}: {'|'.join(map(str, v['enum'])) if 'enum' in v else v.get('type', '')}" for k, v in sch.get("properties", {}).items())
            print(f"{t['name']}({arg})\n   {t.get('description', '')[:200]}")


def chiama(a):
    lista = json.load(sys.stdin)
    if not isinstance(lista, list) or not all(isinstance(x, list) and len(x) == 2 and isinstance(x[0], str) and isinstance(x[1], dict) for x in lista):
        esci('serve un elenco: [["strumento", {"argomento": valore}], ...]')
    for nome, arg in lista:  # tutte controllate prima di eseguirne una
        ammessa(nome, arg, a.pezzi)
    e, s = progetto(a.pezzi)
    if a.continua:
        s["limite"] = s["chiamate"] + LIMITE
    conta(a.pezzi, s, len(lista))
    fatte = 0
    for nome, arg in lista:
        if nome in SCRITTURA:
            solo_nostro(e, s)  # a ogni modifica: l'utente può aver cambiato progetto nel frattempo
        r = e.usa(nome, **arg)
        if isinstance(r, dict):
            r.pop("_immagini", None)
        testo = json.dumps(r, ensure_ascii=False)
        print(f"{nome}: {testo[:1500]}{' ...[tagliato]' if len(testo) > 1500 else ''}")
        if isinstance(r, dict) and "_errore" in r:
            print(f"Fermato qui: {fatte} di {len(lista)} eseguite.")
            break
        fatte += 1
    if any(n in SCRITTURA for n, _ in lista[:fatte]):
        e.deve("saveProject")
    print(f"Chiamate: {s['chiamate']} su {s['limite']}")
    raise SystemExit(fatte < len(lista))


def fotogrammi(a):
    tempi = [float(x) for x in a.tempi.split(",")]
    if len(tempi) > 12:
        esci("al massimo 12 fotogrammi per foglio")
    e, s = progetto(a.pezzi)
    conta(a.pezzi, s, 1)
    r = e.deve("frameSheet", times=",".join(map(str, tempi)), columns=min(4, len(tempi)), cellWidth=320)
    if not r.get("_immagini"):
        esci("Edits non ha restituito immagini")
    out = a.pezzi / "edits" / f"sheet-{s['chiamate']:03d}.png"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(r["_immagini"][0])
    print(out)


def esporta(a):
    e, s = progetto(a.pezzi)
    d = a.pezzi / "edits"
    d.mkdir(exist_ok=True)
    out = next(f for i in range(1, 1000) if not (f := d / f"{a.pezzi.name}-{i}.mp4").exists())
    verticale = s["formato"] == "9:16"
    w, h = (1080, 1920) if verticale else (1920, 1080)
    durata = max(x["endTime"] for x in e.deve("elements", limit=5000)["elements"])
    # Se manca uno di questi valori l'esportazione non parte, senza dare errore.
    e.deve("setExportSettings", resolutionType="HD", resolution=f"{w}x{h}", aspectRatio="nineBySixteen" if verticale else "sixteenByNine", quality="High", frameRate=30, dynamicRange="SDR")
    e.deve("export", path=str(out))
    fine = time.time() + max(600, durata * 10)
    while (st := e.deve("exportStatus")).get("state") != "complete":
        if st.get("state") in ("failed", "error", "cancelled") or time.time() > fine:
            esci(f"esportazione non riuscita: {json.dumps(st, ensure_ascii=False)[:400]}")
        time.sleep(2)
    if not out.exists():
        esci("Edits dice di aver finito, ma il file non c'è")
    v = probe(out)
    esiti = {f"formato {w}x{h}": (v["video"]["width"], v["video"]["height"]) == (w, h), "audio presente": bool(v["audio"]), f"durata {durata:.1f} s": abs(v["durata"] - durata) <= .5}
    print(out)
    for k, ok in esiti.items():
        print(f"{'OK    ' if ok else 'ERRORE'} {k}" + ("" if ok else f": trovato {v['video']['width']}x{v['video']['height']}, audio {v['audio']}, {v['durata']:.1f} s"))
    print(f"Codec {v['video']['codec_name']}, {v['video']['r_frame_rate']} fotogrammi al secondo")
    raise SystemExit(not all(esiti.values()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("stato").set_defaults(f=stato)
    for nome, f in (("importa", importa), ("strumenti", strumenti), ("chiama", chiama), ("fotogrammi", fotogrammi), ("esporta", esporta)):
        x = s.add_parser(nome)
        x.add_argument("pezzi", type=lambda v: Path(v).expanduser().resolve())
        x.set_defaults(f=f)
        if nome == "strumenti":
            x.add_argument("parola")
        elif nome == "fotogrammi":
            x.add_argument("tempi")
        elif nome == "chiama":
            x.add_argument("--continue", dest="continua", action="store_true", help="solo dopo il sì dell'utente: altre 40 chiamate")
    a = p.parse_args()
    if a.cmd != "stato" and profilo.leggi().get("edits") != "si":
        esci("il collegamento a Edits è spento. Si accende con /setup --edits on")
    a.f(a)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""YouTube e TikTok con gli script di tyler-skills, senza modificarli: percorsi, credenziali e conferme sono quelli del plugin.

Senza credenziali:
  vs DATI youtube pubblico @canale [--max 40]            video pubblici di un canale, con yt-dlp
Con l'accesso Google (DATI/google/client.json, creato dall'utente in Google Cloud):
  vs DATI youtube accesso                                  stato delle credenziali
  vs DATI youtube statistiche [--days 28] [--video ID] [--shorts]
  vs DATI youtube carica LAVORO [--privacy private|unlisted|public] [--publish-at ISO] [--confirm]
  vs DATI youtube commenti                                 nuovi commenti senza risposta, sola lettura
  vs DATI youtube bozza --cid ID --reply "testo"           mette una risposta in coda, non la invia
  vs DATI youtube rispondi [--limit N] [--confirm]        senza --confirm mostra soltanto
Con Apify (chiave nel Portachiavi, servizio "video-studio-apify"):
  vs DATI youtube tiktok-tendenze --hashtags a b [--timeframe "3 months"] [--limit 50]
  vs DATI youtube tiktok-profilo @nome [--limit 50]
"""
import argparse
import importlib.util
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

from comune import esci, leggi_json
from testi import VOCI_SEO, controlla_seo, sezioni, video_di

TYLER = Path(__file__).resolve().parent.parent / "vendor/tyler-skills"
os.environ["SKILLS_VENV"] = "1"  # gli script non devono riavviarsi in un altro ambiente


def cartella(nome: str) -> Path:
    d = Path(os.environ["VS_DATA"]) / nome
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)  # contiene credenziali
    return d


def carica_modulo(percorso: str):
    f = TYLER / percorso
    spec = importlib.util.spec_from_file_location(f.stem, f)
    m = importlib.util.module_from_spec(spec)
    sys.modules[f.stem] = m
    spec.loader.exec_module(m)
    return m


def credenziali() -> Path:
    f = cartella("google") / "client.json"
    if not f.exists():
        esci(f"manca l'accesso Google. Crea un client OAuth di tipo Desktop in Google Cloud, con YouTube Data API v3 e YouTube Analytics API attive, e salva il file come {f}")
    return f


def avvia(modulo, argomenti: list):
    sys.argv = [modulo.__name__] + [str(a) for a in argomenti]
    modulo.main()


# ---------------------------------------------------------------- lettura
def viste_singole(ids: list) -> dict:
    """Gli Short non hanno visualizzazioni nell'elenco del canale: si leggono dalla pagina di ogni video, a gruppi in parallelo."""
    gruppi = [g for g in (ids[i::4] for i in range(4)) if g]
    bin_ = str(Path(os.environ["VS_DATA"]) / "venv/bin/yt-dlp")
    p = [subprocess.Popen([bin_, "--skip-download", "--no-warnings", "--ignore-errors", "--print", "%(id)s %(view_count)s", *[f"https://www.youtube.com/watch?v={i}" for i in g]],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for g in gruppi]
    righe = [r.split() for x in p for r in x.communicate()[0].splitlines()]
    return {r[0]: int(r[1]) for r in righe if len(r) == 2 and r[1].isdigit()}


def pubblico(a):
    canale = a.canale if a.canale.startswith("http") else "https://www.youtube.com/" + (a.canale if a.canale.startswith("@") else "@" + a.canale)
    out = {"canale": canale}
    for tipo in ("videos", "shorts"):
        cmd = [str(Path(__file__).parent / "yt-dlp-it"), "--flat-playlist", "--playlist-end", str(a.max), "--no-warnings", "-J", f"{canale.rstrip('/')}/{tipo}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            out[tipo] = []
            out.setdefault("avvisi", []).append(f"{tipo}: {r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else 'nessun dato'}")
            continue
        d = json.loads(r.stdout)
        out.setdefault("nome", d.get("channel") or d.get("title"))
        out.setdefault("iscritti", d.get("channel_follower_count"))
        out[tipo] = [{"titolo": v.get("title"), "visualizzazioni": v.get("view_count"), "durata_s": v.get("duration"), "id": v.get("id")} for v in d.get("entries") or []]
    tutti = out["videos"] + out["shorts"]
    singole = viste_singole([v["id"] for v in tutti if v["visualizzazioni"] is None])
    for v in tutti:
        v["visualizzazioni"] = v["visualizzazioni"] if v["visualizzazioni"] is not None else singole.get(v["id"])
    if not tutti:
        esci(f"nessun video trovato per {a.canale}: {'; '.join(out.get('avvisi', []))}")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def accesso(a):
    g = cartella("google")
    print(json.dumps({"client": (g / "client.json").exists(), "caricamento": (g / "token-upload.json").exists(), "statistiche": (g / "token-analytics.json").exists(),
                      "commenti": (g / "token-commenti.json").exists(), "cartella": str(g)}, ensure_ascii=False, indent=1))


def statistiche(a):
    client = credenziali()
    m = carica_modulo("yt-analytics/yt_analytics.py")
    m.CREDS_FILE, m.TOKEN_FILE = client, client.parent / "token-analytics.json"
    avvia(m, ["--json", "--days", a.days, *(["--video", a.video] if a.video else []), *(["--shorts"] if a.shorts else [])])


# ---------------------------------------------------------------- caricamento
def piano_caricamento(lavoro: Path, privacy: str, quando: str | None) -> dict:
    stile, testo = leggi_json(lavoro / "style.json"), (lavoro / "seo.txt").read_text(encoding="utf-8") if (lavoro / "seo.txt").exists() else esci(f"manca {lavoro / 'seo.txt'}")
    s, video = sezioni(testo, VOCI_SEO), video_di(lavoro)
    from comune import probe
    if errori := controlla_seo(testo, stile["formato"], probe(video)["durata"]):
        esci("seo.txt non è pronto: " + "; ".join(errori))
    if quando and privacy != "private":
        esci("un video programmato va caricato con --privacy private: YouTube lo pubblica da solo all'ora scelta")
    capitoli = f"\n\nCapitoli\n{s['CAPITOLI']}" if s.get("CAPITOLI") else ""
    copertina = lavoro / f"copertina-{stile['formato'].replace(':', 'x')}.png"
    return {"video": str(video), "titolo": s["TITOLO"], "descrizione": f"{s['DESCRIZIONE YOUTUBE']}{capitoli}\n\nFonti\n{s['FONTI']}\n\n{s['HASHTAG']}", "tag": s["TAG YOUTUBE"],
            "copertina": str(copertina) if copertina.exists() else None, "privacy": privacy, "pubblicazione": quando}


def carica(a):
    p = piano_caricamento(a.lavoro.resolve(), a.privacy, a.publish_at)
    if not a.conferma:
        print(json.dumps({"NON CARICATO": "manca --confirm. Mostra questo piano all'utente e aspetta il suo ok.", **p}, ensure_ascii=False, indent=1))
        return
    client = credenziali()
    m = carica_modulo("yt-upload/yt.py")
    m.CREDS_PATH, m.TOKEN_PATH = str(client), str(client.parent / "token-upload.json")
    desc = cartella("google") / "descrizione.txt"
    desc.write_text(p["descrizione"], encoding="utf-8")
    avvia(m, ["upload", "--video", p["video"], "--title", p["titolo"], "--description-file", desc, "--tags", p["tag"], "--category", "27", "--privacy", p["privacy"],
              *(["--publish-at", p["pubblicazione"]] if p["pubblicazione"] else []), *(["--thumbnail", p["copertina"]] if p["copertina"] else [])])


# ---------------------------------------------------------------- commenti
def modulo_commenti(nome: str):
    d = cartella("commenti")
    sys.path.insert(0, str(TYLER / "yt-replier"))
    auth = carica_modulo("yt-replier/auth_yt.py")
    auth.CREDS_PATH, auth.TOKEN_PATH = str(cartella("google") / "client.json"), str(cartella("google") / "token-commenti.json")
    m = carica_modulo(f"yt-replier/{nome}.py")
    for costante in ("DATA_DIR", "LAST_FILE", "INBOX_FILE", "DRAFTS_QUEUE", "DRAFTS_MD", "POSTED_FILE", "CHANNEL_ID_FILE", "DEFAULT_QUEUE", "QUEUE_FILE"):
        if hasattr(m, costante):
            setattr(m, costante, d if costante == "DATA_DIR" else d / getattr(m, costante).name)
    if hasattr(m, "KEYWORD_REPLIES"):
        m.KEYWORD_REPLIES = {}  # erano risposte automatiche con il link alla community dell'autore
        m.notify_mac = lambda *_: None
    return m


def commenti(a):
    credenziali()
    avvia(modulo_commenti("monitor_yt"), [])
    f = cartella("commenti") / "inbox_yt.json"
    print(json.dumps(leggi_json(f) if f.exists() else [], ensure_ascii=False, indent=1))


def bozza(a):
    avvia(modulo_commenti("queue_draft_yt"), ["--cid", a.cid, "--reply", a.reply])


def rispondi(a):
    if a.conferma:
        credenziali()
    avvia(modulo_commenti("reply_yt"), [*(["--post"] if a.conferma else []), *(["--limit", a.limit] if a.limit else [])])


# ---------------------------------------------------------------- TikTok
def chiave_apify() -> str:
    if v := os.environ.get("APIFY_API_TOKEN"):
        return v
    cmd = ["security", "find-generic-password", "-s", "video-studio-apify", "-w"] if platform.system() == "Darwin" else ["secret-tool", "lookup", "service", "video-studio-apify"]
    try:
        v = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    except OSError:
        v = ""
    if not v:
        esci("TikTok è spento: serve una chiave Apify, che può avere costi. L'utente la salva da solo nel Portachiavi, servizio \"video-studio-apify\".")
    return v


def tiktok_tendenze(a):
    chiave = chiave_apify()
    m = carica_modulo("tiktok/scrape_tiktok.py")
    m.load_api_token = lambda: chiave
    avvia(m, ["--hashtags", *[h.lstrip("#") for h in a.hashtags], "--timeframe", a.timeframe, "--limit", a.limit, "--raw-json", "--output", cartella("tiktok")])


def tiktok_profilo(a):
    chiave = chiave_apify()
    prima, Path.home = Path.home, staticmethod(lambda: cartella("tiktok"))  # il modulo crea il database sotto la home appena caricato
    try:
        sys.path.insert(0, str(TYLER / "tiktok-analytics"))
        m = carica_modulo("tiktok-analytics/scrape_profile.py")
    finally:
        Path.home = prima
    m.load_api_token = lambda: chiave
    avvia(m, [a.nome, "--limit", a.limit])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    x = s.add_parser("pubblico"); x.add_argument("canale"); x.add_argument("--max", type=int, default=40); x.set_defaults(f=pubblico)
    x = s.add_parser("accesso"); x.set_defaults(f=accesso)
    x = s.add_parser("statistiche"); x.add_argument("--days", type=int, default=28); x.add_argument("--video"); x.add_argument("--shorts", action="store_true"); x.set_defaults(f=statistiche)
    x = s.add_parser("carica"); x.add_argument("lavoro", type=Path); x.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private"); x.add_argument("--publish-at"); x.add_argument("--confirm", dest="conferma", action="store_true"); x.set_defaults(f=carica)
    x = s.add_parser("commenti"); x.set_defaults(f=commenti)
    x = s.add_parser("bozza"); x.add_argument("--cid", required=True); x.add_argument("--reply", required=True); x.set_defaults(f=bozza)
    x = s.add_parser("rispondi"); x.add_argument("--limit", type=int); x.add_argument("--confirm", dest="conferma", action="store_true"); x.set_defaults(f=rispondi)
    x = s.add_parser("tiktok-tendenze"); x.add_argument("--hashtags", nargs="+", required=True); x.add_argument("--timeframe", default="3 months"); x.add_argument("--limit", type=int, default=50); x.set_defaults(f=tiktok_tendenze)
    x = s.add_parser("tiktok-profilo"); x.add_argument("nome"); x.add_argument("--limit", type=int, default=50); x.set_defaults(f=tiktok_profilo)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()

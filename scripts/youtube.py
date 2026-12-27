#!/usr/bin/env python3
"""YouTube e TikTok con gli script di tyler-skills, senza modificarli: percorsi, credenziali e conferme sono quelli del plugin.

Senza credenziali:
  vs DATI youtube pubblico @canale [--max 40]            video pubblici di un canale, con yt-dlp
Con l'accesso Google (DATI/google/client.json, creato dall'utente in Google Cloud):
  vs DATI youtube accesso                                  stato delle credenziali
  vs DATI youtube collega                                  apre l'accesso, se serve, e prova a leggere canale e statistiche
  vs DATI youtube statistiche [--days 28] [--video ID] [--shorts]
  vs DATI youtube retention CARTELLA [--format 9:16] [--video ID]   dove il pubblico abbandona; senza ID propone i video simili
  vs DATI youtube carica LAVORO [--privacy private|unlisted|public] [--publish-at ISO] [--confirm]
  vs DATI youtube commenti                                 nuovi commenti senza risposta, sola lettura
  vs DATI youtube bozza --cid ID --reply "testo"           mette una risposta in coda, non la invia
  vs DATI youtube rispondi [--limit N] [--confirm]        senza --confirm mostra soltanto
Con Apify (chiave nel Portachiavi, servizio "video-studio-apify"):
  vs DATI youtube tiktok-tendenze --hashtags a b [--timeframe "3 months"] [--limit 50]
  vs DATI youtube tiktok-profilo @nome [--limit 50]
"""
import argparse
import datetime
import importlib.util
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

import retention as calcoli
from comune import esci, leggi_json, probe, scrivi_json, sotto
from testi import VOCI_SEO, controlla_seo, sezioni, video_di

TYLER = Path(__file__).resolve().parent.parent / "vendor/tyler-skills"
# Titoletti nella descrizione pubblicata: chi guarda li legge nella lingua del video.
TITOLETTI = {"it": ("Capitoli", "Fonti"), "en": ("Chapters", "Sources"), "es": ("Capítulos", "Fuentes"), "fr": ("Chapitres", "Sources"), "de": ("Kapitel", "Quellen"), "pt": ("Capítulos", "Fontes")}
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
        esci(f"manca l'accesso Google: segui docs/google.md e salva il file come {f}")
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
                      "commenti": (g / "token-comments.json").exists(), "cartella": str(g)}, ensure_ascii=False, indent=1))


def modulo_statistiche():
    client = credenziali()
    m = carica_modulo("yt-analytics/yt_analytics.py")
    m.CREDS_FILE, m.TOKEN_FILE = client, client.parent / "token-analytics.json"
    return m


def servizi():
    """Accesso in sola lettura: modulo, YouTube Data API, YouTube Analytics API, canale."""
    m = modulo_statistiche()
    cred = m.authenticate()
    yt, an = m.build("youtube", "v3", credentials=cred), m.build("youtubeAnalytics", "v2", credentials=cred)
    return m, yt, an, m.get_channel_info(yt)


def interroga(an, **k) -> list:
    return an.reports().query(ids="channel==MINE", endDate=datetime.date.today().isoformat(), **k).execute().get("rows", [])


def collega(a):
    _, _, an, canale = servizi()
    interroga(an, startDate=(datetime.date.today() - datetime.timedelta(days=28)).isoformat(), metrics="views")
    print(json.dumps({"canale": canale["title"], "iscritti": canale["subscribers"], "video": canale["videoCount"], "dati_canale": "ok", "statistiche": "ok"}, ensure_ascii=False, indent=1))


def dati_video(cartella: Path, formato: str | None) -> tuple:
    """Cartella consegnata (con data/<formato>/, o dati/ fino alla 0.8) oppure cartella di lavoro. Restituisce dove stanno i dati e il video."""
    pronti = [d for d in sorted([*cartella.glob("data/*x*"), *cartella.glob("dati/*x*")]) if not formato or d.name == formato.replace(":", "x")]
    if len(pronti) > 1:
        esci("la cartella contiene due formati: indica --format 9:16 o 16:9")
    d = pronti[0] if pronti else cartella
    if not (d / "segments.json").exists():
        esci("mancano i dati del video: le consegne fatte prima della versione 0.6.0 non li hanno. Indica la cartella di lavoro")
    return d, cartella / f"video-{leggi_json(d / 'style.json')['formato'].replace(':', 'x')}.mp4"


def retention(a):
    c = a.cartella.expanduser().resolve()
    d, video = dati_video(c, a.formato)
    if not video.exists():
        esci(f"manca {video}")
    durata, legame = probe(video)["durata"], d / "youtube.json"
    ident = a.video or (leggi_json(legame)["id"] if legame.exists() else None)
    m, yt, an, canale = servizi()
    canale_video = [{"id": v["id"], "titolo": v["title"], "durata": m.duration_seconds(v["duration"]), "pubblicato": v["publishedAt"][:10], "visualizzazioni": v["views"]}
                    for corti in (True, False) for v in m.get_recent_videos(yt, canale["id"], 200, corti)]
    if not ident:
        titolo = sezioni((c / "seo.txt").read_text(encoding="utf-8"), VOCI_SEO).get("TITLE", "") if (c / "seo.txt").exists() else c.name
        print(json.dumps({"da_confermare": calcoli.candidati(canale_video, titolo, durata), "nota": "mostra i candidati all'utente, poi ripeti con --video ID"}, ensure_ascii=False, indent=1))
        return
    v = next((x for x in canale_video if x["id"] == ident), None)
    if v is None:
        esci(f"il video {ident} non è tra gli ultimi del canale {canale['title']}")
    if abs(v["durata"] - durata) > calcoli.SCARTO_DURATA:
        esci(f"\"{v['titolo']}\" dura {v['durata']} s, il file nella cartella {durata:.0f} s: è un altro video, o è stato tagliato prima di pubblicarlo")
    scrivi_json(legame, {"id": ident, "titolo": v["titolo"]})
    righe = interroga(an, startDate=v["pubblicato"], metrics="audienceWatchRatio,relativeRetentionPerformance", dimensions="elapsedVideoTimeRatio", filters=f"video=={ident}")
    if not righe:
        esci("YouTube non ha ancora il grafico di questo video: di solito servono qualche giorno e più visualizzazioni")
    oggi, seg = datetime.date.today().isoformat(), leggi_json(d / "segments.json")
    r = {"video": {**v, "letto_il": oggi}, "pochi_dati": v["visualizzazioni"] < calcoli.POCHE_VISTE,
         **calcoli.analizza(righe, durata, seg, leggi_json(d / "captions.json")["words"]),
         "medie": m.get_analytics(an, canale["id"], v["pubblicato"], oggi, ident), "provenienza": m.get_traffic_sources(an, v["pubblicato"], oggi, ident),
         "ricerche": m.get_top_search_terms(an, v["pubblicato"], oggi, ident), "grafico": righe}
    scrivi_json(d / "retention.json", r)
    print(json.dumps({**{k: x for k, x in r.items() if k != "grafico"}, "salvato": str(d / "retention.json"), "file_video": str(video)}, ensure_ascii=False, indent=1))


def statistiche(a):
    m = modulo_statistiche()
    avvia(m, ["--json", "--days", a.days, *(["--video", a.video] if a.video else []), *(["--shorts"] if a.shorts else [])])


# ---------------------------------------------------------------- caricamento
def piano_caricamento(lavoro: Path, privacy: str, quando: str | None) -> dict:
    stile, testo = leggi_json(lavoro / "style.json"), (lavoro / "seo.txt").read_text(encoding="utf-8") if (lavoro / "seo.txt").exists() else esci(f"manca {lavoro / 'seo.txt'}")
    s, video = sezioni(testo, VOCI_SEO), video_di(lavoro)
    if errori := controlla_seo(testo, stile["formato"], probe(video)["durata"]):
        esci("seo.txt non è pronto: " + "; ".join(errori))
    if quando and privacy != "private":
        esci("un video programmato va caricato con --privacy private: YouTube lo pubblica da solo all'ora scelta")
    parola_capitoli, parola_fonti = TITOLETTI[stile.get("lingua", "it")]
    capitoli = f"\n\n{parola_capitoli}\n{s['CHAPTERS']}" if s.get("CHAPTERS") else ""
    copertina = sotto(lavoro, f"thumbnail-{stile['formato'].replace(':', 'x')}.png")
    return {"video": str(video), "titolo": s["TITLE"], "descrizione": f"{s['YOUTUBE DESCRIPTION']}{capitoli}\n\n{parola_fonti}\n{s['SOURCES']}\n\n{s['HASHTAGS']}", "tag": s["YOUTUBE TAGS"],
            "copertina": str(copertina) if copertina.exists() else None, "privacy": privacy, "pubblicazione": quando}


def carica(a):
    p = piano_caricamento(a.lavoro.resolve(), a.privacy, a.publish_at)
    if not a.conferma:
        print(json.dumps({"NON CARICATO": "manca --confirm. Mostra questo piano all'utente e aspetta il suo ok.", **p}, ensure_ascii=False, indent=1))
        return
    client = credenziali()
    m = carica_modulo("yt-upload/yt.py")
    m.CREDS_PATH, m.TOKEN_PATH = str(client), str(client.parent / "token-upload.json")
    desc = cartella("google") / "description.txt"
    desc.write_text(p["descrizione"], encoding="utf-8")
    avvia(m, ["upload", "--video", p["video"], "--title", p["titolo"], "--description-file", desc, "--tags", p["tag"], "--category", "27", "--privacy", p["privacy"],
              *(["--publish-at", p["pubblicazione"]] if p["pubblicazione"] else []), *(["--thumbnail", p["copertina"]] if p["copertina"] else [])])


# ---------------------------------------------------------------- commenti
def modulo_commenti(nome: str):
    d = cartella("comments")
    sys.path.insert(0, str(TYLER / "yt-replier"))
    auth = carica_modulo("yt-replier/auth_yt.py")
    auth.CREDS_PATH, auth.TOKEN_PATH = str(cartella("google") / "client.json"), str(cartella("google") / "token-comments.json")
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
    f = cartella("comments") / "inbox_yt.json"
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
    x = s.add_parser("collega"); x.set_defaults(f=collega)
    x = s.add_parser("retention"); x.add_argument("cartella", type=Path); x.add_argument("--format", dest="formato", choices=["9:16", "16:9"]); x.add_argument("--video"); x.set_defaults(f=retention)
    x = s.add_parser("statistiche"); x.add_argument("--days", type=int, default=28); x.add_argument("--video"); x.add_argument("--shorts", action="store_true"); x.set_defaults(f=statistiche)
    x = s.add_parser("carica"); x.add_argument("lavoro", type=Path); x.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private"); x.add_argument("--publish-at"); x.add_argument("--confirm", dest="conferma", action="store_true"); x.set_defaults(f=carica)
    x = s.add_parser("commenti"); x.set_defaults(f=commenti)
    x = s.add_parser("bozza"); x.add_argument("--cid", required=True); x.add_argument("--reply", required=True); x.set_defaults(f=bozza)
    x = s.add_parser("rispondi"); x.add_argument("--limit", type=int); x.add_argument("--confirm", dest="conferma", action="store_true"); x.set_defaults(f=rispondi)
    x = s.add_parser("tiktok-tendenze"); x.add_argument("--hashtags", nargs="+", required=True); x.add_argument("--timeframe", default="3 months"); x.add_argument("--limit", type=int, default=50); x.set_defaults(f=tiktok_tendenze)
    x = s.add_parser("tiktok-profilo"); x.add_argument("nome"); x.add_argument("--limit", type=int, default=50); x.set_defaults(f=tiktok_profilo)
    a = p.parse_args()
    try:
        a.f(a)
    except Exception as e:
        if type(e).__name__ != "HttpError":
            raise
        esci(f"YouTube ha rifiutato la richiesta: {getattr(e, 'reason', e)}. Se dice che un'API non è attiva, attivala come spiegato in docs/google.md")


if __name__ == "__main__":
    main()

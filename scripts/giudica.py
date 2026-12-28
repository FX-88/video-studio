#!/usr/bin/env python3
"""Prepara e calcola i giudizi su script e video. I voti li danno gli agenti giudici, qui si misura e si conta.

  vs DATI giudica script-prepara --out CARTELLA [--duration 60] [--lang en] A/ B/ [C/ ...]   ogni cartella contiene script.txt e sources.md
  vs DATI giudica script-decidi  CARTELLA            legge scores-*.json, scrive il risultato
  vs DATI giudica video-misura   LAVORO [--out CARTELLA] [--video file.mp4]    misure oggettive e fogli di fotogrammi
  vs DATI giudica video-decidi   CARTELLA            legge scores-*.json (uno o due video)
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
from pathlib import Path

import lingue
import profilo
import voce
from comune import esci, esegui, leggi_json, probe, scrivi_json, sotto

RUBRICHE = {
    "script": {"gancio": 25, "attenzione": 20, "promessa": 15, "chiarezza": 15, "accuratezza": 10, "resa_visiva": 10, "originalita": 5},
    "video": {"impatto_iniziale": 25, "spiegazione_visiva": 25, "leggibilita": 20, "coerenza": 15, "ritmo": 15},
}
APERTURA, GANCIO_DEBOLE = ("soggetto", "attesa", "subito", "mantenuta"), 10  # le quattro domande di modelli/script.md; con un no il gancio non supera 10
SEGNAPOSTO = re.compile(r"\[(?:NEEDS|TODO|DA |FONTE)[^\]]*\]|\{\{[^}]*\}\}|XX+", re.I)


# ---------------------------------------------------------------- script
def blocchi_script(testo: str, fonti: str, durata: float, richiesta: float, primi: str) -> list:
    out = []
    if m := SEGNAPOSTO.search(testo):
        out.append(f"contiene un segnaposto: {m[0]}")
    if not re.search(r"https?://", fonti):
        out.append("nessuna fonte con link in sources.md")
    if durata > richiesta * 1.10:
        out.append(f"dura {durata:.1f} s, oltre il 10% in più dei {richiesta:.0f} richiesti")
    if len(primi.split()) < 4:
        out.append("nei primi 3 secondi non c'è ancora una frase: manca il gancio")
    return out


def script_prepara(a):
    if not 2 <= len(a.cartelle) <= 5:
        esci("servono da 2 a 5 script")
    a.out.mkdir(parents=True, exist_ok=True)
    ordine = list(a.cartelle)
    random.SystemRandom().shuffle(ordine)  # la lettera non deve suggerire chi l'ha scritto
    chiave, esiti = {}, {}
    try:
        lingua, voce_scelta = lingue.scegli(a.lingua, profilo.leggi())
    except ValueError as e:
        esci(str(e))
    for lettera, c in zip("ABCDE", ordine):
        testo = (c / "script.txt").read_text(encoding="utf-8").strip()
        fonti = (c / "sources.md").read_text(encoding="utf-8") if (c / "sources.md").exists() else ""
        prova = a.out / "voice-tests" / lettera  # la durata si misura sull'audio, non sulle parole
        durata = voce.genera(testo, prova, voce_scelta, {}, lingua)["durata"]
        parole = leggi_json(prova / "captions.json")["words"]
        primi = " ".join(p["text"] for p in parole if p["start"] < 3)
        bl = blocchi_script(testo, fonti, durata, a.durata, primi)
        chiave[lettera] = str(c.resolve())
        esiti[lettera] = {"durata": durata, "primi_3_secondi": primi, "bloccanti": bl}
        (a.out / f"{lettera}.md").write_text(f"# Script {lettera}\n\nDurata misurata: {durata:.1f} s\nPrimi 3 secondi: {primi}\n\n{voce.REGIA.sub('', testo).strip()}\n\n## Fonti\n\n{fonti}\n", encoding="utf-8")
    lettere = [x for x in chiave if not esiti[x]["bloccanti"]]
    scrivi_json(sotto(a.out, "key.json"), chiave)
    scrivi_json(sotto(a.out, "script-checks.json"), esiti)
    print(json.dumps({"controlli": esiti, "ammessi": lettere, "ordine_giudice_1": lettere, "ordine_giudice_2": lettere[::-1]}, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------- voti
def file_voti(cartella: Path) -> list:
    return sorted(cartella.glob("scores-*.json")) or sorted(cartella.glob("voti-*.json"))  # voti-: fino alla 0.8


def leggi_voti(cartella: Path, tipo: str) -> list:
    rubrica, voti = RUBRICHE[tipo], []
    for f in file_voti(cartella):
        v = leggi_json(f)
        for nome, r in v.items():
            if set(r.get("voti", {})) != set(rubrica):
                esci(f"{f.name}, {nome}: servono esattamente i criteri {', '.join(rubrica)}")
            for k, massimo in rubrica.items():
                punti, prova = r["voti"][k].get("punti"), str(r["voti"][k].get("prova", "")).strip()
                if not isinstance(punti, (int, float)) or not 0 <= punti <= massimo:
                    esci(f"{f.name}, {nome}, {k}: {punti} non è tra 0 e {massimo}")
                if not prova:
                    esci(f"{f.name}, {nome}, {k}: manca la prova")
            if tipo == "script" and (no := no_apertura(r, f"{f.name}, {nome}")) and r["voti"]["gancio"]["punti"] > GANCIO_DEBOLE:
                esci(f"{f.name}, {nome}: apertura con un no ({', '.join(no)}), il gancio vale al massimo {GANCIO_DEBOLE}")
        voti.append({n: sum(r["voti"][k]["punti"] for k in rubrica) for n, r in v.items()})
    if not voti:
        esci(f"nessun file scores-*.json in {cartella}")
    return voti


def no_apertura(r: dict, dove: str) -> list:
    """Le domande della prova dell'apertura a cui il giudice ha risposto no."""
    a = r.get("apertura", {})
    if any(not isinstance(a.get(k), bool) for k in APERTURA) or not str(a.get("domanda", "")).strip():
        esci(f"{dove}: in \"apertura\" servono {', '.join(APERTURA)} con true o false, e \"domanda\"")
    return [k for k in APERTURA if not a[k]]


def aperture_da_rifare(cartella: Path) -> dict:
    """Per ogni script, i no ricevuti da almeno un giudice: rifare una frase costa poco, un'apertura debole rovina il video."""
    out = {}
    for f in file_voti(cartella):
        for n, r in leggi_json(f).items():
            for k in no_apertura(r, f"{f.name}, {n}"):
                if k not in out.setdefault(n, []):
                    out[n].append(k)
    return out


def decidi(voti: list, blocchi: dict) -> dict:
    """Prima i difetti bloccanti, poi la media. Con due giudici in disaccordo serve il terzo, che pesa solo sui due contesi."""
    nomi = list(voti[0])
    media = {n: round(sum(v[n] for v in voti[:2] if n in v) / len([v for v in voti[:2] if n in v]), 1) for n in nomi}
    puliti = [n for n in nomi if not blocchi.get(n)] or nomi
    preferiti = [max(puliti, key=lambda n: v.get(n, -1)) for v in voti[:2]]
    r = {"medie": media, "bloccanti": blocchi, "preferiti": preferiti}
    if len(puliti) == 1:
        return {**r, "vincitore": puliti[0], "motivo": "unico senza difetti bloccanti"}
    if len(set(preferiti)) == 1:
        return {**r, "vincitore": preferiti[0], "motivo": "scelto da tutti i giudici"}
    if len(voti) < 3:
        return {**r, "vincitore": None, "serve_terzo_giudice_su": sorted(set(preferiti))}
    a, b = preferiti
    if not {a, b} <= set(voti[2]):
        esci(f"il terzo giudice deve votare {a} e {b}")
    r["medie"].update({n: round(sum(v[n] for v in voti) / 3, 1) for n in (a, b)})
    return {**r, "vincitore": a if voti[2][a] >= voti[2][b] else b, "motivo": "deciso dal terzo giudice"}


def script_decidi(a):
    controlli = leggi_json(sotto(a.cartella, "script-checks.json"))
    r = decidi(leggi_voti(a.cartella, "script"), {k: v["bloccanti"] for k, v in controlli.items() if v["bloccanti"]})
    r["apertura_da_rifare"] = aperture_da_rifare(a.cartella)
    if r["vincitore"]:
        r["cartella_vincitore"] = leggi_json(sotto(a.cartella, "key.json"))[r["vincitore"]]
    scrivi_json(sotto(a.cartella, "result.json"), r)
    print(json.dumps(r, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------- video
def foglio(video: Path, istanti: list, out: Path, colonne: int, larghezza: int):
    """Fotogrammi affiancati, ognuno con il suo tempo scritto sopra."""
    n = [min(round(t * 30), (probe(video)["fotogrammi"] or 1) - 1) for t in istanti]
    sel = "+".join(f"eq(n\\,{x})" for x in sorted(set(n)))
    righe = -(-len(set(n)) // colonne)
    esegui(["ffmpeg", "-y", "-i", video, "-vf",
            f"select='{sel}',scale={larghezza}:-2:in_color_matrix=bt709:out_color_matrix=bt601:out_range=pc,"
            f"pad=iw:ih+{larghezza // 12}:0:0:black,drawtext=text='%{{pts\\:hms}}':x=8:y=h-th-6:fontsize={larghezza // 18}:fontcolor=white,"  # il tempo sta sotto, non copre i testi
            f"tile={colonne}x{righe}:padding=6", "-fps_mode", "vfr", "-frames:v", "1", out])


def video_misura(a):
    lavoro = a.lavoro.resolve()
    stile = leggi_json(lavoro / "style.json")
    verticale = stile["formato"] == "9:16"
    video = (a.video or lavoro / f"video-{stile['formato'].replace(':', 'x')}.mp4").resolve()
    out = (a.out or sotto(lavoro, "review")).resolve()
    out.mkdir(parents=True, exist_ok=True)
    seg, cap = leggi_json(lavoro / "segments.json"), leggi_json(lavoro / "captions.json")
    w, h = (1080, 1920) if verticale else (1920, 1080)
    nomi = {p for x in cap["words"] for p in re.findall(r"[^\W\d_]+", x["text"])}
    env = {**os.environ, "UV_CACHE_DIR": str(Path(os.environ["VS_DATA"]) / "uv"), "UV_PYTHON_INSTALL_DIR": str(Path(os.environ["VS_DATA"]) / "uv-python"),
           "UV_PYTHON_PREFERENCE": "managed", "VS_LINGUA": stile.get("lingua", "it"), "MEDIA_JUDGE_THREADS": "6"}
    env.pop("VIRTUAL_ENV", None)
    comando = ["uv", "run", "--quiet", "--script", str(Path(__file__).parent / "misura_video.py"), "video", str(video), "--out", str(out / "measures"),
               "--allow", ",".join(sorted(nomi)), "--platform", "shorts" if verticale else "youtube", "--size", f"{w}x{h}"]
    if not a.con_banding:
        comando.append("--no-upload")
    r = subprocess.run(comando, capture_output=True, text=True, env=env)
    if r.returncode not in (0, 1):  # 1 vuol dire "ci sono segnalazioni da guardare"
        esci(f"media-judge non riuscito:\n{(r.stderr or r.stdout)[-1500:]}")
    fatti = leggi_json(out / "measures/facts.json")
    durata = probe(video)["durata"]
    foglio(video, [0, 1, 2, 3, 4], out / "1-first-seconds.jpg", 5, 420 if verticale else 720)
    # Un'inquadratura lunga dà più fotogrammi: un video a lavagna, senza stacchi, ne ha una sola e il giudice non vedrebbe il resto.
    scene = [round(s["start"] + s["duration"] * (i + .6) / n, 2) for s in fatti["shots"] for n in [max(1, round(s["duration"] / 2.5))] for i in range(n)]
    for i in range(0, len(scene), 18):
        foglio(video, scene[i:i + 18], out / f"2-scene-{i // 18 + 1}.jpg", 6, 320 if verticale else 560)
    giunture = [t for s in seg[1:] for t in (s["inizio"] - .1, s["inizio"], s["inizio"] + .1)]
    for i in range(0, len(giunture), 36):  # 12 giunture per foglio, altrimenti in un video lungo diventa illeggibile
        foglio(video, giunture[i:i + 36], out / f"3-joins-{i // 36 + 1}.jpg", 6, 260 if verticale else 480)
    segnalati = [{"controllo": c["check"], "nota": c.get("note", ""), "casi": [{k: v for k, v in e.items() if k in ("t", "word", "line", "suggestion", "evidence", "text", "what")} for e in c["events"][:6] if isinstance(e, dict)]}
                 for c in fatti["checks"] if c["state"] == "flagged"]
    tecnica = leggi_json(f) if (f := sotto(lavoro, "checks.json")).exists() else {}
    spoglio = {}
    if stile.get("motore") == "cartoon-3d":  # le altre tecniche hanno sfondi vuoti per scelta, come la lavagna
        import numpy as np
        from render import VUOTO, vuoto
        l, h = (300, 533) if verticale else (480, 270)
        grezzi = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps=1,scale={l}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        v = [vuoto(q) for q in np.frombuffer(grezzi, np.uint8).reshape(-1, h, l)]
        spoglio = {"superficie_vuota": {"media": round(sum(v) / len(v), 2), "secondi_spogli": [t for t, x in enumerate(v) if x > VUOTO]}}
    r = {"video": str(video), "durata": durata, **spoglio, "inquadrature": len(fatti["shots"]), "durata_media_inquadratura": round(durata / max(1, len(fatti["shots"])), 1),
         "verifica_tecnica_fallita": [k for k, v in tecnica.items() if not v["ok"]], "da_controllare_a_occhio": segnalati,
         "non_misurato": [c["check"] for c in fatti["checks"] if c["state"] == "not_run"], "fogli": sorted(str(p) for p in out.glob("*.jpg")), "script": str(lavoro / "script.txt"), "sottotitoli": str(lavoro / "captions.srt")}
    scrivi_json(sotto(out, "measurements.json"), r)
    print(json.dumps(r, ensure_ascii=False, indent=2))


def video_decidi(a):
    voti = leggi_voti(a.cartella, "video")
    blocchi = {}
    for f in file_voti(a.cartella):
        for n, r in leggi_json(f).items():
            if r.get("bloccanti"):
                blocchi.setdefault(n, []).extend(r["bloccanti"])
    r = decidi(voti, blocchi) if len(voti[0]) > 1 else {"medie": {n: round(sum(v[n] for v in voti) / len(voti), 1) for n in voti[0]}, "bloccanti": blocchi, "approvato": not blocchi}
    scrivi_json(sotto(a.cartella, "result.json"), r)
    print(json.dumps(r, ensure_ascii=False, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(required=True)
    x = s.add_parser("script-prepara"); x.add_argument("cartelle", nargs="+", type=Path); x.add_argument("--out", type=Path, required=True); x.add_argument("--duration", dest="durata", type=float, default=60); x.add_argument("--lang", dest="lingua"); x.set_defaults(f=script_prepara)
    x = s.add_parser("script-decidi"); x.add_argument("cartella", type=Path); x.set_defaults(f=script_decidi)
    x = s.add_parser("video-misura"); x.add_argument("lavoro", type=Path); x.add_argument("--out", type=Path); x.add_argument("--video", type=Path); x.add_argument("--banding", dest="con_banding", action="store_true"); x.set_defaults(f=video_misura)
    x = s.add_parser("video-decidi"); x.add_argument("cartella", type=Path); x.set_defaults(f=video_decidi)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()

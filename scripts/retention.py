"""Dove il pubblico abbandona un video: calcoli sul grafico di YouTube, collegati a frasi e scene. Li usa youtube.py.

Il grafico ha 100 intervalli uguali. "resta" è la quota di visualizzazioni che guarda quell'intervallo: può superare 1 quando si riguarda.
"""
import statistics
from difflib import SequenceMatcher

CODA = 0.97         # gli ultimi secondi si perdono sempre
FINESTRA = 2.0      # secondi su cui si misura un calo
CALO_MINIMO = 0.03  # shortcut: soglia fissa di 3 punti oltre il calo normale, da regolare con i primi dati veri
POCHE_VISTE = 500
SCARTO_DURATA = 2.0


def punti(righe: list, durata: float) -> list:
    """Da [fine dell'intervallo 0-1, resta, confronto con video simili] a intervalli in secondi."""
    out, prima = [], 0.0
    for r in sorted(righe):
        out.append({"da": round(prima * durata, 2), "a": round(r[0] * durata, 2), "resta": r[1], "confronto": r[2] if len(r) > 2 else None})
        prima = r[0]
    return out


def apertura(durata: float) -> float:
    """Primi secondi, analizzati a parte perché lì un calo è normale: un decimo del video, da 3 a 30 secondi."""
    return min(30.0, max(3.0, durata / 10))


def variazioni(p: list, durata: float) -> tuple:
    """Cali più ripidi del normale e risalite, dopo l'apertura e prima della coda. Dal più forte, senza sovrapposizioni."""
    k = max(1, round(FINESTRA / (durata / len(p))))
    finestre = [(i, i + k, p[i]["resta"] - p[i + k]["resta"]) for i in range(len(p) - k) if p[i]["a"] >= apertura(durata) and p[i + k]["a"] <= durata * CODA]
    if not finestre:
        return [], [], 0.0
    normale = max(0.0, statistics.median(d for *_, d in finestre))

    def scegli(voci):
        presi = []
        for i, j, d in sorted(voci, key=lambda x: -abs(x[2])):
            if all(j <= a or i >= b for a, b, _ in presi):
                presi.append((i, j, d))
        return [{"da": p[i]["a"], "a": p[j]["a"], "prima": round(p[i]["resta"], 3), "dopo": round(p[j]["resta"], 3), "punti": round(-d * 100, 1)} for i, j, d in presi[:5]]

    return scegli(x for x in finestre if x[2] - normale >= CALO_MINIMO), scegli(x for x in finestre if x[2] <= -CALO_MINIMO), round(normale * 100, 2)


def analizza(righe: list, durata: float, segmenti: list, parole: list) -> dict:
    p = punti(righe, durata)
    cali, risalite, normale = variazioni(p, durata)
    for v in cali + risalite:
        # chi esce reagisce a ciò che ha appena visto: si guarda anche poco prima
        v["frase"] = " ".join(w["text"] for w in parole if w["end"] > v["da"] - 2 and w["start"] < v["a"])
        v["segmenti"] = [s["numero"] for s in segmenti if s["fine"] > v["da"] - 2 and s["inizio"] < v["a"]]

    def a(t):
        return next((x["resta"] for x in p if x["da"] <= t < x["a"]), p[-1]["resta"])

    per_segmento = []
    for s in segmenti:
        dentro = [x for x in p if x["a"] > s["inizio"] and x["da"] < s["fine"]]
        conf = [x["confronto"] for x in dentro if x["confronto"] is not None]
        per_segmento.append({"segmento": s["numero"], "da": s["inizio"], "a": s["fine"], "resta_inizio": round(a(s["inizio"]), 3), "resta_fine": round(a(s["fine"] - .01), 3),
                             "confronto_medio": round(sum(conf) / len(conf), 2) if conf else None, "testo": s["testo"]})
    fine_apertura = apertura(durata)
    return {"durata": durata, "apertura": {"secondi": round(fine_apertura, 1), "resta_inizio": round(p[0]["resta"], 3), "resta_dopo": round(a(fine_apertura), 3)},
            "resta_alla_fine": round(p[-1]["resta"], 3), "calo_normale_punti": normale, "cali": cali, "risalite": risalite, "per_segmento": per_segmento}


def candidati(video: list, titolo: str, durata: float) -> list:
    """Video del canale con durata compatibile, prima quelli dal titolo più simile."""
    v = [{**x, "somiglianza": round(SequenceMatcher(None, titolo.lower(), x["titolo"].lower()).ratio(), 2)} for x in video if abs(x["durata"] - durata) <= SCARTO_DURATA]
    return sorted(v, key=lambda x: -x["somiglianza"])[:5]

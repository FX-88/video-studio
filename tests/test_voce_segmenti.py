import os, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
os.environ["VS_DATA"] = tempfile.mkdtemp()
import audio, profilo, segmenti, voce


def parole_finte(testo, passo=0.4, pausa=0.8):
    t, out = 0.1, []
    for w in testo.split():
        out.append({"text": w, "start": round(t, 3), "end": round(t + passo - 0.05, 3)})
        t += passo + (pausa if voce.FINE_FRASE.search(w) else 0)
    return out, t


class Voce(unittest.TestCase):
    def test_allinea_restituisce_punteggiatura_e_pronuncia(self):
        orig = "«Lo dice la NASA», dal 1962 – perché?".split()
        letti = [voce.pronuncia(t, {"NASA": "Nasa spaziale"}) for t in orig]
        tts = "Lo dice la Nasa spaziale dal 1962 perché".split()
        r = voce.allinea(orig, letti, [{"text": w, "start": i, "end": i + 0.9} for i, w in enumerate(tts)])
        self.assertEqual([x["text"] for x in r], ["«Lo", "dice", "la", "NASA»,", "dal", "1962 –", "perché?"])
        self.assertEqual((r[3]["start"], r[3]["end"]), (3, 4.9))

    def test_allinea_segnala_parole_perse(self):
        with self.assertRaises(ValueError):
            voce.allinea(["uno", "due"], ["uno", "due"], [{"text": "uno", "start": 0, "end": 1}])

    def test_sottotitoli_senza_parole_isolate(self):
        parole, _ = parole_finte("Venere impiega 225 giorni della Terra terrestri. Ecco perché...", pausa=0)
        testi = [c["text"] for c in voce.sottotitoli(parole)]
        self.assertEqual(" ".join(testi), "Venere impiega 225 giorni della Terra terrestri. Ecco perché...")
        self.assertTrue(all(2 <= len(t.split()) <= 5 and t.split()[-1] != "della" for t in testi), testi)

    def test_regia_non_finisce_nei_token(self):
        b = voce.battute("[curious] E se fosse vero? [pause 0.5] [serious] È così.")
        self.assertEqual([(x["tono"], x["token"][-1], x["extra"]) for x in b], [("curious", "vero?", {3: .5}), ("serious", "così.", {})])
        self.assertEqual(voce.battute("[curioso] E se fosse vero? [pausa 0.5] [grave] È così."), b)  # script fino alla 0.13
        self.assertEqual(set(voce.VECCHI_TONI.values()), set(voce.TONI))
        with self.assertRaises(ValueError):
            voce.battute("[arrabbiatissimo] No.")

    def test_pause_portate_alla_durata_voluta_senza_toccare_il_parlato(self):
        import numpy as np
        t = np.arange(voce.SR * 3) / voce.SR
        y = np.where((t < 1) | ((t > 1.1) & (t < 2)) | (t > 2.9), np.sin(2 * np.pi * 200 * t) * .5, 0.0)
        w = [{"text": "uno,", "start": 0, "end": 1}, {"text": "due.", "start": 1.1, "end": 2}, {"text": "tre", "start": 2.9, "end": 3}]
        z, n = voce.respira(y, w, "neutral", {})
        self.assertAlmostEqual(n[1]["start"] - n[0]["end"], .27, delta=.02)  # virgola allungata
        self.assertAlmostEqual(n[2]["start"] - n[1]["end"], .62, delta=.02)  # punto accorciato
        self.assertAlmostEqual(np.count_nonzero(np.abs(z) > .01), np.count_nonzero(np.abs(y) > .01), delta=60)

    def test_srt_non_arrotonda_a_1000_ms(self):
        self.assertIn("00:00:02,000", voce.srt([{"start": 1.9996, "end": 3, "text": "x"}]))


class Segmenti(unittest.TestCase):
    def test_tagli_a_fine_frase_e_durata_totale(self):
        parole, durata = parole_finte("Questa è una frase di prova lunga. " * 20)
        c = segmenti.tagli(parole, durata)
        self.assertEqual((c[0], c[-1]), (0, round(durata * 30)))
        self.assertGreater(len(c), 2)
        for a, b in zip(c, c[1:]):
            self.assertTrue(10 <= (b - a) / 30 <= 20)
        for f in c[1:-1]:
            self.assertFalse(any(w["start"] < f / 30 < w["end"] for w in parole))

    def test_video_breve_un_solo_segmento(self):
        self.assertEqual(segmenti.tagli([], 12.0), [0, 360])

    def test_senza_punteggiatura_non_taglia_dentro_le_parole(self):
        parole, durata = parole_finte("parola " * 100)
        self.assertEqual(len(segmenti.tagli(parole, durata)), 2)


class Audio(unittest.TestCase):
    def test_capitoli_e_brano_ripetuto_coprono_tutto_il_video(self):
        audio.brano, audio.probe = (lambda n, c: Path(n)), (lambda f: {"durata": 150.0})
        tr = audio.tracce_musica([{"da": 0, "brano": "arpege"}, {"da": 200, "brano": "neon"}], 300.0, Path("."), 0)
        self.assertEqual([Path(x["file"]).name for x in tr], ["arpege", "arpege", "neon"])
        fine = 0
        for x in tr:
            self.assertLessEqual(x["start"], fine)
            self.assertLessEqual(x["trim_start"] + x["length"], 150.0)
            fine = x["start"] + x["length"]
        self.assertAlmostEqual(fine, 300.0, places=2)

    def test_la_musica_risale_solo_nelle_pause_vere(self):
        c = lambda a, b: {"start": a, "end": b, "words": [{"end": b}]}
        self.assertEqual(len(audio.frasi_voce([c(0, 2), c(2.1, 4), c(5, 6)], 10)), 2)


    def test_effetto_agganciato_alla_parola(self):
        s, w = {"numero": 1, "inizio": 10, "fine": 20}, [{"text": "a", "start": 11}, {"text": "A", "start": 12}, {"text": "mille,", "start": 13}, {"text": "mille", "start": 25}]
        self.assertEqual(audio.istante({"parola": "A"}, s, w), 12)
        self.assertEqual(audio.istante({"parola": "mille", "scarto": -.5}, s, w), 12.5)
        self.assertEqual(audio.istante({"t": 1.5}, s, w), 11.5)
        with self.assertRaises(SystemExit):
            audio.istante({"parola": "mille", "n": 2}, s, w)


class Profilo(unittest.TestCase):
    def test_salva_applica_predefiniti_e_rilegge(self):
        r = profilo.salva({"nicchia": "Scienza\n- canva: si", "pubblico": "curiosi"})
        self.assertEqual(profilo.leggi()["canva"], "no")
        self.assertIn("tono", r["valori_predefiniti_usati"])
        self.assertEqual(profilo.confronta({"nicchia": "Storia"})["nicchia"]["dopo"], "Storia")

    def test_rifiuta_segreti_campi_ignoti_e_obbligatori_mancanti(self):
        for d in ({"nicchia": "password: gatto123"}, {"documento": "sk-abcdefghijklmnopqrstu"}, {"altro": "x"}, {"canva": "forse"}):
            with self.assertRaises(ValueError):
                profilo.salva({"nicchia": "a", "pubblico": "b", **d})
        profilo.percorso().unlink(missing_ok=True)
        with self.assertRaises(ValueError):
            profilo.salva({"nicchia": "solo questa"})


if __name__ == "__main__":
    unittest.main()

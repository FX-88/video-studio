# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["opencv-python-headless>=4.9", "numpy", "pyspellchecker>=0.8", "rapidocr-onnxruntime"]
# ///
"""Avvia judge.py di media-judge nella lingua del video (VS_LINGUA), senza modificare l'originale.

- dizionario della lingua giusta, accenti e apostrofi compresi;
- nessun download di modelli per i volti: i video sono animati;
- la voce non viene trascritta: i tempi arrivano già dal testo letto, lo script è confrontato alla creazione.
"""
import os
import re
import sys
import unicodedata
from pathlib import Path

GIUDICE = Path(__file__).resolve().parent.parent / "vendor/media-judge/media-judge/scripts"
sys.path.insert(0, str(GIUDICE))

import mj_common  # noqa: E402
import mj_text  # noqa: E402
import spellchecker  # noqa: E402

_Originale = spellchecker.SpellChecker


def piatta(p):
    return "".join(c for c in unicodedata.normalize("NFD", p) if not unicodedata.combining(c))


class Dizionario(_Originale):
    def __init__(self, *a, **k):
        super().__init__(language=os.environ.get("VS_LINGUA", "it"), distance=k.get("distance", 2))
        self._piatte = {piatta(w) for w in self.word_frequency.words()}  # l'OCR perde spesso gli accenti

    def known(self, parole):
        noti = set(super().known(parole))
        for p in parole:
            b = p.lower()
            if b in self._piatte or re.fullmatch(r"[\d.,%]+(m|km|ª|º)?", b):
                noti.add(b)
            elif "'" in b or "’" in b:  # l'acqua, un'alba, dall'altra
                if all(len(x) < 3 or x in self._piatte or super(Dizionario, self).known([x]) for x in re.split("['’]", b)):
                    noti.add(b)
        return noti


spellchecker.SpellChecker = Dizionario
mj_text._words = lambda s: re.findall(r"[^\W\d_](?:[^\W\d_]|['’])*[^\W\d_]|[^\W\d_]", " ".join(c for c in s.split() if not re.search(r"[/@_]|\w\.\w", c)))
mj_common.fetch_model = lambda nome, url: None

import judge  # noqa: E402

for modulo in list(sys.modules.values()):  # alcuni moduli hanno già copiato la funzione originale
    if getattr(modulo, "__name__", "").startswith("mj_") and hasattr(modulo, "fetch_model"):
        modulo.fetch_model = mj_common.fetch_model
judge.main()

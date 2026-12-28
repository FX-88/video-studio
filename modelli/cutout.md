# Scene "cutout" nella catena di video-studio

Racconti con personaggi piatti ritagliati, ambienti a strati, etichette, timbri e fumetti (stile growkaz-cutout-tales). Il motore sostituisce **solo il disegno delle scene**: script, voce, segmenti, musica, effetti (sezione "Suono" di `/video-segments`), `/edit-join` e consegna restano quelli di sempre.

`VS segmenti CARTELLA --format F --engine cutout` prepara la cartella; poi `VS render CARTELLA prova`, **guarda ogni foglio**, correggi (massimo 3 giri), `VS render CARTELLA finale`, `/edit-join`. Non usare `base.js`, gli stili di explainer-video, né `voice.py`, `align.py`, `sfx.py`, `mix.py` e `render.py` dell'originale.

I personaggi si muovono poco: ritmo, sorpresa e ironia vengono da **inquadrature brevi, gesti a tempo con la voce ed etichette**. Va bene per vite, ruoli, epoche, abitudini, "E se fossi nato...". Per un fenomeno fisico da mostrare in dettaglio è lo stile sbagliato: dillo.

## `scene/seg-NN.py`

```python
from ritagli import C, kit
from drawings import cucina               # scene/drawings.py: personaggi e ambienti condivisi

def scena(R):
    sale = R.quando("salt")               # secondo del segmento in cui la voce dice quella parola; 2° argomento: quale volta
    lia = C("lia", 960, 1.25, pose="idle", expr="neutral",
            g=[(sale, "point")], e=[(sale, "shock")], talk=[(0.2, 1.6)])   # gesti, espressioni e bocca che parla
    def sopra(c, t):
        kit.tag(c, t, 0.3, 960, 190, "LIA", "a Roman cook")
        kit.stamp(c, t, sale, 960, 330, "WORTH GOLD", size=40)
        R.fumetto(c, t, lia, sale + 1, sale + 3, "Not on my shift.")
    R.inquadratura(0, cucina, [lia], sopra)
    R.inquadratura(sale + 3.2, "street", [C("boss", 960, 1.3, pose="hips")], mood="dusk")
```

- **Tutti i tempi sono secondi del segmento**, anche dentro `g`, `e`, `talk` e nelle scritte. Aggancia tutto a `R.quando(...)`.
- **La tavola è sempre 1920x1080**, terra a y 1035. In **9:16 si vede solo la fascia x 656-1264**, ingrandita: un personaggio al centro, oppure due a x 800 e 1120 con scala circa 0,95. In 16:9 si vede tutto. Scritte e volti sopra y 735 (9:16) o 860 (16:9): sotto ci sono i sottotitoli, che disegna il motore.
- `R.inquadratura(da, sfondo, personaggi, sopra, davanti, centro=960, zoom=(1.02, 1.14), stacco=False, **opzioni)`. `centro` sposta l'ambiente, per mostrarne un'altra parte in verticale. `stacco=True` toglie il breve buio tra due inquadrature.
- **Ambienti**: `apt`, `night`, `office`, `street`, `stage`, `dinner`, `plain` (colori `a=`, `b=`), `roof`, `town`, `camp`, `sunset`; `mood`: dusk, night, day, gold, dove l'ambiente lo ammette. Oppure una funzione tua `(c, t)`.
- **Personaggi**: `C(nome, x, scala, pose, expr, flip, g, e, talk)`. Pose: idle, hips, cross, point, shrug, think, wave, up, sad, hold, present. Espressioni: neutral, happy, worried, angry, sly, think, sad, shock.
- **Scritte** (`t0` è quando compaiono, la posizione è il centro): `kit.tag(c, t, t0, x, y, titolo, sotto)`, `kit.stamp(c, t, t0, x, y, testo, size=)`, `kit.bigword(c, t, t0, x, y, testo, size, colore, t1=)`, `kit.card(c, t, t0, x, y, titolo, righe, w=, t1=)`, `kit.icon(c, t, t0, x, y, tipo, scala, t1=)`, `R.fumetto(c, t, personaggio, da, al, testo, pensa=False)`. Icone (`trophy` no: su Mac la stella non si vede): money, bag, house, heart, shield, clock, scale, question, bill, warning, phone, briefcase, gear, book, lock, handshake.
- In 9:16 una scritta è larga al massimo 560 unità: `card` con `w=540`, `bigword` spezzata su due righe. `kit.caption` e `flow` sono fatti per il 16:9.

## Qualità

- **Inventa il cast.** In `drawings.py`: `CAST["lia"] = dict(skin="c", hair="bun", hair_col=kit.hexc("2b1f1a"), shirt=..., pants=..., shoes=..., female=True)`, più `jacket`, `tie`, `dress`, `mustache`, `stubble`, `glasses`, `cap`, `stetson`, `tophat`, `bandana`, `chubby`, `chibi` (bambino). Capelli: short, curly, slick, bun, bald. `long` nel disegno sembra una barba: evitalo. Mai personaggi di film, giochi o serie.
- **Disegna gli ambienti che servono.** Quelli pronti sono moderni o western: per Roma, il Medioevo o lo spazio scrivi funzioni tue con `kit.poly`, `kit.rrect`, `kit.shade`, `kit.fs`, `kit.stroke`, `kit.sky`, `kit.glow`, `kit.wall`. Almeno tre strati, una luce e 3-5 oggetti riconoscibili, contorno scuro da 3-4. Riempi l'intera tavola, con 100 unità di margine oltre i bordi.
- Oggetti di scena davanti ai personaggi con `davanti`: tavoli, banchi, ruote. Danno profondità e nascondono le gambe ferme.
- Inquadratura nuova ogni 3-5 s, e dentro ognuna almeno un cambio di posa e una scritta che arriva sulla parola giusta. Alterna scala: figura intera, mezzo busto (scala 1,8-2,2 con `y` oltre 1300), dettaglio di un oggetto senza personaggi.
- Mai una scritta che ripete il sottotitolo: aggiunge un nome, un voto, un prezzo, una battuta. Testi nella `lingua` di `style.json`, 1-4 parole. `counter` usa la virgola per le migliaia: fuori dall'inglese scrivi il numero con `bigword`.
- La prova segnala scritte fuori campo, sui sottotitoli o sopra un volto: correggile tutte. Non vede invece scritte sovrapposte tra loro: guardale tu nel foglio.
- Primo fotogramma già pieno, con il soggetto riconoscibile senza audio. Mai `random` senza seme o l'orologio.

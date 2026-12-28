# Scene stickman nella catena di video-studio

Due motori che sostituiscono **solo il disegno delle scene**. Script, voce, segmenti, musica, effetti (sezione "Suono" di `/video-segments`), `/edit-join`, giudice, copertina, SEO e consegna restano quelli di sempre.

| Motore | Aspetto | Quando |
|---|---|---|
| `whiteboard` | omini e schemi disegnati un tratto alla volta su bianco, scritte a mano | spiegare un'idea, un confronto, una causa |
| `cartoon` | personaggi piatti a colori su fondi scuri, camminano e afferrano oggetti | raccontare una storia, un caso, una situazione |

`VS segmenti CARTELLA --format F --engine whiteboard` (o `cartoon`) prepara la cartella; il motore resta scritto in `style.json`. Poi `VS render CARTELLA prova`, **guarda ogni foglio**, correggi (massimo 3 giri), `VS render CARTELLA finale`, `/edit-join`. Non usare `base.js`, `details.js`, `threed.js` o gli stili di explainer-video.

Il testo a schermo e le scritte sono nella `lingua` di `style.json`. Mai `random` o l'orologio: tutto dipende dal tempo. Non copiare personaggi, storie o disegni degli esempi originali.

## Lavagna: `scene/seg-NN.py`

Principi, da `vendor/stickman-director/skills/directing-stickman-videos/references/b9-live-sketch.md` (leggilo una volta; guarda anche `assets/b9/portrait-process-board.jpg` lì accanto). Valgono metodo e regia; ignora approvazioni, fornitori di voce, musica e comandi di quella skill.

```python
from lavagna import ROSSO, GRIGIO
from drawings import pianeta            # scene/drawings.py: funzioni condivise che ricevono L

def scena(L):                          # tavola 1280x720 (16:9) o 720x1280 (9:16), origine in alto a sinistra
    L.pagina(-1.5)                     # tempo negativo: ciò che segue è già disegnato al primo fotogramma
    pianeta(L, "venere", 800, 300)
    L.pagina(L.quando("Sembra"))       # foglio nuovo quando la voce dice "Sembra"
    L.omino("luca", 300, 580, 330, 1.2, posa="pensa", volto="sorpreso")
    L.al(L.quando("giorno"))           # aspetta quella parola prima di disegnare
    L.scrivi("titolo", "1 giorno", 800, 200, 56, .6, ROSSO)
    L.sposta("titolo", 0, 120, .8)     # lo seleziona e lo trascina
```

- `tratto(gruppo, punti, durata, colore, ruolo, morbida=False)`, `cerchio(gruppo, x, y, r, durata, ry=)`, `freccia(gruppo, a, b, durata)`, `scrivi(gruppo, testo, x, y, altezza, durata, colore)`, `omino(gruppo, x, piedi_y, altezza, durata, posa, volto, verso)`, `sposta(gruppo, dx, dy, durata)`. `ruolo`: contour, scenery, object, detail, fine.
- `posa`: fermo, saluta, indica, pensa, esulta, tiene, oppure due braccia proprie `[[(0,.68),(gomito),(mano)], [...]]` in frazioni dell'altezza. Un gesto che cambia si ridisegna in una pagina nuova.
- **Una sola penna**: il tempo è limitato. Un omino richiede 1-1,5 s, una parola 0,4-0,7 s. Se la prova dice "penna in ritardo", togli tratti: non accelerare tutto.
- Disegna **il significato**: omini che fanno qualcosa, oggetti con 5-10 tratti veri, relazioni, quantità. Non una testa nuova a ogni frase, non icone generiche. Tieni sul foglio ciò che serve e aggiungi; cambia pagina quando cambia l'idea, di solito ogni 5-9 s.
- Corpi, animali, nuvole, vestiti: `morbida=True`, con pochi punti, altrimenti sembrano fatti di spigoli. Linee dritte solo per ciò che è dritto davvero.
- Rosso solo per ciò che conta, grigio per i dettagli. Testi di 1-4 parole, altezza da 40 in su in 16:9 e da 48 in 9:16.
- Almeno uno `sposta` utile per video (allineare, confrontare, portare un oggetto al suo posto), mai per riempire. Dopo lo spostamento usa un nome di gruppo nuovo.
- Riempi la tavola: soggetto principale alto almeno metà dello spazio utile. In 9:16 disponi in verticale. Sotto y 620 (16:9) o 870 (9:16) ci sono i sottotitoli; più giù, in 9:16, le app coprono il video.

## Cartoon: `scene/seg-NN.tsx`

Serve `VS stickman cartoon`, una volta sola (circa 310 MB). Leggi `references/STYLE.md` e la parte "Rig essentials" e "Motion rules" di `references/WORKFLOW.md` in `vendor/stickman-shorts/skills/stickman-shorts/`; per un rig più complesso guarda `src/kit/Stick.tsx`.

```tsx
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { BASSO, H, quando, Scene, Tela, W } from "../base";
import { Cam, Vignette } from "../kit/Overlays";
import { STAND, Stick, walk, walkCycle } from "../kit/Stick";
import { FONT } from "../kit/style";
import { Cucina } from "./drawings";      // scene/drawings.tsx: ambienti e oggetti condivisi

export default () => (
  <Scene n={1} lista={[                   // n è il numero del segmento
    { da: 0, disegna: (durata) => <Cammina durata={durata} /> },
    { da: quando(1, "Sembra"), disegna: (durata) => <Cam dur={durata}><Tela sfondo="#1b2136">...</Tela></Cam> },
  ]} />
);
```

- `da` e `quando()` sono in **fotogrammi** (30 al secondo). `Scene` disegna già i sottotitoli: non usare `Captions`, audio o `staticFile`. Resta sopra `BASSO`.
- `<Stick x floor scale look pose reach holdF facing />`: la camminata avanza con la distanza (`walk(spazio / walkCycle(amp, scala), amp)`), ogni contatto passa da `reach`, gli oggetti in mano da `holdF`/`holdB`.
- Inventa `look` nuovi (colore del corpo più un accessorio). Gli ambienti in `../sets/` sono solo verticali e legati alle storie d'esempio: disegna i tuoi in `drawings.tsx`, con 3 piani di profondità, una luce e `Vignette`.
- Inquadratura nuova ogni 3-5 s, stacchi netti. In 16:9 componi in orizzontale, non ritagliare il verticale.
- Un errore di TypeScript ferma la prova e indica la riga.

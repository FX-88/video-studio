---
name: video-segments
description: Trasforma uno script con la sua voce in un video animato fatto di più segmenti, in 9:16 o 16:9. Usala dopo script e voce, per creare le scene, controllarle e renderizzarle. Non per tagliare o convertire video già esistenti.
argument-hint: "[cartella del lavoro]"
---

# /video-segments

Cartella del lavoro: `$ARGUMENTS`. `VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`.
Servono `script.txt`, `voice.wav` e `captions.json`: se mancano, prima `/audio-voice`.

## 1. Dividi
`VS segmenti CARTELLA --format 9:16` (o `16:9`, in una cartella separata). Taglia solo nelle pause a fine frase, su fotogrammi interi, in segmenti di 10-20 s; sotto i 20 s ne fa uno solo.
Se avvisa che un segmento è fuori misura, spezza la frase lunga nello script e rifai la voce.

## 2. Scegli lo stile
Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/explainer-video/skills/explainer-video/references/style-catalog.md`, scegli lo stile adatto e leggine `STYLE.md` e `demo/index.html` in `${CLAUDE_PLUGIN_ROOT}/vendor/explainer-video/styles/<id>/`. Leggi anche `director-playbook.md` nella stessa cartella `references/`.
Completa `style.json`: stile, colori (quelli del profilo, se ci sono), font, elementi ricorrenti, musica (sezione "Suono").
In `segments.json` completa per ogni segmento `descrizione` ed `effetti`.

## 3. Scrivi le scene
Applica le regole di `video-scene-code`. Un file `scene/seg-NN.html` per segmento e un solo `scene/drawings.js` con i disegni condivisi: così stile, colori ed elementi restano uguali. `base.js`, `details.js`, `threed.js` e `data.js` li mette lo script a ogni prova: non scriverli tu.

```html
<!doctype html><html><meta charset="utf-8"><body><script type="module">
import { prepara, avvia, quando, testo, st, c } from "./base.js";
prepara(1);                                   // numero del segmento
const errore = quando("Sembra");              // secondo in cui la voce dice quella parola; il 2° argomento è l'occorrenza
                                              // con la maiuscola trova solo maiuscole: "A" è l'inizio di una frase
avvia([
  { da: 0, disegna(t, durata, T) { /* t: tempo dell'inquadratura */ testo("1 GIORNO", 540, 285, 150); } },
  { da: errore - 0.15, disegna(t, durata, T) { /* ... */ } },
]);
</script></body></html>
```

**Ricchezza visiva.** Una scena a tinte piatte sembra povera. Importa da `./details.js` e usa in ogni inquadratura almeno tre di questi livelli:

| Livello | Strumenti |
|---|---|
| Materia | `volume(c, colore, {x, y, w, h, tipo})` riempie il tracciato corrente con ombra, trama (`pelle`, `roccia`, `metallo`) e luce sul bordo |
| Luce | `bagliore` per le sorgenti, `fascio` per torce e fari con la polvere dentro |
| Profondità | `rocce` a più distanze, sagome lontane più chiare, `sfocati` in primo piano, elementi vicini che si muovono più in fretta |
| Vita | particelle, piccoli movimenti secondari, qualcosa che accade anche sullo sfondo |
| Dettagli veri | rivetti, cuciture, graffi, venature: 5-10 segni piccoli per ogni soggetto principale |

Finitura (alone, vignettatura, grana, ombra sotto i testi) è automatica; si regola in `style.json`, ad esempio `"finitura": {"grana": 0.04}`. Le trame pesanti si disegnano una volta sola su una `tela`. Il dettaglio sta nel soggetto e nello sfondo, mai dietro ai testi.

**Scene 3D.** `import { THREE, mondo } from "./threed.js"`: `const m = mondo({ sfondo: "#0B1236" }); m.luci();`, aggiungi gli oggetti a `m.scene` una volta sola, fuori da `disegna`; dentro, muovi `m.camera` e gli oggetti in base al tempo, chiama `m.disegna()` e poi i testi 2D. `m.schermo(vettore)` dà i pixel di un punto 3D, per agganciargli un'etichetta. Un solo `mondo` per segmento, riusato tra le inquadrature mostrando e nascondendo gruppi. Per i moduli aggiuntivi di three serve un `importmap` nell'HTML, come nelle demo.

- Nuova inquadratura ogni 3-5 secondi. Aggancia comparse e contatori a `quando(...)`, non a secondi scritti a mano.
- Tutto dipende solo dal tempo: mai `Math.random()` o `Date.now()`; usa `createRng` di `/core/runtime/motion.js`.
- I testi passano da `testo()` o `st.drawText()`, altrimenti il controllo automatico non li vede. Pochi, grandi, nella lingua del video (`lingua` in `style.json`), con i suoi separatori dei numeri: 1.000 in italiano, 1,000 in inglese.
- I sottotitoli li disegna già `base.js`: in 9:16 lascia libera la fascia tra y 1300 e 1450, in 16:9 tra 870 e 990. In 9:16 sotto y 1450 metti solo sfondo, ricco e mai di un colore solo: lì le app mostrano nome, didascalia e pulsanti. Tieni il resto dentro `st.safe`.
- Giunture: o stesso sfondo, o stacco netto voluto. Le dissolvenze si fanno dentro una scena, non tra due segmenti.
- Il primo secondo deve funzionare senza audio: l'immagine mostra il soggetto e il primo testo dice la promessa dello script in massimo 6 parole, non un luogo o una data. In 9:16 fai coincidere ultima e prima inquadratura, con `fermo: true`, così il video si ripete senza salti.

## Suono
Musica ed effetti sono generati in codice: gratuiti e senza diritti da pagare.

**Musica**, in `style.json`: un brano (`"arpege"`), un file dell'utente (`"~/Music/brano.mp3"`), `"none"`, oppure capitoli per i video lunghi: `[{"da": 0, "brano": "arpege"}, {"da": 95.5, "brano": "enquete"}]`. Cambia brano dove cambia l'emozione, non a intervalli fissi. `volume_musica_db` la alza o abbassa (0 è il livello normale, +3 si sente di più).

| L'effetto cercato | Brani |
|---|---|
| Curiosità, come funziona | `arpege`, `labo`, `bali` (leggero) |
| Mistero, rivelazione | `enquete`, `filature`, `nuit-blanche` |
| Tensione, allarme, sfida | `thriller`, `compte-a-rebours` |
| Energia, successo | `neon`, `code-noir` |
| Atmosfera, emozione | `nappe`, `sonar`, `nostalgie`, `piano-feutre` |

Non riusare il brano principale del video precedente. Un file dell'utente va usato solo se ha i diritti: se non è chiaro, chiedilo.

**Effetti**, in `segments.json`, agganciati alla parola che li causa: `[{"parola": "undici", "sfx": "impact"}, {"parola": "Oggi", "scarto": -0.2, "sfx": "whoosh"}]`. Così restano a tempo anche se la voce cambia. `n` è l'occorrenza, `scarto` i secondi prima o dopo, `"db": 3` lo alza. In alternativa `"t": 2.4`, secondi dall'inizio del segmento. Le maiuscole contano come in `quando()`.
- Colpi importanti: `impact`, `sub_drop`, `stamp`. Movimento: `whoosh`, `paper_flip`. Attesa: `riser` (`t` è il momento della rivelazione).
- Comparse e conferme: `pop`, `chime`, `sparkle`, `radar_ping`. Dettagli: `click`, `keystroke`, `marker`, `data_tick`, `shutter`, `glitch`.
- Ogni suono ha una causa visibile. Da 3 a 6 per segmento: non uno a ogni taglio, mai due volte di fila lo stesso, `impact` solo per i numeri e le rivelazioni che contano.

## 4. Prova
`VS render CARTELLA prova` esegue readcheck e crea `previews/seg-NN.jpg`. **Guarda ogni foglio**: testi a tempo con la voce, sovrapposizioni, scene vuote o ripetute, primo e ultimo fotogramma. Correggi e rilancia con `--only N`, massimo 3 volte.

## 5. Render
`VS render CARTELLA finale` crea `segments/seg-NN.mp4`, 1080p a 30 fps, senza audio. Se ne fallisce uno, rifai solo quello con `--only N`. Su computer lenti aggiungi `--jobs 1`.
I tempi sono in `render-times.json`: segnala i più lenti. Poi passa a `/edit-join`.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.

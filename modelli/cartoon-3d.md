# Scene "cartoon-3d" nella catena di video-studio

Personaggi di carta ritagliata dentro un modellino 3D: ombre vere, camera che si muove, sfondo sfocato (stile "diorama" di cartoon-3d-short). Il motore sostituisce **solo il disegno delle scene**: script, voce, segmenti, musica, effetti (sezione "Suono" di `/video-segments`), `/edit-join` e consegna restano quelli di sempre.

`VS segmenti CARTELLA --format F --engine cartoon-3d` prepara la cartella; poi `VS render CARTELLA prova`, **guarda ogni foglio**, correggi (massimo 3 giri), `VS render CARTELLA finale`, `/edit-join`. Un errore di TypeScript ferma la prova e indica la riga.

I segmenti si creano uno alla volta: insieme qualche fotogramma esce rotto, con lo sfondo a riquadri e senza personaggi. Non alzare `--jobs`. Se il render finale scrive `AVVISO: fotogrammi forse rotti`, estraine uno e guardalo: `VS ffmpeg -i segments/seg-NN.mp4 -vf "select=eq(n\,NUMERO)" -frames:v 1 CARTELLA-TEMPORANEA/f.png`. Se è rotto rifai solo quel segmento con `--only NN`, massimo 2 volte; se è un lampo voluto, prosegui.

Leggi una volta, in `${CLAUDE_PLUGIN_ROOT}/vendor/cartoon-3d/skills/cartoon-3d-short/`: `references/STORYTELLING.md` (struttura della storia), `bible/camera.md` (inquadrature) e la parte "Acting" di `bible/characters.md`. **Ignora il resto**: director, script di render, ElevenLabs, sottotitoli su sfondo verde, esportazione 2K, modalità Minecraft e gli altri aspetti (rail, bridge, palace, court) non esistono qui.

## `scene/seg-NN.tsx`

```tsx
import React from "react";
import { quando, Scene } from "../base";
import { Diorama } from "../diorama";
import { ADA, cortile, UGO } from "./drawings";   // scene/drawings.tsx: cast e ambienti condivisi

const crollo = quando(1, "collapsed");            // fotogramma in cui la voce dice quella parola
export default () => (
  <Scene n={1} lista={[
    { da: 0, disegna: (durata) => <Diorama n={1} durata={durata} luce="giorno" costruisci={cortile}
        camera={[{ f: 0, pos: [0.2, 2.3, 5.2], guarda: [0, 1.1, 0] }, { f: durata, pos: [0, 2, 4.2], guarda: [0, 1.2, 0] }]}
        attori={[{ vestito: ADA, x: -0.45, z: 0.3, gesti: [{ f: 10, R: "point", look: 1 }], volti: [[0, "smile"], [50, "awe"]] },
                 { vestito: UGO, x: -4, z: -1, cammina: { da: 10, al: 60, x: 0.8, z: -0.5 } }]} /> },
    { da: crollo, disegna: (durata) => <Diorama ... /> },
  ]} />
);
```

`drawings.tsx`:

```tsx
import * as THREE from "three";
import { blocco, materiale, metti } from "../diorama";
import { stoneTex, woodTex } from "../kit3d/tex";
import type { Outfit } from "../kit3d/toon";
export const ADA: Outfit = { jacket: "#2f8f83", pants: "#3b3f52", boots: "#5a3b2a", hat: "bowler", cap: "#c0353a", glasses: true };
export const cortile = (m: THREE.Group) => {
  metti(m, new THREE.PlaneGeometry(60, 60), "#8fae5a").rotation.x = -Math.PI / 2;          // terreno, sempre
  const pietra = materiale("#ffffff", { map: stoneTex() });
  blocco(m, 5, 3, 1, pietra, -2, 0, -4);                                                    // larghezza, altezza, profondità, materiale, x, base y, z
};
```

- **Fotogrammi** (30 al secondo), mai secondi. Dentro un'inquadratura ripartono da 0: per un gesto su una parola usa `quando(n, "parola") - da`.
- **Metri.** Un adulto è alto circa 2; la camera sta a z positivo e guarda verso z negativo. In 9:16 tre personaggi sono il massimo e si sta tra x -1 e 1 con la camera a 4-5 m; in 16:9 tra -3,5 e 3,5.
- **`luce`**: `giorno`, `tramonto`, `notte`, `interno`, oppure un oggetto come quelli di `LUCI`. `sfocatura`: 11 di norma, 4 per i campi larghi, 0 per spegnerla. `fuoco` in una ripresa sposta il punto nitido.
- **`anima={(f, mondo) => ...}`** muove gli oggetti: cercali con `mondo.getObjectByName("ponte")`, dopo aver dato loro `name`. La posizione dipende solo da `f`.
- **Vestito**: `hat` (bowler, straw, cap, tophat, crown, police, rail, dome, caping, bonnet, mop, hair, null), `cap` per il colore, `build` (adult, stout, kid, tall), `glasses`, `moustache`, `beard`, `bowtie`, `tie`, `scarf`, `skirt`, `jarik` con `jarikPlain` (gonna lunga). I personaggi nascono calvi: a distinguerli sono cappello, corporatura e **colore della giacca**, diverso per ognuno.
- **`volti`**: neutral, smile, grin, laugh, joy, delighted, awe, idea, thinking, confused, smug, skeptic, suspicious, worried, nervous, fear, terror, shock, sad, cry, angry, furious, determined, tired, bored. **`gesti`** `{ f, R, L, lean, look, head }`, con R e L tra rest, palm, up, point, shrug, chin, hip.
- **`posa`** aggiunge un oggetto in mano, `{ prop: "lantern" }`: letter, scroll, box, magnifier, lantern, newspaper (aperto, a due mani: copre il busto), phone, camera, cup, stethoscope, pocketwatch, brick, `["hammer", 0]`; oppure `arm`: fold, chest, hug, reach, fist. Con `posa` i gesti delle mani si fermano.
- `parla: [[da, al]]` con `inizio={da dell'inquadratura}` muove la bocca a tempo con la voce: solo per una battuta riportata.

## Oggetti pronti

`import * as O from "../oggetti"`. **Usali al posto di sfere e scatole**, e scrivi a mano solo l'oggetto particolare della storia. Tutti prendono il gruppo dove metterli e un oggetto con `x`, `y`, `z`; restituiscono un gruppo da spostare, ruotare o animare.

- **Materiali**: `legno(colore, rip)`, `assi()`, `piastrelle(a, b)`, `intonaco(colore)`, `marmo(colore)`, `oro()`, `metallo(colore)`, `vetro()`. Mai un colore piatto su una superficie grande.
- **Interni**: `pavimento(m, materiale)`; `muro(m, { m: materiale, vani: [VANO] })` ha buchi veri, con `const VANO = { x, y, w, h, arco: true }`; poi `finestra(m, VANO)` e, **dietro il muro**, cielo e case: si vedono in profondità. `porta({ aperta: 0..1 })`, `colonna`, `modanatura(m, lunghezza, ZOCCOLO o CORNICIONE, materiale, { y, z })`.
- **Quadri**: `quadro(m, { w, h, x, y, z, immagine })`, con x e y al centro e l'immagine ritagliata da sola; `cornice` senza tela, `stile: "semplice"` per i pannelli. `riempi(texture, w, h, [cx, cy], zoom)` ritaglia un'immagine per un piano qualsiasi.
- **Mani**: `mano(gruppo, { posa: "stringe" | "aperta" | "indica" | "pugno", lato: -1 sinistra | 1 destra, manica: colore della giacca })`, figlie dell'oggetto tenuto, sopra il pallino della mano del personaggio (`posa.handR`, `posa.handL`).
- **Arredi**: `tavolo`, `sedia`, `cassettone`, `libreria`, `lampada`, `vaso`, `cordone`. **Esterni**: `casa`, `cupola`, `cipresso`.

Per un oggetto nuovo leggi la parte che serve in `${CLAUDE_PLUGIN_ROOT}/vendor/threejs-skills/skills/`: `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-lighting`. Ignora renderer, `requestAnimationFrame`, WebGPU e TSL: qui li gestisce già `Diorama`.

## Risorse HD, solo se accese

`VS risorse stato` dice se `accese` è vero. Se è falso, salta questa sezione. Se è vero, `import { immagine, modello, superficie } from "../risorse"`:

- `superficie("marble_01", O.marmo(), { rip: [2, 2], colore: "#f0b860", luce: 1.9 })`: materiale fotografico, con la riserva se manca. `colore` e `luce` lo avvicinano ai personaggi: senza, sembra spento e scuro.
- `modello(m, "GreenChair_01", { alto: 0.95, x, z, ry }) ?? O.sedia(m, { x, z })`: sempre con la riserva.
- I nomi sono in `${CLAUDE_PLUGIN_ROOT}/modelli/cartoon-3d/selezione.json` e vanno scritti per intero nella scena: si caricano solo quelli.
- **Immagini vere** per quadri, luoghi, documenti e ritratti storici: `VS risorse cerca "parole in inglese"`, poi `VS risorse immagine CARTELLA nome "File:..."` e nella scena `immagine("nome") ?? disegno`. Accetta solo pubblico dominio e CC0 e scrive la fonte in `credits.md`. Massimo 6 per video. **Guardala prima di usarla**: deve essere davvero ciò che dice il titolo e, in una storia ambientata nel passato, non mostrare cose moderne. Se Wikimedia non risponde, disegna e prosegui.

## Qualità

- **Una storia con causa ed effetto fisico**, dove si vede qualcosa che si rompe, cade, arriva o cambia. L'oggetto della storia va costruito in 3D con cura (10-25 pezzi, non una scatola), i personaggi reagiscono a lui.
- **Il primo secondo mostra un personaggio o un'azione**, non un tavolo vuoto o una mano sola. Le inquadrature variano: non tornare più volte sullo stesso punto di vista.
- L'ambiente ha tre piani: qualcosa vicino e sfocato, i personaggi, uno sfondo. Terreno e fondale coprono tutta l'inquadratura: guarda gli angoli nel foglio.
- Inquadratura nuova ogni 3-5 s, alternando campo largo dall'alto (camera a 2,5-3 m) e primo piano (1,6 m). La camera si muove sempre un poco.
- Nessuno resta fermo: ogni inquadratura ha un cambio di espressione e un gesto, prima gli occhi (`look`) e poi il corpo.
- Personaggi interi e volti sopra la fascia dei sottotitoli (in 9:16 da y 1300 in giù, `BASSO`): sotto c'è solo terreno. Testi a schermo pochi, in SVG con `Tela` e `FONT` di `../kit/style`, `sfondo="none"`, nella `lingua` di `style.json`.
- Personaggi, storia e battute sempre tuoi: gli esempi originali mostrano la tecnica.

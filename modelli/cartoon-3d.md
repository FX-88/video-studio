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

`import * as O from "../oggetti"`. **Usali al posto di sfere e scatole**, e scrivi a mano solo l'oggetto particolare della storia. Tutti prendono il gruppo dove metterli e un oggetto con `x`, `y`, `z`, ad esempio `O.computer(m, { x: 0.3, y: 0.76 })` su un tavolo; restituiscono un gruppo da spostare, ruotare o animare. Qui sotto c'è tutto ciò che serve: **non aprire i file della libreria** (`oggetti.ts`, `cose.ts`, `citta.ts`, `animali.ts`, `effetti.ts`), sono lunghi e consumano molto.

- **Materiali**: `legno(colore, rip)`, `assi()`, `piastrelle(a, b)`, `intonaco(colore)`, `marmo(colore)`, `oro()`, `metallo(colore)`, `vetro()`. Mai un colore piatto su una superficie grande.
- **Interni**: `pavimento(m, materiale)`; `muro(m, { m: materiale, vani: [VANO] })` ha buchi veri, con `const VANO = { x, y, w, h, arco: true }`; poi `finestra(m, VANO)` e, **dietro il muro**, cielo e case: si vedono in profondità. `porta({ aperta: 0..1 })`, `colonna`, `modanatura(m, lunghezza, ZOCCOLO o CORNICIONE, materiale, { y, z })`.
- **Quadri**: `quadro(m, { w, h, x, y, z, immagine })`, con x e y al centro e l'immagine ritagliata da sola; `cornice` senza tela, `stile: "semplice"` per i pannelli. `riempi(texture, w, h, [cx, cy], zoom)` ritaglia un'immagine per un piano qualsiasi.
- **Mani**: `mano(gruppo, { posa: "stringe" | "aperta" | "indica" | "pugno", lato: -1 sinistra | 1 destra, manica: colore della giacca })`, figlie dell'oggetto tenuto, sopra il pallino della mano del personaggio (`posa.handR`, `posa.handL`).
- **Arredi**: `tavolo`, `sedia`, `cassettone`, `libreria`, `lampada`, `vaso`, `cordone`. **Città**: `casa`, `cupola`, `cipresso`.
- **Piante**, con le foglie una per una: `albero(m, { h, colori, seme })` (autunno: `colori: ["#d9822b", "#c4502a", "#e3b23c"]`, spoglio: `colori: []`), `abete(m, { h, neve: true })`, `palma(m, { h, curva: -0.6..0.6 })`, `cespuglio(m, { h, bacche: colore })`, `fiori(m, { tipo: "margherita" | "papavero" | "tulipano" | "girasole", n, w, d, h })` (`n: 1` per un primo piano), `erba(m, { w, d, n, h })`. Cambia `seme` per averne di diverse: mai due uguali vicine.
- **Paesaggio**: `prato(m, { fiore, h })` è un terreno pronto con erba e fiori; `collina(m, { z: -20, alberi })`, `montagna(m, { z: -42, h, neve: 0 tutta | 1 niente, bosco, foschia: colore del cielo })`, `tronco(m, { lungo, r, ry })`. Componi a strati: prato o spiaggia, piante a 1-6 m, collina, montagna, cielo.
- **Terreno**: `terraBattuta(m)` per sentieri, cantieri e battaglie; `dettagliTerra(m, { tipo: "sentiero" | "bosco" | "cantiere" | "spiaggia" | "strada", x, z, w, d })` aggiunge sassolini, zolle, rametti e foglie a **qualsiasi** scena: usalo in ogni esterno. Sciolti: `sassi({ n, r, w, d, colori })`, `zolle`, `foglieSecche`, `rametti`.
- Al massimo 3 `albero`, 8 `abete`, 4 `palma` per inquadratura. Le piante lontane vogliono `dettaglio: 0.2`.
- **Oggetti comuni**, in misure vere. Tutti accettano `x`, `y`, `z`, `ry`, `scala`; i veicoli e le armi guardano verso x+, gli altri verso la camera:
  - **Tecnologia**: `computer({ tipo: "moderno" | "retro", schermo })`, `portatile({ schermo, aperto })`, `telefono({ tipo: "smartphone" | "retro", schermo })`, `televisore({ schermo })`, `microchip({ scritta })`, `ingranaggio({ r, denti, gira })`, `lampadina({ accesa })`, `robot({ colore, accento })`, `satellite`, `razzo({ acceso })`, `fotocamera`, `server`.
  - **Laboratorio**: `microscopio`, `vetreria({ tipo: "beuta" | "becher" | "pallone" | "provetta", liquido, pieno })`, `provette({ colori })`, `bunsen`.
  - **Scienza**: `atomo({ protoni, neutroni, gusci: [2, 4], r })`, `dna({ h })`, `molecola({ tipo: "acqua" | "anidride" | "ossigeno" | "metano" | "sale" })` o con atomi e legami tuoi, `pianeta({ tipo: "terra" | "luna" | "marte" | "giove" | "saturno" | "sole", r })`, `mappamondo`, `cervello`, `calamita({ campo })`, `telescopio`. Per lo spazio non usare `cielo`: `luce` con `sfondo: "#10142c"`.
  - **Storia**: `spada({ tipo: "medievale" | "gladio" })`, `scudo({ tipo: "medievale" | "romano" | "tondo", colore, secondo, disegno })`, `elmo({ tipo: "romano" | "medievale" | "vichingo" })`, `lancia`, `ascia`, `arcoFrecce`, `cannone`, `moschetto`, `carroArmato({ colore, vel, torretta })`, `anfora`, `forziere({ aperto })`, `moneta({ segno, argento })`, `pergamena({ testo: ["..."] })`, `corona`, `bandiera({ h, w, colori, orizzontali })`.
  - **Edifici**: `tempio({ w, d, h, colonne })`, `castello`, `torre({ h, r, cono })`, `casaGraticcio`, `capanna`, `piramide({ w })`, `mulino`; materiale `pietra(colore, rip)`.
  - **Veicoli**, `vel` in metri al secondo li fa avanzare con le ruote che girano: `ruota({ tipo: "strada" | "trattore" | "legno", r })`, `automobile({ tipo: "moderna" | "epoca", colore })`, `trattore`, `carretto`, `locomotiva`, `bicicletta`, `aereo({ tipo: "elica" | "linea" })`, `veliero` (galleggia come la barca).
  - **Città**, un piano è alto 3 m, quindi z da -12 in poi: `palazzo({ tipo: "industriale" | "ottocento" | "condominio" | "moderno" | "grattacielo", piani, w, accese: 0.4 di notte })`, `fabbrica`, `ciminiera({ h, colore })`, `strada({ w, selciato })`, `lampione({ tipo: "gas" | "moderno", acceso })`, `semaforo({ luce })`, `panchina`.
  - **Treno**: `treno({ vagoni: ["carbone", "passeggeri", "merci", "cisterna"], vel })` è completo di binari e avanza; sciolti `vagone({ tipo })` e `binari({ lungo })`. `locomotiva` da sola è ferma sul posto.
  - **Costruzioni**: ogni pezzo va **da un punto a un altro**, `{ da: [x, y, z], a: [x, y, z] }`: `asse({ da, a, w, faccia: "su" | "avanti", chiodi })` inchiodata da sola, `trave({ da, a, s, incastro: true })`, `palo({ da, a, r, punta })`, `putrella`, `tubatura`, `corda({ da, a, cala })`, `catena`, `scalaPioli`. Per unirli fai coincidere i punti e metti `legatura({ x, y, z, r })` sugli incroci. Già montati: `steccato({ lungo, tipo: "assi" | "pali" })`, `ponte({ lungo })`. Minuteria: `chiodo({ l })`, `vite({ tipo: "vite" | "bullone" })`, `attrezzo({ tipo: "martello" | "pala" | "piccone" | "sega" })`.
  - **Animali**: `cavallo({ manto, criniera, andatura, sella: "inglese" | "western" })`, con briglie, `cane({ manto, macchie, posa, andatura })`, `gatto({ manto, tigrato, occhi, posa, andatura })`, con `andatura: "fermo" | "cammina" | "corre"` e `posa: "in piedi" | "seduto"`. Camminano da soli verso dove guardano (`ry`); `vel: 0` li tiene sul posto mentre muovono le zampe, da usare quando la camera li segue. Un altro animale a quattro zampe si ricava da questi solo se somiglia.
  - **Sella** da sola: `sella({ tipo: "inglese" | "western", colore, coperta, cavalletto: true })`.
  - **Casa**: `letto({ colore })`, `divano({ colore, w })`.
  - **Ogni giorno**: `libro({ aperto, titolo })`, `candela`, `falo`, `fiamma({ h })`, `orologio({ ora: [10, 10], corre })`, `lente`, `tazza`, `bottiglia({ etichetta })`, `botte`, `cassa({ scritta })`, `valigia`, `chiave`, `cartello({ testo: ["..."], freccia })`.
- **Effetti**, tutti animati da `muovi`: mai sfere bianche per il fumo o coni per il fuoco.
  - **Fuoco**: `fuoco({ r, h, fumo, faville })` per incendi e bracieri, `fiamma({ h })` per una lingua sola, `torcia`, `camino` (caminetto di mattoni, `z` del muro), `falo`, `candela`.
  - **Fumo**: `fumo({ h, w, colore, vento, densita })` da camini e ciminiere (`colore: "#4a4a4c"` è nero), `vapore({ h, w, forte })` da tazze, pentole e geyser (`forte: true` è un getto), `polvere({ r, colore })`, `nebbia({ area, densita })`. `casaGraticcio({ fuma: true })`, `locomotiva`, `tazza` e `razzo` hanno già i loro.
  - **Una volta sola**, al fotogramma `da` dell'inquadratura: `esplosione({ da, r })`, `fulmine({ da, h })`, `scintille({ da })`, `polvere({ da })`. Aggancia `da` a `quando(...)` e aggiungi l'effetto sonoro.
  - **Tempo**: `pioggia({ forza, vento })`, `neve({ forza })`, con `cielo({ ora: "tempesta" })`. **Acqua**: `bolle({ n, area, sapone })`.
- **Schermi, fogli e insegne**: `tela(960, 600, (g, w, h) => { ... })` è una texture disegnata da te, da passare a `schermo` o `disegno`. Mostra ciò che serve alla storia, non lo schermo predefinito.
- **Oggetti piccoli in primo piano**: sotto i 30 cm usa `scala` 4-8 e la camera a distanza normale, altrimenti le ombre escono a quadretti. In mano a un personaggio o su un tavolo resta `scala` 1-1,5.
- **Cielo e tempo**, per **ogni** esterno: `cielo(m, { ora: "giorno" | "alba" | "tramonto" | "notte" | "nuvoloso" | "tempesta", nuvole, sole: false | [x, y] })` ha già nuvole, sole o luna. `meteo(m, "sereno" | "poco nuvoloso" | "nuvoloso" | "pioggia" | "temporale" | "neve" | "nebbia" | "arcobaleno", { lampi: [fotogrammi] })` fa tutto in una riga, pozzanghere comprese: usalo **al posto** di `cielo`. Sciolti: `nuvola`, `arcobaleno`, `tornado({ h })`, `pozzanghera({ r, piove })`, `alone`. Con `ora: "notte"` usa `luce="notte"`, con `tramonto` `luce="tramonto"`.
- **Mare e costa**: `mare(m, { y, onde: 0.05 calmo | 0.15 | 0.4 tempesta, scuro, chiaro, schiuma })`; `spiaggia(m, { riva })`, che ha già il suo mare; `scogli(m, { x, y, z, n, scala, seme })`; `molo(m, { z, w, lungo })`, piano a y 0 e `mare` a y -0.7; `barca(m, { vela: colore })`, senza vela ha i remi; `gabbiano(m, { x, y, z, raggio })`, o posato con `vola: false`.
- **Movimento**: `anima={(f, m) => O.muovi(m, f)}` anima in un colpo onde, risacca, nuvole, gabbiani, foglie ed erba al vento. Per far galleggiare una cosa, tua o della libreria: `const acqua = O.mare(m); O.galleggia(oggetto, acqua, { sotto: 0.05, vx: 0.1 })`. Non riscrivere mare, cielo, monti o piante a mano: niente coni per le montagne, niente sfere per le chiome.

**Obbligatorio, prima di scrivere `drawings.tsx`:** elenca gli oggetti della storia e segna quali sono in libreria. Se ne manca anche uno solo, leggi `threejs-geometry/SKILL.md` e `threejs-materials/SKILL.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/threejs-skills/skills/`, e `threejs-textures` se ha scritte, trame o disegni; `threejs-lighting` solo per una luce fuori da `LUCI`. Un oggetto nuovo ha una sagoma sua (`tornito`, `ExtrudeGeometry` smussata, tubi, superfici piegate), non un insieme di sfere e scatole, e almeno due materiali con trama o rilievo. Ignora renderer, `requestAnimationFrame`, WebGPU e TSL: qui li gestisce già `Diorama`.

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
- **Inquadratura nuova ogni 1,5-2,5 s**, una per ogni frase o cambio di idea, alternando campo largo dall'alto (camera a 2,5-3 m), figura intera e primo piano di volti e oggetti (1,6 m). La camera si muove sempre un poco. Almeno 4 ambienti diversi in 45 secondi.
- **Personaggi in almeno due inquadrature su tre**, che fanno qualcosa e reagiscono. Se la storia parla di oggetti, animali o natura, porta in scena chi li perde, li trova, li studia o li guarda: marinai, passanti, bambini, scienziati.
- **Mai un fondo vuoto.** Mare, cielo, deserto e muri sono la trappola: aggiungi onde con schiuma e riflessi, detriti, nuvole, gabbiani, costa, una barca, un molo. Ogni ambiente ha almeno 8 oggetti diversi, fatti con la libreria o a mano, anche in primo piano.
- **Un concetto si mostra con un'azione nel mondo**, non con frecce, barre ed etichette su un colore: per "più veloce dell'acqua" due scienziati fanno gareggiare le paperelle in una vasca, con un ventilatore.
- `VS render prova` misura queste cose e le scrive tra i `PROBLEMI`: correggile come gli altri errori.
- Nessuno resta fermo: ogni inquadratura ha un cambio di espressione e un gesto, prima gli occhi (`look`) e poi il corpo.
- Volti, mani e azione sopra la fascia dei sottotitoli (in 9:16 da y 1300 in giù, `BASSO`). Sotto non va nulla di importante, ma **non resta vuoto**: gambe, terreno con trama, oggetti in primo piano. Il soggetto occupa almeno metà dell'altezza. Testi a schermo pochi, in SVG con `Tela` e `FONT` di `../kit/style`, `sfondo="none"`, nella `lingua` di `style.json`.
- Personaggi, storia e battute sempre tuoi: gli esempi originali mostrano la tecnica.

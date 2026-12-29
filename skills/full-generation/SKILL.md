---
name: full-generation
description: Crea un video completo da solo, dall'argomento alla consegna, con più agenti in parallelo. Usala solo se l'utente scrive /full-generation, o se lo scrive un'attività programmata da lui: dura molto e consuma molto. Per una richiesta generica di un video non avviarla, proponila.
argument-hint: "[argomento] [--format 9:16|16:9|both] [--duration N] [--long-video] [--lang it|en|es|fr|de|pt] [--style stickman-cartoon|cartoon-3d] [--model opus|sonnet] [--auto] [--economy] [--canva on|off] [--resume]"
---

# /full-generation

Argomenti: `$ARGUMENTS`

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. `C` = cartella del lavoro.

**Tu coordini, gli agenti producono.** Passa agli agenti percorsi e istruzioni brevi, ricevi percorsi e riassunti. Non leggere script interi, codice delle scene o file che un agente ha già riassunto. Ciò che si misura con uno script non si chiede a un agente.

## Regole

- `--auto`: nessuna domanda. Ogni scelta va in `VS stato log C "scelta: motivo"`.
- Senza `--auto`: al massimo una domanda sull'argomento, se manca, e una conferma dopo lo script finale. Tutte le domande le fai tu, prima di avviare gli agenti.
- Ogni fase: `VS stato fase C NOME inizia`, poi `finita --note "..."` oppure `fallita --note "..."`. Dopo 2 tentativi il comando rifiuta: fermati e spiega il problema in parole semplici.
- Avvia gli agenti dello stesso gruppo **insieme, nello stesso messaggio**, e aspetta che finiscano tutti. Verifica che i file promessi esistano davvero prima di chiudere la fase.
- `--model opus|sonnet`: avvia **ogni** agente con quel `model`, compresi giudici, copertina, SEO e correzioni; un altro valore non esiste. Senza, non indicare `model`: ogni agente ha già il suo.
- Se un agente fallisce, rilancia solo quello. Se resta un solo risultato utile su più, prosegui e scrivilo.
- Mai pubblicare nulla sui social.
- Non usare `edit-edits`.

## Fase 0: preparazione

1. `VS controlla`. Se il profilo manca o è incompleto: con `--auto` fermati e segnalalo, altrimenti proponi `/setup`. Se mancano dipendenze, fermati e indica `/setup`.
2. `--resume`: `VS stato riprendi`, poi salta alla fase `prossima` con formato, durata e opzioni salvate. Riusa ciò che c'è: non rifare le fasi finite. Un lavoro iniziato prima della versione 0.9 ha cartelle e file con nomi italiani (`voce`, `giudizio-script`, `parte-1`, `disegni.js`, `voti-1.json`): continua con quelli.
3. Formato e durata: dal comando, altrimenti dal profilo (`entrambi` nel profilo = `both`). Canva: `--canva` vale solo per questo video, altrimenti il profilo. Se è spento, non cercare nemmeno il connettore.
4. **Lingua**: `--lang`, altrimenti `lingua` del profilo. Vale per script, voce, testi a schermo, SEO e testo di copertina: dilla a ogni agente e passa `--lang XX` a `voce` e `script-prepara`. Con l'utente parla nella sua lingua.
5. **`--style`**: senza, tutto procede come sotto. Con `stickman-cartoon` cambia **solo la fase 4**; con `cartoon-3d` anche la scelta dell'argomento e lo script: vedi in fondo. Un altro valore non esiste, nemmeno `stickman`: la lavagna si fa con `/stickman-video`. In quel caso con `--auto` fermati e dillo, altrimenti fai scegliere.
6. **`--long-video`**: solo 16:9, 540 secondi se manca `--duration`. Cambia **solo la fase 4**, vedi in fondo. Con `--format 9:16` o `both`, con `--style`, o sotto i 180 secondi non vale: dillo e chiedi come procedere, o con `--auto` fermati. Prima di partire avvisa che consuma molto più di un video breve.

## Fase 1: argomento

Il primo che funziona: (1) quello scritto nel comando; (2) senza `--auto`, la risposta dell'utente; (3) la prima idea `to do` in `foglio_idee`, se è nel profilo e il connettore c'è: mettila `in progress`. Le intestazioni e le parole possono essere diverse o mancare: `da fare`, "TODO" o uno stato vuoto valgono `to do`, stati come `on hold` o "forse" no. Salta gli argomenti in `VS stato argomenti`; (4) skill `ideas-find`: con `--auto` prendi la prima, altrimenti fai scegliere.

Se l'argomento dato dall'utente risulta già fatto (`VS stato argomenti` o foglio), senza `--auto` dillo e chiedi se rifarlo; con `--auto` prosegui e scrivilo nel log.

`VS stato nuovo "argomento" --format F --duration N --options "lang=XX style=... model=... long-video auto economy"` crea `C` (solo le opzioni usate). Ogni altra cartella o file che ti serve ha un nome inglese. Poi chiudi la fase `argomento`.

## Fase 2: script

1. Scrivi il patto in `C/script/brief.md`, come nel punto 1 di `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`. Se l'argomento è un'idea precisa, la promessa è quella: non allargarla.
2. Tre agenti `video-studio:script-writer` in parallelo, stesso argomento e stesso patto, cartelle `C/script/1`, `2`, `3`. Cambia solo la strada:
   - 1 **diretto**: la risposta, il fatto o il metodo, un passo dopo l'altro;
   - 2 **controcorrente**: ciò che quasi tutti credono o sbagliano, smontato con prove;
   - 3 **caso concreto**: una persona, un episodio o un esperimento, con tensione e soluzione.
3. Skill `video-studio:script-judge` su tutte le cartelle, giudizio in `C/script-review`. Agli agenti giudici non dire gli angoli.
4. Skill `video-studio:script-refine` sul vincitore. Poi controlla tu, in `script-final.md`: quattro sì nella prova dell'apertura e nessuna modifica richiesta lasciata `non fatta` senza un buon motivo. Altrimenti rilancia `script-refine` una volta. Copia il risultato in `C`: `script.txt`, `script-final.md`, `sources.md`, `pronunciation.json` se serve.
5. Senza `--auto`: mostra lo script finale, il motivo della scelta e la durata, e chiedi conferma. Una modifica si applica qui, prima della voce.

## Fase 3: voce

`VS voce --text C/script.txt --out C/voice --lang XX [--pronunciation C/pronunciation.json]`, **una volta sola**. Se la durata supera del 10% quella richiesta, torna a `script-refine` una volta.

## Fase 4: video

Con `--style` o `--long-video` salta questa sezione e usa quella con lo stesso nome in fondo.

1. Scegli due stili adatti all'argomento in `style-catalog.md` (`${CLAUDE_PLUGIN_ROOT}/vendor/explainer-video/skills/explainer-video/references/`): uno **2D** e uno **3D**. Non ripetere lo stile dell'ultimo lavoro. Scegli anche due musiche diverse.
2. Prepara `C/video-2d` e `C/video-3d`: in ognuna copia `voice.wav`, `captions.json`, `captions.srt`, `script.txt`, `sources.md`, poi `VS segmenti CARTELLA --format F`.
   Con `both`, ogni agente impagina le stesse scene per i due formati, in due cartelle (`video-2d-9x16`, `video-2d-16x9`): composizioni proprie, non ritagli.
3. Se Canva è attivo, prima la skill `video-studio:canva-visuals`, una volta sola, per entrambi.
4. Due agenti `video-studio:video-builder` in parallelo, uno per stile. I render si mettono in coda da soli.
5. Skill `video-studio:video-judge` sui due video. Se il vincitore ha difetti bloccanti o importanti, fai correggere **solo quei segmenti** a un `video-builder`, massimo 2 volte.

## Fase 5: copertina e SEO

Nella cartella del vincitore, due agenti in parallelo: `video-studio:thumb-maker` e `video-studio:seo-writer`. Poi controlla tu: titolo e testo di copertina devono completarsi, senza ripetere le stesse parole. Se si ripetono, cambia il testo di copertina. Rilancia `VS testi seo` e `VS testi copertina`.
Se Canva è attivo, infine la skill `video-studio:thumb-canva`.

## Fase 6: consegna

Skill `video-studio:deliver`, che segna anche l'argomento nel foglio delle idee, se c'è.

## Alla fine

Mostra, in breve:
- percorso della cartella e, se c'è, il link su Drive;
- vincitori di script e video, con punteggio e motivo;
- tempo impiegato, dai `minuti` di `state.json`;
- problemi rimasti e ciò che non è stato verificato, compreso che nessuno ha ascoltato l'audio;
- il testo di `thumbnail-prompt.txt` in un blocco di codice.

Ricorda che il video si può rifinire a mano con i segmenti separati nella cartella del lavoro, e che nulla è stato pubblicato.

## `--economy`

- 2 script (diretto e controcorrente) e un solo giudice.
- Un solo video completo. Un agente `video-builder` prepara un **provino** del segmento 1 in ciascuno dei due stili, in `C/sample-2d` e `C/sample-3d`. Guarda i due fogli, scegli lo stile migliore con una riga di motivo in `log.md`, poi un `video-builder` completa solo quello in `C/video`, riusando il suo provino.
- `video-judge` con un solo giudice e massimo 1 giro di correzioni.

## `--style`

Sostituisce la fase 4. Un solo motore, isolato dagli altri stili: niente `style-catalog.md`, `video-builder` o `canva-visuals`.

| Valore | Motore | Prima | Cartella `V` |
|---|---|---|---|
| `stickman-cartoon` | `cartoon` | `VS stickman cartoon` (la prima volta circa 310 MB) | `C/video-stickman` |
| `cartoon-3d` | `cartoon-3d` | `VS stili cartoon-3d` (la prima volta circa 370 MB) | `C/video-cartoon-3d` |

1. Installa il motore; se scarica qualcosa scrivilo nel log.
2. Prepara `V` con gli stessi file del punto 2 della fase 4, poi `VS segmenti V --format F --engine MOTORE`. Con `both`, due cartelle (`V-9x16`, `V-16x9`), ognuna con la sua composizione.
3. Un agente `video-studio:stickman-builder` per cartella, con motore, lingua e pubblico. Nessun secondo video a confronto e nessun provino, nemmeno con `--economy`.
4. Skill `video-studio:video-judge` sul video: approva o indica i difetti. Correzioni solo sui segmenti interessati, sempre con `stickman-builder`, massimo 2 volte (1 con `--economy`).

**Solo `cartoon-3d`**, che racconta storie:
- **Argomento** (fase 1): una storia vera e sorprendente, con più luoghi e più personaggi e un oggetto al centro. Dillo a `ideas-find`. Se l'argomento dato non è una storia, cerca quella vera che lo racconta meglio.
- **Script** (fase 2): ogni autore racconta **una sola storia vera** dal suo angolo, con una causa fisica e fatti verificati. Almeno due terzi delle frasi mostrano qualcuno che fa qualcosa in un luogo, in almeno 4 luoghi o momenti diversi; la spiegazione sta in una o due frasi, e si vede in un'azione.
- **Scene** (punto 3), da scrivere all'agente: il primo secondo mostra un personaggio o un'azione, non un tavolo vuoto; un'inquadratura ogni 2 secondi circa, con personaggi in almeno due su tre e ambienti pieni.

Nel resoconto finale scrivi lo stile al posto del confronto tra due video.

## `--long-video`

Sostituisce la fase 4. Script e voce restano unici, fatti nelle fasi 2 e 3: le parti si dividono solo le scene. Un solo stile e un solo video, anche senza `--economy`.

1. **Prepara** `C/video` con i file del punto 2 della fase 4, poi `VS segmenti C/video --format 16:9`. Scegli uno stile in `style-catalog.md`, diverso dall'ultimo lavoro e adatto a restare vario a lungo.
2. **Scena campione.** Un agente `video-studio:video-builder` riceve `C/video`, lo stile e lo script intero. Completa `style.json` (musica a capitoli compresa), scrive in `scene/drawings.js` i disegni comuni a **tutto** il video e la scena del solo segmento 1, poi si ferma alla prova. Guarda il foglio. Senza `--auto` mostralo e chiedi l'ok: è l'ultimo momento per cambiare stile spendendo poco.
3. **Dividi**: `VS segmenti C/video --parts 3`. Crea `part-1`, `part-2`, `part-3`, ognuna con i suoi segmenti.
4. **Tre agenti** `video-studio:video-builder` in parallelo, uno per parte. Di' a ognuno: cartella, che è una **parte** di un video più lungo, stile, segmento prima e dopo i suoi, e un tipo di inquadratura o ambiente che gli altri non usano, per non ripetersi. Se uno fallisce, rilancia solo quello nella sua cartella.
5. **Riunisci**: `VS segmenti C/video --merge`, poi skill `video-studio:edit-join` su `C/video`. Se un controllo del `--merge` non passa, rimanda la correzione all'agente di quella parte.
6. Skill `video-studio:video-judge` su `C/video`. Dai al giudice i secondi in cui iniziano le parti 2 e 3: lì stile e ritmo devono continuare senza stacchi. Correzioni solo sui segmenti interessati, in `C/video`, massimo 2 volte (1 con `--economy`).

Con `--resume`, se le cartelle `part-*` esistono riparti dal punto 4, solo per le parti incomplete.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.

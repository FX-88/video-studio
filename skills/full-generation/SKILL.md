---
name: full-generation
description: Crea un video completo da solo, dall'argomento alla consegna, con più agenti in parallelo. Parte solo quando lo chiama l'utente.
argument-hint: "[argomento] [--formato 9:16|16:9|entrambi] [--durata N] [--auto] [--economico] [--canva on|off] [--riprendi]"
disable-model-invocation: true
---

# /full-generation

Argomenti: `$ARGUMENTS`

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. `C` = cartella del lavoro.

**Tu coordini, gli agenti producono.** Passa agli agenti percorsi e istruzioni brevi, ricevi percorsi e riassunti. Non leggere script interi, codice delle scene o file che un agente ha già riassunto. Ciò che si misura con uno script non si chiede a un agente.

## Regole

- `--auto`: nessuna domanda. Ogni scelta va in `VS stato log C "scelta: motivo"`.
- Senza `--auto`: al massimo una domanda sull'argomento, se manca, e una conferma dopo lo script finale. Tutte le domande le fai tu, prima di avviare gli agenti.
- Ogni fase: `VS stato fase C NOME inizia`, poi `finita --nota "..."` oppure `fallita --nota "..."`. Dopo 2 tentativi il comando rifiuta: fermati e spiega il problema in parole semplici.
- Avvia gli agenti dello stesso gruppo **insieme, nello stesso messaggio**, e aspetta che finiscano tutti. Verifica che i file promessi esistano davvero prima di chiudere la fase.
- Se un agente fallisce, rilancia solo quello. Se resta un solo risultato utile su più, prosegui e scrivilo.
- Mai pubblicare nulla sui social.
- Non usare `edit-edits`.

## Fase 0: preparazione

1. `VS controlla`. Se il profilo manca o è incompleto: con `--auto` fermati e segnalalo, altrimenti proponi `/setup`. Se mancano dipendenze, fermati e indica `/setup`.
2. `--riprendi`: `VS stato riprendi`, poi salta alla fase `prossima` con formato, durata e opzioni salvate. Riusa ciò che c'è: non rifare le fasi finite.
3. Formato e durata: dal comando, altrimenti dal profilo. Canva: `--canva` vale solo per questo video, altrimenti il profilo. Se è spento, non cercare nemmeno il connettore.

## Fase 1: argomento

Il primo che funziona: (1) quello scritto nel comando; (2) senza `--auto`, la risposta dell'utente; (3) la prima idea `da fare` in `foglio_idee`, se è nel profilo e il connettore c'è: mettila `in corso`; (4) skill `ideas-find`: con `--auto` prendi la prima, altrimenti fai scegliere.

`VS stato nuovo "argomento" --formato F --durata N --opzioni "..."` crea `C`. Poi chiudi la fase `argomento`.

## Fase 2: script

1. Tre agenti `video-studio:script-writer` in parallelo, stesso argomento, cartelle `C/script/1`, `2`, `3`:
   - 1 **curiosità**: un fatto sorprendente da spiegare;
   - 2 **controcorrente**: un'idea comune da smontare con prove;
   - 3 **storia**: un caso concreto, con tensione e soluzione.
2. Skill `video-studio:script-judge` su tutte le cartelle, giudizio in `C/giudizio-script`. Agli agenti giudici non dire gli angoli.
3. Skill `video-studio:script-refine` sul vincitore. Copia il risultato in `C`: `script.txt`, `script-final.md`, `sources.md`, `pronuncia.json` se serve.
4. Senza `--auto`: mostra lo script finale, il motivo della scelta e la durata, e chiedi conferma. Una modifica si applica qui, prima della voce.

## Fase 3: voce

`VS voce --testo C/script.txt --out C/voce [--pronuncia C/pronuncia.json]`, **una volta sola**. Se la durata supera del 10% quella richiesta, torna a `script-refine` una volta.

## Fase 4: video

1. Scegli due stili adatti all'argomento in `style-catalog.md` (`${CLAUDE_PLUGIN_ROOT}/vendor/explainer-video/skills/explainer-video/references/`): uno **2D** e uno **3D**. Non ripetere lo stile dell'ultimo lavoro. Scegli anche due musiche diverse.
2. Prepara `C/video-2d` e `C/video-3d`: in ognuna copia `voice.wav`, `captions.json`, `captions.srt`, `script.txt`, `sources.md`, poi `VS segmenti CARTELLA --formato F`.
   Con `entrambi`, ogni agente impagina le stesse scene per i due formati, in due cartelle (`video-2d-9x16`, `video-2d-16x9`): composizioni proprie, non ritagli.
3. Se Canva è attivo, prima la skill `video-studio:canva-visuals`, una volta sola, per entrambi.
4. Due agenti `video-studio:video-builder` in parallelo, uno per stile. I render si mettono in coda da soli.
5. Skill `video-studio:video-judge` sui due video. Se il vincitore ha difetti bloccanti o importanti, fai correggere **solo quei segmenti** a un `video-builder`, massimo 2 volte.

## Fase 5: copertina e SEO

Nella cartella del vincitore, due agenti in parallelo: `video-studio:thumb-maker` e `video-studio:seo-writer`. Poi controlla tu: titolo e testo di copertina devono completarsi, senza ripetere le stesse parole. Se si ripetono, cambia il testo di copertina. Rilancia `VS testi seo` e `VS testi copertina`.
Se Canva è attivo, infine la skill `video-studio:thumb-canva`.

## Fase 6: consegna

Skill `video-studio:deliver`. Con `foglio_idee` e Drive funzionanti, segna l'idea `fatta` con il link.

## Alla fine

Mostra, in breve:
- percorso della cartella e, se c'è, il link su Drive;
- vincitori di script e video, con punteggio e motivo;
- tempo impiegato, dai `minuti` di `state.json`;
- problemi rimasti e ciò che non è stato verificato, compreso che nessuno ha ascoltato l'audio;
- il testo di `copertina-prompt.txt` in un blocco di codice.

Ricorda che il video si può rifinire a mano con i segmenti separati nella cartella del lavoro, e che nulla è stato pubblicato.

## `--economico`

- 2 script (curiosità e controcorrente) e un solo giudice.
- Un solo video completo. Un agente `video-builder` prepara un **provino** del segmento 1 in ciascuno dei due stili, in `C/provino-2d` e `C/provino-3d`. Guarda i due fogli, scegli lo stile migliore con una riga di motivo in `log.md`, poi un `video-builder` completa solo quello in `C/video`, riusando il suo provino.
- `video-judge` con un solo giudice e massimo 1 giro di correzioni.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.

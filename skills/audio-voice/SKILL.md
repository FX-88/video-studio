---
name: audio-voice
description: Genera la voce italiana da un testo, con i tempi di ogni parola e i sottotitoli. Usala per creare o rifare la traccia vocale di un video. Non per musica, effetti o mixaggio.
argument-hint: "[file di testo]"
---

# /audio-voice

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" voce --testo CARTELLA/script.txt --out CARTELLA
```

Usa la voce del profilo; `--voce it-IT-...` la cambia solo per questa volta, `--elenco` mostra quelle disponibili. Se il profilo manca, proponi `/setup`.

## 1. Regia

La voce legge ciò che è scritto: l'emozione nasce prima dal testo, poi dal tono.

- **Testo:** frasi di lunghezza diversa, domande vere, qualche punto esclamativo, puntini dove si trattiene il fiato. Ogni segno di punteggiatura diventa una pausa misurata, quindi mettilo dove una persona respirerebbe.
- **Toni**, tra parentesi quadre all'inizio di un passaggio. Valgono fino al tono successivo:

| Tono | Quando |
|---|---|
| `[curioso]` | domande, aperture |
| `[energico]` | partenze, cambi di marcia |
| `[incalzante]` | azione, sequenze rapide |
| `[ironico]` | battute, contraddizioni |
| `[misterioso]` | prima di svelare qualcosa |
| `[rivelazione]` | il dato o la frase che conta |
| `[grave]` | fatti seri, numeri enormi |
| `[intimo]` | quasi un segreto, chiusure |
| `[neutro]` | spiegazioni |

- `[pausa 0.5]` dopo una frase aggiunge mezzo secondo di silenzio.
- Un tono ogni 1-3 frasi. Cambiarlo a ogni frase, o a metà frase più di una o due volte, spezza la voce. `[rivelazione]` al massimo 3 volte al minuto.
- Le indicazioni non si sentono e non finiscono nei sottotitoli.

```
[curioso] E se appoggiassimo l'Everest sul fondo? [rivelazione] La cima resterebbe sommersa.
```

## 2. Pronuncia
Cerca nel testo nomi stranieri, sigle e parole inglesi. Se serve, crea `CARTELLA/pronuncia.json`, ad esempio `{"NASA": "Nasa"}`, e aggiungi `--pronuncia CARTELLA/pronuncia.json`. Cambia solo la lettura, mai i sottotitoli. La chiave è la parola senza punteggiatura.

## 3. Risultati
`voice.wav`, `captions.json` (parole e frasi con i tempi), `captions.srt`. Non elaborare la voce con effetti, cambi di altezza o eco: l'utente li ha provati e la rendono robotica.

Se il servizio non risponde, lo script riprova da solo e poi si ferma, senza usare altre voci. Riferisci l'errore. L'agente non sente l'audio: chiedi all'utente di ascoltarlo.

Il testo viene inviato al servizio vocale online di Microsoft.

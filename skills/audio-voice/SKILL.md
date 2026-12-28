---
name: audio-voice
description: Genera la voce da un testo, in inglese o in altre cinque lingue, con i tempi di ogni parola e i sottotitoli. Usala per creare o rifare la traccia vocale di un video. Non per musica, effetti o mixaggio.
argument-hint: "[file di testo] [--lang it|en|es|fr|de|pt]"
---

# /audio-voice

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" voce --text CARTELLA/script.txt --out CARTELLA
```

Usa lingua e voce del profilo. `--lang en` cambia lingua solo per questa volta e prende la voce predefinita di quella lingua; `--voice en-US-...` ne sceglie una precisa; `--list --lang en` mostra quelle disponibili. Per cambiare in modo stabile: `/setup --lang`. Il testo deve essere già scritto nella lingua scelta: la voce non traduce. Se il profilo manca, proponi `/setup`.

## 1. Regia

La voce legge ciò che è scritto: l'emozione nasce prima dal testo, poi dal tono.

- **Testo:** frasi di lunghezza diversa, domande vere, qualche punto esclamativo, puntini dove si trattiene il fiato. Ogni segno di punteggiatura diventa una pausa misurata, quindi mettilo dove una persona respirerebbe.
- **Toni**, tra parentesi quadre all'inizio di un passaggio. Valgono fino al tono successivo:

| Tono | Quando |
|---|---|
| `[curious]` | domande, aperture |
| `[energetic]` | partenze, cambi di marcia |
| `[urgent]` | azione, sequenze rapide |
| `[ironic]` | battute, contraddizioni |
| `[mysterious]` | prima di svelare qualcosa |
| `[reveal]` | il dato o la frase che conta |
| `[serious]` | fatti seri, numeri enormi |
| `[intimate]` | quasi un segreto, chiusure |
| `[neutral]` | spiegazioni |

- `[pause 0.5]` dopo una frase aggiunge mezzo secondo di silenzio.
- Un tono ogni 1-3 frasi. Cambiarlo a ogni frase, o a metà frase più di una o due volte, spezza la voce. `[reveal]` al massimo 3 volte al minuto.
- Le indicazioni si scrivono in inglese in ogni lingua, non si sentono e non finiscono nei sottotitoli. Quelle italiane degli script vecchi funzionano ancora.

```
[curious] E se appoggiassimo l'Everest sul fondo? [reveal] La cima resterebbe sommersa.
```

## 2. Pronuncia
Cerca nel testo sigle, nomi e parole di un'altra lingua. Se serve, crea `CARTELLA/pronunciation.json`, ad esempio `{"NASA": "Nasa"}`, e aggiungi `--pronunciation CARTELLA/pronunciation.json`. Cambia solo la lettura, mai i sottotitoli. La chiave è la parola senza punteggiatura.

## 3. Risultati
`voice.wav`, `captions.json` (parole e frasi con i tempi), `captions.srt`. Non elaborare la voce con effetti, cambi di altezza o eco: l'utente li ha provati e la rendono robotica.

Se il servizio non risponde, lo script riprova da solo e poi si ferma, senza usare altre voci. Riferisci l'errore. L'agente non sente l'audio: chiedi all'utente di ascoltarlo.

Il testo viene inviato al servizio vocale online di Microsoft.

---
name: edit-join
description: Unisce i segmenti di un video di video-studio, aggiunge voce, musica ed effetti e verifica il risultato. Usala dopo il render dei segmenti. Non per unire video qualsiasi.
argument-hint: "[cartella del lavoro]"
---

# /edit-join

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" unisci CARTELLA
```

Cartella: `$ARGUMENTS`. Crea `video-9x16.mp4` o `video-16x9.mp4`: H.264 e AAC, voce intera, musica circa 13 dB sotto la voce, -14 LUFS.

1. Se manca o non è aggiornato un segmento, lo script lo dice: rifai solo quello con `/video-segments`.
2. Tutte le verifiche devono essere `OK`; i valori restano in `checks.json`. Con un `ERRORE`, correggi la causa e rilancia, massimo 2 volte, poi spiega il problema in parole semplici.
3. Guarda `previews/final-check.jpg`: il testo dei sottotitoli deve corrispondere a quello stampato a inizio, metà e fine; ai due lati di ogni giuntura non devono esserci fotogrammi vuoti.
4. I sottotitoli sono già dentro le scene: non aggiungerli di nuovo.
5. Lo script segna l'argomento nella memoria locale. Se il lavoro non arriva da un altro comando che lo fa già, correggi la frase con `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" stato ricorda CARTELLA "argomento in una frase"` e segui "Video fatto" di `video-studio:ideas-save`.

Musica, volume ed effetti si cambiano in `style.json` e `segments.json` (sezione "Suono" di `/video-segments`): poi basta rilanciare, senza rifare il render. L'agente misura l'audio ma non lo sente: chiedi all'utente di ascoltarlo.

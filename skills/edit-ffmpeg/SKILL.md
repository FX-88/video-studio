---
name: edit-ffmpeg
description: Taglia, converte, comprime, ridimensiona, estrae audio o fotogrammi, crea GIF e aggiunge sottotitoli a video e audio esistenti. Usala per operazioni su file. Non per unire i segmenti di un lavoro di video-studio, per quello c'è edit-join.
argument-hint: "[operazione] [file]"
---

# /edit-ffmpeg

Richiesta: `$ARGUMENTS`. Le ricette sono in `${CLAUDE_PLUGIN_ROOT}/vendor/ffmpeg-skill/SKILL.md`: leggi solo la sezione che serve.

`VS` = `"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}"`. Usa sempre `VS ffmpeg ...` e `VS ffprobe ...`: hanno i filtri per i sottotitoli, che la versione normale su Mac non ha.

**Adattamenti, prevalgono sull'originale:**
- Prima `VS ffprobe` sul file. **Mai sovrascrivere l'originale**: scrivi accanto un nome nuovo, ad esempio `video-taglio.mp4`.
- Taglio preciso: `-ss` prima di `-i` e ricodifica. `-c copy` solo se va bene un taglio al fotogramma chiave più vicino, e dillo.
- Codifica finale: `-c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart`. Ignora `-strict experimental`, è superato.
- Preset: YouTube 1920x1080, Shorts, Reel e TikTok 1080x1920. Per cambiare formato non deformare: ritaglia, oppure sfondo sfocato, e di' cosa si perde.
- Sottotitoli: `subtitles=file.srt` per fissarli nell'immagine, `-c:s mov_text` per una traccia separata.
- Dopo, controlla con `VS ffprobe` durata, risoluzione e audio, e riporta peso prima e dopo.

Non modificare i file del plugin (`${CLAUDE_PLUGIN_ROOT}`): se trovi un errore, segnalalo all'utente.

---
name: deliver
description: Raccoglie video, copertina e SEO di un lavoro finito in una cartella per data e, se possibile, la copia su Google Drive. Usala alla fine di un video. Non pubblica nulla sui social.
argument-hint: "[cartella del lavoro]"
---

# /deliver

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/vs" "${CLAUDE_PLUGIN_DATA}" consegna CARTELLA [CARTELLA-ALTRO-FORMATO] --title "Titolo breve"
```

Servono il video finito, `thumbnail-prompt.txt`, `thumbnail-reference.png` e `seo.txt`: se mancano, prima `/thumb-prompt` e `/seo-package`.

1. Copia i file in `AAAA-MM-GG/titolo-breve/`, più i tempi di parole e scene in `data/`, che servono a `/channel-retention`, senza mai sovrascrivere, e li confronta con gli originali. La copia locale sta in `~/Movies/video-studio/deliveries` (Linux: `~/Videos/...`); `--in` la cambia.
   Se la copia è riuscita, elimina dalla cartella di lavoro i file intermedi (colonna sonora smontata, parti già riunite, voci di prova) e dice quanti MB ha liberato: riferiscilo. Restano voce, tempi, scene, segmenti e video. Non cancellare altro.
2. **Google Drive.** Se nel profilo `cartella_drive` è `solo copia locale`, non cercare Drive. Altrimenti:
   - con l'app Google Drive per Mac, lo script copia nella cartella sincronizzata; `--drive "Nome cartella"` sceglie la sottocartella;
   - senza app, prova il connettore Google Drive per i file piccoli (testi e PNG). Un video è troppo grande per passare dal connettore: lascialo in locale e dillo.
   - Controlla che i file risultino su Drive prima di dire che ci sono: la copia nella cartella sincronizzata non è ancora il caricamento online.
3. Se nel profilo c'è `foglio_idee`, segui "Video fatto" di `video-studio:ideas-save`: il link è quello di Drive, se la copia c'è, altrimenti resta vuoto.
4. Di' dove sono i file, stampa in chat `thumbnail-prompt.txt` in un blocco di codice e ricorda che nulla è stato pubblicato.

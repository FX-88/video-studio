---
name: thumb-canva
description: Crea copertine modificabili nel Canva dell'utente a partire da copertina-prompt.txt. Usala solo se Canva è attivo nel profilo. Per il solo testo da incollare altrove c'è thumb-prompt.
argument-hint: "[cartella del lavoro]"
---

# /thumb-canva

1. Leggi `canva` in `${CLAUDE_PLUGIN_DATA}/profile.md`. Se è `no` e l'utente ha chiamato questo comando a mano, chiedi se attivarlo; altrimenti fermati senza chiamare il connettore.
2. Leggi i 2 concetti di `copertina-prompt.txt` in `$ARGUMENTS`. Se manca, prima `/thumb-prompt`.
3. Cerca gli strumenti Canva disponibili e rispetta le conferme che richiedono. Carica `copertina-riferimento.png`, oppure genera l'immagine con il prompt del file se il fotogramma non basta.
4. Crea un design **modificabile** per concetto, con il Brand Kit se esiste: 1920x1080 per il 16:9, 1080x1920 per il 9:16. Nel 9:16 tieni testo e soggetto lontani dai bordi alto e basso.
5. Guarda le versioni intere e ridotte a circa 160 pixel di larghezza. Scegli la più leggibile e correggi gli errori di testo.
6. Esporta in PNG sotto i 2 MB come `copertina-16x9.png` o `copertina-9x16.png` nella cartella del lavoro. Annota in `log.md` il link al design e che l'immagine è creata con l'IA, se lo è.
7. Se per un ritocco cambi il prompt, aggiorna anche `copertina-prompt.txt`.

Niente copertine, marchi o personaggi altrui; volti di persone reali solo con l'ok dell'utente. Se Canva non risponde, consegna testo e fotogramma di riferimento e avvisa.

---
name: script-hooks
description: Genera e valuta i ganci iniziali di uno script video, cioè le parole dei primi secondi, e tiene i migliori. Usala per un argomento o per migliorare l'apertura di uno script. Non per scrivere lo script intero.
argument-hint: "[argomento o cartella dello script]"
---

# /script-hooks

Per `$ARGUMENTS`. Leggi `hooks.md` e la sezione "Hook score" di `script-rules.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/studio-script/skills/studio-script/references/`. Usa solo la modalità `hook`. Prima leggi `${CLAUDE_PLUGIN_ROOT}/modelli/script.md`, che prevale: patto, apertura secondo il contenuto, prova dell'apertura. Se esiste `${CLAUDE_PLUGIN_DATA}/channel-lessons.md`, leggilo e usalo come dice quel file.

**Adattamenti, prevalgono sull'originale:**
- `voice.md` e `swipe.md` non servono: pubblico, tono e nicchia vengono da `${CLAUDE_PLUGIN_DATA}/profile.md`. Nessuna domanda, nessun servizio esterno.
- Non c'è un creatore in camera: niente "io", esperienze personali o risultati propri. Scarta le formule che li richiedono: molte sono nate per chi vende corsi o servizi. Le forme della tabella di `script.md` vengono prima.
- Nella lingua dello script (senza script, quella di `--lang` o del profilo), parlata e scritta direttamente. Salta `humanize`.

1. Scrivi 10 ganci: almeno 4 con la forma adatta a questo contenuto, gli altri con almeno 3 forme o formule diverse. Massimo 12 parole, o 16 per domanda e risposta insieme; il soggetto, con il nome che tutti conoscono, nelle prime 6.
2. Passa ognuno alla prova dell'apertura: con un solo no è scartato. Valuta gli altri su 10: specifico, tensione, chi guarda, rapido, vero (0-2 ciascuno). "Vero" vale 0 se lo script o `sources.md` non lo mantengono: in quel caso scartalo anche se gli altri punti sono alti.
3. Rifai quelli sotto 7. Se dopo un giro restano sotto, dillo.
4. Consegna i 4 migliori in `hooks.md` (nella cartella dello script, se c'è): testo parlato, massimo 6 parole a schermo che non lo ripetono, formula, voto, punto debole. Il primo è quello con il voto più alto, ed è quello che apre lo script: se non si lega al corpo, cambia il corpo. Per ognuno scrivi anche la domanda che resta aperta.

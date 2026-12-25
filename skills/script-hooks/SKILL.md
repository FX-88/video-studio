---
name: script-hooks
description: Genera e valuta i ganci iniziali di uno script video, cioè le parole dei primi secondi, e tiene i migliori. Usala per un argomento o per migliorare l'apertura di uno script. Non per scrivere lo script intero.
argument-hint: "[argomento o cartella dello script]"
---

# /script-hooks

Per `$ARGUMENTS`. Leggi `hooks.md` e la sezione "Hook score" di `script-rules.md` in `${CLAUDE_PLUGIN_ROOT}/vendor/studio-script/skills/studio-script/references/`. Usa solo la modalità `hook`.

**Adattamenti, prevalgono sull'originale:**
- `voice.md` e `swipe.md` non servono: pubblico, tono e nicchia vengono da `${CLAUDE_PLUGIN_DATA}/profile.md`. Nessuna domanda, nessun servizio esterno.
- Non c'è un creatore in camera: niente "io", esperienze personali o risultati propri. Scarta le formule che li richiedono.
- Nella lingua dello script (senza script, quella di `--lingua` o del profilo), parlata e scritta direttamente. Salta `humanize`.

1. Scrivi 10 ganci da almeno 6 formule diverse, ognuno di massimo 12 parole, con l'argomento nelle prime 5.
2. Valuta ognuno su 10: specifico, tensione, chi guarda, rapido, vero (0-2 ciascuno). "Vero" vale 0 se lo script o `sources.md` non lo mantengono: in quel caso scartalo anche se gli altri punti sono alti.
3. Rifai quelli sotto 7. Se dopo un giro restano sotto, dillo.
4. Consegna i 4 migliori in `ganci.md` (nella cartella dello script, se c'è): testo parlato, massimo 6 parole a schermo che non lo ripetono, formula, voto, punto debole. Il primo è quello consigliato.

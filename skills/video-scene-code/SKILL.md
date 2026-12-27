---
name: video-scene-code
description: Regole per scrivere il codice delle scene animate di video-studio. Da applicare solo mentre si scrivono o correggono i file in scene/. Non riguarda script, montaggio o altro codice.
user-invocable: false
---

# Codice delle scene

Leggi `${CLAUDE_PLUGIN_ROOT}/vendor/ponytail/skills/ponytail/SKILL.md` e applicane il livello **lite**, solo per i file in `scene/`. Finite le scene, queste regole non valgono più. Se nella sessione è attivo un livello più severo, per le scene vale questo.

- Prima riusa: `base.js`, `drawings.js`, poi i moduli in `/core/runtime/` e le demo degli stili di explainer-video. Nessuna libreria nuova, nessun file scaricato da internet.
- Un disegno usato in due segmenti sta in `drawings.js`, una volta sola.
- Nessuna opzione o astrazione "per dopo".

**Mai semplificare** animazioni, transizioni, sottotitoli, luci, texture o altri dettagli visivi dello stile. Il codice minimo serve a scriverlo meglio, non a mostrare meno.

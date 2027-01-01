# video-studio: how it works

**English** · [Italiano](#video-studio-come-funziona)

How the plugin is organised, what each skill does and which options it takes. To install it, read the [README](../README.md). To connect Google services, read [google.md](google.md).

## What it does

You give it a topic; it gives you a finished animated video, with voice, subtitles, music, thumbnail text and SEO text. Everything is drawn in code and rendered on your computer. It never publishes anything by itself.

There are two ways to use it:

- **One command**: `/full-generation` runs the whole process.
- **One step at a time**: every step is also a separate command, and works on the folder left by the previous one.

## The process

```mermaid
flowchart LR
  A[Topic] --> B[Scripts<br>and judge]
  B --> C[Voice<br>and word timing]
  C --> D[Segments<br>10-20 s each]
  D --> E[Scenes<br>preview, render]
  E --> F[Join: voice,<br>music, effects]
  F --> G[Video judge]
  G --> H[Thumbnail<br>and SEO]
  H --> I[Delivery]
```

| Phase | What happens | Commands for this step only |
|---|---|---|
| Topic | taken from the command, your ideas sheet or a search | `/ideas-find` |
| Script | one promise fixed at the start, 3 scripts that keep it in different ways, sources included; judges pick one, then it is refined ([how](#how-a-script-is-judged)) | `/script-short`, `/script-long`, `/script-judge`, `/script-refine` |
| Voice | one audio file plus the exact time of every word | `/audio-voice` |
| Video | the audio is cut at pauses; each segment is drawn, checked on a sheet of frames, then rendered. Two versions in different styles | `/video-segments`, `/edit-join` |
| Judge | automatic measurements plus a judge that did not make the video | `/video-judge` |
| Thumbnail and SEO | text for an image generator, title, description, tags, captions | `/thumb-prompt`, `/seo-package` |
| Delivery | everything in a dated folder, and on Google Drive if connected | `/deliver` |

If it is interrupted, `/full-generation --resume` continues from the last completed phase.

### How a script is judged

The same rules apply to every topic: curiosities, tutorials, stories, opinions, comparisons.

- **The promise.** Before writing, one sentence says what will make people stop scrolling. Every script opens with it and answers it at the end.
- **The opening** depends on what the video does: a fact that is already surprising is said at once; a "why" starts with the question and an unexpected piece of the answer; a tutorial starts with the result or the mistake; a true story starts with the moment everything changes.
- **The 3-second test.** Hearing only the first 3 seconds: is the subject clear? Is there a question left open? Does it start without dates, places or greetings? Does the script really answer? A single "no" and the opening is rewritten, whatever the score.

| Score | Points |
|---|---|
| Opening | 25 |
| Attention to the end | 20 |
| Promise kept | 15 |
| Clarity | 15 |
| Accuracy | 10 |
| Can be drawn | 10 |
| Originality | 5 |

### Videos from an everyday question

```text
/full-generation --question "Why does soda go flat even when the bottle is closed?"
/script-short --question "Why is my charger hot with no phone on it?"
```

With `--question` the video answers something people wonder about at home. Without it nothing changes. **You can leave the question out** (`--question` alone, same in both commands). The plugin makes at most 3 searches for questions people ask in your niche (Quora, reader-question columns, the web) and picks the most interesting one: something people often see or do and want to talk about, or something little known ("Have you ever heard of...?"). Personal and adult questions are dropped. Only if nothing is left does it invent one for your niche. It says where the question comes from and marks it as used (also in your ideas sheet, as `in progress`). A `to do` question of yours in the sheet comes first. YouTube is not used to find questions, and Reddit does not allow the search. **The question is checked first**, on serious sources, and the answer decides the script:

| What the check finds | How the script goes |
|---|---|
| it really happens and it is normal | question, a surprising first answer, a short story that leads to the cause, advice |
| it is a sign of a fault or a danger | question, "it shouldn't", the cause, what to do now, how to avoid it |
| it is a myth | question, "no", "if it were true..." told as a story, what really happens, what to do |
| the sources are not enough | no script: you are told, and asked for another question |

The advice is always the safest one, especially with chemicals: nothing about opening, repairing, mixing or trying at home. The plugin can still be wrong: read the script and its `sources.md` before making the video. `/script-short` is the cheap way to see it first. Not for `--long-video`.

### Long videos

With `--long-video` the script and the voice stay in one piece. One agent draws a sample scene and the drawings shared by the whole video; without `--auto` you approve it before the expensive part. Then three agents draw one part each, and the plugin joins everything with a single soundtrack.

### Topics already used

So as not to make the same video twice, the plugin remembers topics in two places:

| Memory | Where | Who fills it in |
|---|---|---|
| local | `topics.json`, in the plugin's data folder on that computer | every command that finishes a video, by itself |
| shared | your ideas sheet on Google Sheets, the same on all your computers | the same commands, if the sheet is in the profile and the connector works |

To make a topic available again: `/ideas-save --forget "pigeons"` for one, `/ideas-save --forget all` for all. The videos stay where they are.

`/ideas-find` and `/full-generation` read both. Without Google, or if it does not answer, the local one is enough. To create the sheet use `/setup --google` or `/ideas-save`; how it is made is in [google.md](google.md#preparing-the-ideas-sheet).

### Changing niche or starting over

| Command | What changes | What stays |
|---|---|---|
| `/setup --niche "cooking"` | niche and audience; it asks whether tone, goal and topics to avoid are still right | language, voice, format, topics already used |
| `/setup --reset` | profile, topics already used and channel lessons are cleared; document, ideas sheet and YouTube are disconnected; then the questions start again | videos, your Google files, your YouTube channel, downloaded voices, music and libraries |

- **Old ideas:** with an ideas sheet, `--niche` lists the `to do` ones that no longer fit and asks whether to set them to `on hold`. Otherwise `/full-generation` would pick them first.
- **Google document:** if you use one, write the new niche there too, or the next `/setup --refresh` will offer the old one again.
- **Before a reset** you see what will be removed and confirm. Profile, topics and draft replies are kept in `reset-backup`, in the plugin's data folder; YouTube access is not, and is set up again with `/setup --google`.
- The plugin handles one channel at a time.

## Who draws the scenes

| Engine | Look | How to choose it |
|---|---|---|
| explainer-video (default) | over 100 2D and 3D styles | nothing to add |
| `whiteboard` | stick figures drawn by hand, one stroke at a time | `--style whiteboard`, or `/stickman-video` |
| `cartoon` | flat coloured stick characters that walk and hold objects | `--style stickman-cartoon`, or `/stickman-video --style cartoon` |
| `cutout` | flat cutout characters, name tags, stamps, speech bubbles | `--style cutout`, or `/cutout-video` |
| `cartoon-3d` | paper characters in a 3D miniature | `--style cartoon-3d`, or `/cartoon-3d` |

Only the drawing changes: script, voice, music, effects, judge and delivery are the same for all of them. A folder uses one engine. `/full-generation` uses all of them. The separate commands stop at the finished video: you add judge, thumbnail, SEO and delivery with their own commands.

### Values of `--style` in `/full-generation`

With a value you get one video in that style, with judge, thumbnail, SEO and delivery. Without it, two videos (one 2D, one 3D) and the better one wins.

| Value | Look | Download the first time |
|---|---|---|
| `cartoon-3d` | paper characters in a 3D miniature | about 370 MB |
| `stickman-cartoon` | flat coloured stick characters that walk and hold objects | about 310 MB |
| `whiteboard` | stick figures drawn by hand, one stroke at a time | nothing |
| `cutout` | flat cutout characters, name tags, stamps, speech bubbles; told in the second person or through one character | less than 1 MB, needs `cairo` |
| `B3` | white glowing figures on an old dark television | about 800 MB, after you confirm |
| `B7` | pixel art, like a small video game | about 800 MB, after you confirm |
| any catalogue name | one of the 132 in the [full style list](#full-style-list), for example the ones below | nothing |

| Catalogue name | Good for |
|---|---|
| `kurzgesagt-cosmos` | science and space |
| `nasa-cosmos-sim` | planets, orbits, missions |
| `branch-hardware-3d` | what is inside a device |
| `lesics-engineering-3d` | how a machine works |
| `amerra-medical-3d` | the human body |
| `infographics-flat-motion` | quick facts and numbers |
| `clean-vector-explainer` | clear general explanations |
| `vox-halftone` | news and investigations |
| `lemmino-noir-dossier` | mysteries |
| `fern-3d-crime-room` | crimes reconstructed in 3D |
| `oversimplified-history-stage` | history told as comedy |
| `teded-editorial-cutout` | animated illustration, like TED-Ed |
| `cgpgrey-stick-logic` | ideas and reasoning with stick figures |

`B1`, `B2`, `B4`-`B6`, `B8`, `B10` and `A1`-`A10` are not values here: they need images or videos from outside services, or do not give a finished video with a voice. Use them with `/stickman-video`.

### Full style list

All 132 names are in the **[style catalogue](../vendor/explainer-video/skills/explainer-video/references/style-catalog.md)**, in 8 collections. The value for `--style` is the name in the `Slug` column; click it to open the style's sheet. The catalogue also says what each style is good for and which YouTube channel it recalls. It comes from the original project, so some headings are in Chinese too, and it has no pictures: for those use the gallery under [the default styles](#the-default-styles).

## See each style before choosing

Every look comes from a public project with sample images. The links open the version copied into this plugin. The plugin draws its own scenes, so expect the same style, not an identical video.

| Command | Original skill | See it |
|---|---|---|
| `/full-generation`, `/video-segments`, `/video-explainer`, with no style | [explainer-video](https://github.com/doorlessai/explainer-video) | [gallery with moving samples](https://doorlessai.github.io/explainer-video/), see [the default styles](#the-default-styles) |
| `/full-generation --style whiteboard`<br>`/stickman-video` | [stickman-video-director](https://github.com/doorlessai/stickman-video-director), style B9 | [B9 · Whiteboard Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b9-bridge.gif) |
| `/full-generation --style stickman-cartoon`<br>`/stickman-video --style cartoon`<br>`/stickman-short` | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts) | [Last Train](https://github.com/SyedBahjat/claude-stickman-shorts/blob/2fb64aa5c3e8a1df59a7cdd1651126cdc9cc2d9e/assets/lasttrain-p1.gif), [FreshCo](https://github.com/SyedBahjat/claude-stickman-shorts/blob/2fb64aa5c3e8a1df59a7cdd1651126cdc9cc2d9e/assets/freshco-p1.gif); [made with the plugin](examples/lost-en.mp4) |
| `/stickman-video --style B1`...`B10`, `A1`...`A10` | [stickman-video-director](https://github.com/doorlessai/stickman-video-director) | [the other stickman styles](#the-other-stickman-styles); in `/full-generation` also `B3` and `B7` |
| `/full-generation --style cutout`<br>`/cutout-video` | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill), `growkaz-cutout-tales` | [sample](https://github.com/playlikemen/roblox-reels-skill/blob/fd5397d9f4dd28640caabd70c4ccf7bcf8c03047/docs/skills/growkaz-cutout-tales.gif) |
| `/full-generation --style cartoon-3d`<br>`/cartoon-3d` | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill), `cartoon-3d-short` | [sample](https://github.com/playlikemen/roblox-reels-skill/blob/fd5397d9f4dd28640caabd70c4ccf7bcf8c03047/docs/skills/cartoon-3d-short.gif); [made with the plugin](examples/solar-storm-en.mp4) |

### The default styles

There are 132, in 8 collections. Without instructions the plugin picks: `/full-generation` makes one 2D and one 3D version. In `/full-generation` these names work with `--style`; in the other commands write the name in the request, for example `/video-segments FOLDER, in the kurzgesagt-cosmos style`. After the video, the style used is in `style.json`.

Collection names open the gallery, style names open a picture. The gallery belongs to the original project and may also show newer styles that the plugin does not have.

| Collection | Styles | Examples, and the YouTube channel they recall |
|---|---|---|
| [Products and launches](https://doorlessai.github.io/explainer-video/#01-product-launch) | 10 | [`macbook-3d-showcase`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/macbook-3d-showcase.webp), [`bento-keynote`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/bento-keynote.webp), [`github-3d-skyline`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/github-3d-skyline.webp) |
| [Viral shorts](https://doorlessai.github.io/explainer-video/#02-viral-shorts) | 11 | [`infographics-flat-motion`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/infographics-flat-motion.webp) (The Infographics Show), [`casually-minimal-doodle`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/casually-minimal-doodle.webp) (Casually Explained), [`quiz-countdown-hook`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/quiz-countdown-hook.webp) |
| [AI and technology](https://doorlessai.github.io/explainer-video/#03-ai-tech) | 18 | [`llm-transformer-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/llm-transformer-3d.webp) (3Blue1Brown), [`branch-hardware-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/branch-hardware-3d.webp) (Branch Education), [`intuitive-3d-physics`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/intuitive-3d-physics.webp) (Eugene Khutoryansky) |
| [Investigations and crime](https://doorlessai.github.io/explainer-video/#04-documentary) | 14 | [`vox-halftone`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/vox-halftone.webp) (Vox), [`lemmino-noir-dossier`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/lemmino-noir-dossier.webp) (LEMMiNO), [`fern-3d-crime-room`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/fern-3d-crime-room.webp) (fern) |
| [Money, history and maps](https://doorlessai.github.io/explainer-video/#05-finance-maps) | 31 | [`oversimplified-history-stage`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/oversimplified-history-stage.webp) (OverSimplified), [`geopolitics-chokepoint`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/geopolitics-chokepoint.webp) (Johnny Harris), [`empire-territory-timelapse`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/empire-territory-timelapse.webp) (RealLifeLore) |
| [Science and 3D worlds](https://doorlessai.github.io/explainer-video/#06-science-3d) | 33 | [`kurzgesagt-cosmos`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/kurzgesagt-cosmos.webp) (Kurzgesagt), [`clean-vector-explainer`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/clean-vector-explainer.webp) (Simply Animated Visuals), [`amerra-medical-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/amerra-medical-3d.webp) (Amerra), [`organ-physiology-anim`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/organ-physiology-anim.webp) (AniMedical), [`nasa-cosmos-sim`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/nasa-cosmos-sim.webp) (NASA Goddard), [`lesics-engineering-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/lesics-engineering-3d.webp) (Lesics) |
| [Mind and books](https://doorlessai.github.io/explainer-video/#07-courses-books) | 9 | [`cgpgrey-stick-logic`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/cgpgrey-stick-logic.webp) (CGP Grey), [`desktop-stickman-studio`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/desktop-stickman-studio.webp) (Alan Becker), [`schooloflife-vintage-collage`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/schooloflife-vintage-collage.webp) (The School of Life) |
| [Cinema and visual craft](https://doorlessai.github.io/explainer-video/#08-creative-brand) | 6 | [`teded-editorial-cutout`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/teded-editorial-cutout.webp) (TED-Ed), [`sports-telestrator`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/sports-telestrator.webp) (Tifo), [`swiss-kinetic`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/swiss-kinetic.webp) |

### The other stickman styles

For `/stickman-video --style CODE`. The first time, except for `B9`, it asks before downloading about 800 MB.

| Code | Look | What it needs |
|---|---|---|
| `B1` | [Minimal Line Art](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b1-minimal-handdrawn.gif): black lines on near-white paper, a few coloured props | images from an AI generator, usually paid |
| `B2` | [Colorful Hand-Drawn](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b2-colorful-sleep.gif): fine ink, soft colours, warm paper | images from an AI generator, usually paid |
| `B3` | [Retro TV](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b3-tv-night-signal.gif): glowing white figures on an old dark TV | nothing else, free |
| `B4` | [Survival Thriller](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b4-dispatch.gif): half-shadow, white gloves, suspense | images from an AI generator, usually paid |
| `B5` | [Avatar Explainer](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b5-character-explainer.gif): a presenter in the corner, stick figures act out the idea | images from an AI generator, usually paid |
| `B6` | [Meme Story Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b6-dynamic-meme-dandelion-16x9.gif): exaggerated meme faces, layered scenery | images from an AI generator, usually paid |
| `B7` | [Pixel Theater](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b7-pixel-theater.gif): pixel art, like a small video game | nothing else, free |
| `B8` | [Greek Mythology](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b8-midas-approved-r3-v1.gif): painted temples, golden light | images from an AI generator, usually paid |
| `B9` | [Whiteboard Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b9-bridge.gif): drawn stroke by stroke on white | nothing else, free: it is `whiteboard` |
| `B10` | [Slice of Life](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b10-dark-night-16x9-v5.gif): rounded white faceless figures, night or warm rooms | your own drawings; no voice |

The `A` styles do not make the video: they write the prompts for an external video generator, often paid.

| Code | Look |
|---|---|
| `A1` | [Classic Black & White](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/light-theme-demo.gif): black on white, or white on black |
| `A2` | [Modern Pop](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-2a-demo.gif): red beanie and yellow shirt, tech or city settings |
| `A3` | [Prehistoric Cave](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-3-demo.gif): cavemen, rough lines, dark comedy |
| `A4` | [Cozy Storytelling](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-4-cozy-station.gif): everyday places, gentle light |
| `A5` | [Historical Cartoon](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-5-japan.gif): period costumes and buildings, bold outlines |
| `A6` | [Amber Noir](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-6-amber-noir-mcp.gif): orange hood, golden light, deep shadows |
| `A7` | [Rubber Hose Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-7-rubber-hose.gif): vintage cartoon, elastic movements |
| `A8` | [Studio Ghibli](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-8-graphic-novel-2.gif): hand-painted landscapes, sky and sea |
| `A9` | [Voxel Sandbox](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-9-voxel-sandbox-2.gif): a world made of cubes |
| `A10` | [Paper Stop Motion](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/a10-paper-stop-motion-rain-cloud.gif): layers of cut paper, moved step by step |

### More detail in cartoon 3D

![Two scenes in cartoon 3D: before, with the plugin's objects, with the HD assets](examples/cartoon-3d-hd.jpg)

The cartoon 3D style has a set of ready-made objects, always included: hands with fingers, carved frames, windows that really open in the wall, doors, columns, furniture, houses, sea with waves and foam, sky with clouds, beach, rocks, pier, boats, seagulls, mountains, hills, meadows, flowers, fallen logs, and palms, firs, trees and bushes with every single leaf. Characters have weight: they take real steps, their whole body reacts to what they feel, and they can hold, carry, push, jump and fall. They have nine skin tones and can wear 34 costumes, such as a knight's armour, a Roman legionary, a Babylonian, a pharaoh, a samurai, a pirate or an astronaut, with swords and shields in their hands. There are also about 160 common objects from different periods, from cave paintings to drones, with tools and industrial materials such as steel, rust and concrete: horses, dogs and cats that walk, pigeons that walk, peck and fly, old and modern buildings, a full train, planks, poles and nails to build with, computers, phones, microchips, lab glassware, atoms, planets, swords, helmets, a tank, castles, temples, cars, a steam engine, ships, books, clocks; and effects such as fire, smoke, steam, explosions, rain, snow, fog and lightning. Claude uses them instead of building everything from simple shapes ("step 1" in the picture).

Sunset and indoor scenes have the richest light: long shadows, a lit edge around the characters and, when a window is in view, sunbeams with dust. The view changes every 1-2 seconds.

`/setup --hd-assets on` adds more ("step 2"):

| What | Where it comes from | When it is downloaded |
|---|---|---|
| 10 materials, 14 models, 4 lights | [Poly Haven](https://polyhaven.com), CC0 | once, 42 MB, after you confirm |
| real pictures: paintings, views, historical documents | [Wikimedia Commons](https://commons.wikimedia.org), public domain or CC0 only | for each video, at most 6, less than 1 MB each |

- It is off by default. `/setup --hd-assets off` turns it off again, and offers to delete the files.
- The source of every picture is written in `credits.md`, which is delivered with the video. Pictures with any other licence are refused.
- If something is missing or a site does not answer, the scene uses the plugin's objects or a drawing: the video is completed anyway.
- The render takes a little longer: 33 seconds per 7.5-second segment instead of 30.
- Characters stay flat paper cutouts: that is the style.

## Options

| Option | Commands | Meaning |
|---|---|---|
| `--format 9:16\|16:9\|both` | `/full-generation`, and without `both`: `/stickman-video`, `/cutout-video`, `/cartoon-3d` | vertical, horizontal or both |
| `--duration N` | `/full-generation`, `/stickman-video`, `/cutout-video`, `/cartoon-3d` | length in seconds |
| `--long-video` | `/full-generation` | horizontal video of about 9 minutes, or the `--duration` you give (at least 180): one style, scenes shared by three agents |
| `--lang it\|en\|es\|fr\|de\|pt` | `/full-generation`, `/setup`, `/script-short`, `/script-long`, `/audio-voice`, `/video-explainer`, `/stickman-video`, `/stickman-short`, `/cutout-video`, `/cartoon-3d` | video language, English if omitted; with `/setup` it becomes the default |
| `--question "..."` | `/full-generation`, `/script-short` | the video [answers an everyday question](#videos-from-an-everyday-question), checked on sources first |
| `--style` | `/full-generation`: [these values](#values-of---style-in-full-generation). `/stickman-video`: `whiteboard`, `cartoon`, `B1`-`B10`, `A1`-`A10` | who draws the scenes: [see each style](#see-each-style-before-choosing) |
| `--model opus\|sonnet` | `/full-generation`, `/cutout-video`, `/cartoon-3d` | one model for every agent; without it, see [the agents](#the-agents) |
| `--auto` | `/full-generation` | no questions; decisions are written in `log.md` |
| `--economy` | `/full-generation` | 2 scripts, 1 judge, 1 video: cheaper |
| `--resume` | `/full-generation` | continues an interrupted job |
| `--canva on\|off` | `/full-generation` (this video only), `/setup` (always) | use of Canva |
| `--edits on\|off` | `/setup` | turns `/edit-edits` on or off |
| `--hd-assets on\|off` | `/setup` | [more detail](#more-detail-in-cartoon-3d) in the cartoon 3D style; off by default |
| `--niche "..."`, `--reset` | `/setup` | [change niche, or start over](#changing-niche-or-starting-over) |
| `--google` | `/setup` | tests Google services and guides you through what is missing |
| `--template`, `--refresh`, `--check` | `/setup` | create the Google document to fill in; read it again; check without changing anything |
| `--part N`, `--choice A\|B` | `/stickman-short` | next episode, and the option the audience chose |
| `--days N`, `--video ID`, `--shorts` | `/channel-analytics` | period, one video, Shorts only |
| `--privacy`, `--publish-at` | `/channel-upload` | `private` (default), `unlisted` or `public`; scheduled date |

## Scheduling a video

`/full-generation` can start by itself at a time you choose, for example at night, with the **scheduled tasks of the Claude desktop app**. The other commands that make a video, such as `/cartoon-3d`, can be scheduled too, but some of them stop to ask for your approval of the script.

**What you need**
- The plugin [installed permanently](../README.md#4-installing-the-plugin) and `/setup` already done. A plugin loaded only for one session is not found by a scheduled task.
- The computer on and awake, with the app open. If the app is closed at that time, the task starts the next time you open it.
- A task that runs **on your computer**. Tasks in the cloud do not work: the video is made with the programs installed on your machine.

**How to do it**
1. Create a scheduled task in the app, or ask Claude for one in words: once, or repeated, such as every Monday at 3 a.m.
2. Choose the folder where you keep your videos, the model and the effort. The model of the session is the one that coordinates; `--model` sets the one of the agents.
3. As the prompt, write only the command:

   ```text
   /full-generation --style cartoon-3d --duration 45 --model sonnet --auto --economy
   ```

4. Start it once by hand with **Run now** and choose "always allow" for the permissions it asks for, including Google Sheets if you use the ideas sheet. Otherwise the scheduled run stops and waits for you.

**Good to know**
- `--auto` is essential: without it the command asks questions, and nobody is there to answer.
- Without a topic, it takes the first `to do` idea in your sheet, or finds one, skipping [the topics already used](#topics-already-used). For a weekly video you can fill the sheet in advance.
- Watch your usage limit: the [README](../README.md#measured-usage) has the measured figures. Several videos close together can use it up halfway through; `/full-generation --resume` continues from there.
- Nothing is published: the video waits for you in the deliveries folder. Watch it and listen to it before using it.
- `/setup`, `/channel-upload`, `/channel-replies`, `/edit-edits` and the two TikTok commands cannot be scheduled on purpose: they need you there.

How the app works is explained in [Claude's documentation](https://code.claude.com/docs/en/desktop-scheduled-tasks).

## The skills

43 in total: 42 commands and one internal skill.

**Everything and setup**

| Skill | What it does |
|---|---|
| `/full-generation` | the whole process, with several agents in parallel |
| `/setup` | installs the libraries, asks for niche, audience, voice and preferences |

**Ideas and script**

| Skill | What it does |
|---|---|
| `/ideas-find` | finds topics, backed by real YouTube data |
| `/ideas-save` | saves an idea in your Google sheet or updates its status; `--forget` makes used topics available again |
| `/ideas-council` | five advisers and a verdict on a hard decision |
| `/script-short` | script for a vertical video, with research and sources |
| `/script-long` | script for a horizontal video of several minutes |
| `/script-hooks` | writes and rates the opening seconds |
| `/script-judge` | compares 2 to 5 scripts with independent judges |
| `/script-refine` | improves the chosen script without changing its facts |

**Voice, video and editing**

| Skill | What it does |
|---|---|
| `/audio-voice` | voice, word timing and subtitles from a text |
| `/video-explainer` | a clip of up to about 20 seconds in one piece |
| `/video-segments` | a longer video, made of several segments |
| `/stickman-video` | explanation with stick figures |
| `/stickman-short` | "you decide" stories in episodes, with an A/B choice at the end |
| `/cutout-video` | story with flat cutout characters, tags, stamps and speech bubbles |
| `/cartoon-3d` | true story with paper characters in a 3D miniature |
| `/canva-visuals` | images made with Canva, only if it is on |
| `video-scene-code` | internal: rules for writing scene code ([ponytail](https://github.com/DietrichGebert/ponytail), `lite` level) |
| `/edit-join` | joins the segments with voice, music and effects, then checks the result |
| `/edit-ffmpeg` | cuts, converts, compresses, extracts audio, on any file |
| `/edit-handoff` | separate pieces to finish by hand in Edits, CapCut and others |
| `/edit-edits` | touch-ups inside Edits for Mac; off by default |
| `/video-judge` | checks a finished video or compares two |

**Thumbnail, SEO and delivery**

| Skill | What it does |
|---|---|
| `/thumb-prompt` | English prompt and thumbnail text to paste into any image generator, plus a frame of the video as reference. You create the image |
| `/thumb-canva` | editable thumbnail in Canva, only if it is on |
| `/seo-package` | title, description, chapters, tags, social captions |
| `/seo-keywords` | keywords and the videos already using them |
| `/deliver` | gathers the finished files in a dated folder, then deletes the intermediate ones |

**Channel and social**

| Skill | What it does |
|---|---|
| `/channel-audit` | state of a channel and what to fix first |
| `/channel-strategy` | positioning, content pillars, growth plan |
| `/channel-calendar` | publishing calendar for the coming weeks |
| `/channel-competitor` | compares competitors and finds gaps |
| `/channel-monetize` | income sources suited to size and niche |
| `/channel-repurpose` | turns a finished video into other content |
| `/channel-retention` | where viewers leave a published video, on which sentence and scene, and what to try next; keeps lessons that the next scripts read; needs Google access |
| `/channel-analytics` | your private YouTube statistics; needs Google access |
| `/channel-upload` | uploads to YouTube, only after you confirm; needs Google access |
| `/channel-replies` | drafts replies to comments and sends them one by one after you confirm; needs Google access |
| `/social-captions` | captions for TikTok, Reels, Shorts, LinkedIn |
| `/social-linkedin` | a full LinkedIn post |
| `/social-tiktok-trends`, `/social-tiktok-analytics` | TikTok data; off until you save an Apify key, which may cost money |

## The agents

`/full-generation` starts them; `/stickman-video`, `/cutout-video` and `/cartoon-3d` use only `stickman-builder`. You never call them yourself.

| Agent | Job | Model without `--model` |
|---|---|---|
| `script-writer` | one script from one angle | Opus |
| `giudice-script` | scores anonymous scripts | Opus |
| `video-builder` | a complete video in one style, or one part of a long video | Opus |
| `stickman-builder` | a complete stickman, cutout or cartoon 3D video | Opus |
| `giudice-video` | scores the videos, without having made them | Opus |
| `thumb-maker`, `seo-writer` | thumbnail text; SEO text | Sonnet |

## Combining the steps

- **Change one scene**: ask to change it, naming the folder. `/video-segments` renders only that segment, then `/edit-join` rebuilds the video.
- **Finish an episode of `/stickman-short`**: its folder is like any other, so `/video-judge`, `/thumb-prompt`, `/seo-package`, `/edit-handoff` and `/deliver` work on it.
- **Finish by hand**: `/edit-handoff` gives you segments, voice, music and effects as separate files.
- **Use your own script**: put it in a folder as `script.txt`, then `/audio-voice` and `/video-segments`.
- **Use your own music**: name the file in the `musica` field of `style.json`.

There is no command that mixes two engines in one video, for example a cartoon scene inside a 3D explanation.

## Where things are

In the plugin:

| Folder | Content |
|---|---|
| `skills/` | one folder per skill, with its instructions in `SKILL.md` |
| `agents/` | the agents' instructions |
| `scripts/` | the programs that do the measurable work; `scripts/vs` starts them |
| `modelli/` | bases for the scenes, setup document |
| `vendor/` | unmodified copies of other projects; sources and versions in `vendor/sources.txt` |
| `docs/` | this guide and the Google one |
| `tests/` | automatic tests |

On your computer:

| Place | Content |
|---|---|
| `video-projects/DATE-TOPIC/`, in the folder where you started Claude Code | work in progress: `script.txt`, `voice/`, `video-2d/`, `video-3d/`, `state.json` (phases), `log.md` (decisions) |
| `~/Movies/video-studio/deliveries/DATE/` on a Mac, `~/Videos/...` on Linux | finished videos |
| `~/.claude/plugins/data/video-studio-.../` | `profile.md` with your preferences, libraries, generated music |

Inside a video folder: `segments.json` holds segments and sound effects, `style.json` format, engine, language and music, `scene/` the drawings, `previews/` the sheets of frames, `segments/` the rendered pieces.

Up to version 0.8 folders and files had Italian names (`lavori/`, `consegne/`, `copertina-prompt.txt`...). If they already exist, the plugin keeps using them, so older videos can still be corrected.

### Disk space

Libraries are installed once and reused. Each video keeps its own work folder: about 120 MB for 30 seconds and 530 MB for 3 minutes after delivery.

When `/deliver` has copied the finished files and checked them, it deletes the intermediate ones, between half and two thirds of the space:

| Deleted | Kept |
|---|---|
| separate soundtrack pieces (`mix/`) | voice and word timing, also used by `/channel-retention` |
| parts of a long video already joined (`part-N/`) | scenes, rendered segments, finished video |
| voices recorded only to measure the scripts | scripts, sources, judges' scores |

You can still correct a scene or use `/edit-handoff` afterwards: `/edit-join` rebuilds the soundtrack in a couple of minutes. The plugin never deletes delivered videos. If you no longer need a work folder in `video-projects/`, you can delete it yourself; you will not be able to correct that video any more.

## Where it comes from

| Part | Project |
|---|---|
| Scenes and styles | [explainer-video](https://github.com/doorlessai/explainer-video) |
| Stick figures | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts), [stickman-video-director](https://github.com/doorlessai/stickman-video-director) |
| Cutout and cartoon 3D | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill): `growkaz-cutout-tales` by Grow With Kaz, `cartoon-3d-short` by Mr omi and Fahni |
| Notes on 3D shapes, materials, textures and lights | [threejs-skills](https://github.com/cloudai-x/threejs-skills), 4 chapters |
| Extra cartoon 3D detail, if turned on | [Poly Haven](https://polyhaven.com), [Wikimedia Commons](https://commons.wikimedia.org) |
| Channel, short scripts, SEO | [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) |
| Hooks and music | [video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| Long scripts and refining | [writers-room](https://github.com/tejalogs/writers-room) |
| Video measurements and sound | [vargHQ/skills](https://github.com/vargHQ/skills) |
| Search, upload, social | [claude-skills](https://github.com/tylerprogramming/claude-skills) |
| Operations on files | [claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) |
| Council | [llm-council-skill](https://github.com/tenfoldmarc/llm-council-skill) |
| Scene code | [ponytail](https://github.com/DietrichGebert/ponytail) |

## Limits to know

- Nothing is published or sent without your explicit yes.
- One narrator per video: characters do not have their own voices.
- Claude cannot hear the audio: listen to every video before publishing it.
- What the plugin creates is in English (folders, files, field names); the scripts' messages and the skills' instructions are in Italian.
- What has not been tested is listed in the [README](../README.md#what-has-not-been-tested).

---

# video-studio: come funziona

[English](#video-studio-how-it-works) · **Italiano**

Com'è organizzato il plugin, cosa fa ogni skill e quali opzioni accetta. Per installarlo leggi il [README](../README.it.md). Per collegare i servizi Google leggi [google.md](google.md#collegare-i-servizi-google).

## Cosa fa

Gli dai un argomento e ti restituisce un video animato finito, con voce, sottotitoli, musica, testo per la copertina e testi SEO. Tutto è disegnato in codice e renderizzato sul tuo computer. Da solo non pubblica mai nulla.

Si usa in due modi:

- **Un comando**: `/full-generation` fa tutto il processo.
- **Un passo alla volta**: ogni passo è anche un comando a sé, e lavora sulla cartella lasciata da quello prima.

## Il processo

```mermaid
flowchart LR
  A[Argomento] --> B[Script<br>e giudice]
  B --> C[Voce e tempi<br>delle parole]
  C --> D[Segmenti<br>da 10-20 s]
  D --> E[Scene:<br>prova, render]
  E --> F[Unione: voce,<br>musica, effetti]
  F --> G[Giudice video]
  G --> H[Copertina<br>e SEO]
  H --> I[Consegna]
```

| Fase | Cosa succede | Comandi per il singolo passo |
|---|---|---|
| Argomento | preso dal comando, dal foglio idee o da una ricerca | `/ideas-find` |
| Script | una promessa fissata all'inizio, 3 script che la mantengono per strade diverse, con le fonti; i giudici ne scelgono uno, che viene rifinito ([come](#come-si-giudica-uno-script)) | `/script-short`, `/script-long`, `/script-judge`, `/script-refine` |
| Voce | un file audio e il tempo esatto di ogni parola | `/audio-voice` |
| Video | l'audio si taglia nelle pause; ogni segmento viene disegnato, controllato su un foglio di fotogrammi e poi renderizzato. Due versioni in stili diversi | `/video-segments`, `/edit-join` |
| Giudizio | misure automatiche e un giudice che non ha fatto il video | `/video-judge` |
| Copertina e SEO | testo per un generatore di immagini, titolo, descrizione, tag, didascalie | `/thumb-prompt`, `/seo-package` |
| Consegna | tutto in una cartella con la data, e su Google Drive se è collegato | `/deliver` |

Se si interrompe, `/full-generation --resume` riparte dall'ultima fase completata.

### Come si giudica uno script

Le regole valgono per ogni argomento: curiosità, tutorial, storie, opinioni, confronti.

- **La promessa.** Prima di scrivere, una frase dice cosa farà fermare chi scorre. Ogni script si apre con quella e alla fine le risponde.
- **L'apertura** dipende da ciò che il video fa: un fatto già sorprendente si dice subito; un "perché" parte dalla domanda e da un pezzo di risposta inatteso; un tutorial dal risultato o dall'errore; una storia vera dal momento in cui tutto cambia.
- **La prova dei 3 secondi.** Sentendo solo i primi 3 secondi: si capisce il soggetto? Resta una domanda aperta? Comincia senza date, luoghi o saluti? Lo script risponde davvero? Basta un "no" e l'apertura si riscrive, qualunque sia il punteggio.

| Voce | Punti |
|---|---|
| Apertura | 25 |
| Attenzione fino alla fine | 20 |
| Promessa mantenuta | 15 |
| Chiarezza | 15 |
| Accuratezza | 10 |
| Si può disegnare | 10 |
| Originalità | 5 |

### Video da una domanda di tutti i giorni

```text
/full-generation --question "Perché la soda si sgasa anche da chiusa?" --lang it
/script-short --question "Perché il caricatore scalda senza telefono?" --lang it
```

Con `--question` il video risponde a una cosa che ci si chiede in casa. Senza, non cambia nulla. **La domanda si può non scrivere** (`--question` da solo, uguale nei due comandi). Il plugin fa al massimo 3 ricerche tra le domande che la gente si pone nella tua nicchia (Quora, rubriche con le domande dei lettori, web) e sceglie la più interessante: qualcosa che si vede o si fa spesso e di cui si ha voglia di parlare, oppure qualcosa di poco noto ("Hai mai sentito parlare di...?"). Le domande personali o per adulti si scartano. Solo se non resta nulla ne inventa una sulla tua nicchia. Ti dice da dove viene la domanda e la segna come usata (anche nel tuo foglio delle idee, come `in progress`). Prima vengono le tue domande `to do` del foglio. YouTube non si usa per trovare domande, e Reddit non permette la ricerca. **Prima si verifica la domanda**, su fonti serie, e la risposta decide lo script:

| Cosa si scopre | Come va lo script |
|---|---|
| succede davvero ed è normale | domanda, un primo pezzo di risposta inatteso, una breve storia che porta alla causa, consiglio |
| è il segnale di un guasto o di un pericolo | domanda, "non dovrebbe succedere", la causa, cosa fare subito, come evitarlo |
| è un falso mito | domanda, "no", "se fosse vero..." raccontato con una storia, cosa succede davvero, cosa fare |
| le fonti non bastano | nessuno script: te lo dice e chiede un'altra domanda |

Il consiglio è sempre il più prudente, soprattutto con la chimica: niente aprire, riparare, mescolare o provare a casa. Il plugin può comunque sbagliare: leggi lo script e il suo `sources.md` prima di creare il video. `/script-short` è il modo economico per vederlo prima. Non vale con `--long-video`.

### Video lunghi

Con `--long-video` script e voce restano in un pezzo solo. Un agente disegna una scena campione e i disegni comuni a tutto il video; senza `--auto` la approvi prima della parte costosa. Poi tre agenti disegnano una parte ciascuno e il plugin unisce tutto con una sola colonna sonora.

### Argomenti già usati

Per non fare due volte lo stesso video, il plugin ricorda gli argomenti in due posti:

| Memoria | Dove | Chi la compila |
|---|---|---|
| locale | `topics.json`, nella cartella dati del plugin su quel computer | ogni comando che finisce un video, da solo |
| condivisa | il tuo foglio delle idee su Google Sheets, uguale su tutti i tuoi computer | gli stessi comandi, se il foglio è nel profilo e il connettore funziona |

Per rendere di nuovo disponibile un argomento: `/ideas-save --forget "pigeons"` per uno, `/ideas-save --forget all` per tutti. I video restano dove sono.

`/ideas-find` e `/full-generation` le leggono entrambe. Senza Google, o se non risponde, basta quella locale. Per creare il foglio usa `/setup --google` o `/ideas-save`; com'è fatto lo trovi in [google.md](google.md#preparare-il-foglio-delle-idee).

### Cambiare nicchia o ripartire da zero

| Comando | Cosa cambia | Cosa resta |
|---|---|---|
| `/setup --niche "cucina"` | nicchia e pubblico; chiede se tono, obiettivo e argomenti da evitare vanno ancora bene | lingua, voce, formato, argomenti già usati |
| `/setup --reset` | svuota profilo, argomenti già usati e lezioni del canale; scollega documento, foglio delle idee e YouTube; poi rifà le domande | video, i tuoi file Google, il tuo canale YouTube, voci, musica e librerie scaricate |

- **Idee vecchie:** se usi il foglio, `--niche` elenca quelle `to do` che non c'entrano più e chiede se metterle `on hold`. Altrimenti `/full-generation` le sceglierebbe per prime.
- **Documento Google:** se lo usi, scrivi anche lì la nuova nicchia, o il prossimo `/setup --refresh` riproporrà la vecchia.
- **Prima di un reset** vedi cosa viene tolto e confermi. Profilo, argomenti e bozze di risposta restano in `reset-backup`, nella cartella dati del plugin; l'accesso a YouTube no, e si rifà con `/setup --google`.
- Il plugin gestisce un canale alla volta.

## Chi disegna le scene

| Motore | Aspetto | Come si sceglie |
|---|---|---|
| explainer-video (predefinito) | oltre 100 stili 2D e 3D | niente da aggiungere |
| `whiteboard` | omini disegnati a mano, un tratto alla volta | `--style whiteboard`, oppure `/stickman-video` |
| `cartoon` | omini piatti a colori che camminano e tengono oggetti | `--style stickman-cartoon`, oppure `/stickman-video --style cartoon` |
| `cutout` | personaggi piatti ritagliati, etichette, timbri, fumetti | `--style cutout`, oppure `/cutout-video` |
| `cartoon-3d` | personaggi di carta in un modellino 3D | `--style cartoon-3d`, oppure `/cartoon-3d` |

Cambia solo il disegno: script, voce, musica, effetti, giudice e consegna sono gli stessi per tutti. Ogni cartella usa un solo motore. `/full-generation` li usa tutti. I comandi singoli si fermano al video finito: giudice, copertina, SEO e consegna si aggiungono con i comandi separati.

### I valori di `--style` in `/full-generation`

Con un valore ottieni un video solo in quello stile, con giudice, copertina, SEO e consegna. Senza, due video (uno 2D e uno 3D) e vince il migliore.

| Valore | Aspetto | Si scarica la prima volta |
|---|---|---|
| `cartoon-3d` | personaggi di carta in un modellino 3D | circa 370 MB |
| `stickman-cartoon` | omini piatti a colori che camminano e tengono oggetti | circa 310 MB |
| `whiteboard` | omini disegnati a mano, un tratto alla volta | niente |
| `cutout` | personaggi piatti ritagliati, etichette, timbri, fumetti; racconto in seconda persona o con un protagonista | meno di 1 MB, serve `cairo` |
| `B3` | figure bianche luminose su un vecchio televisore scuro | circa 800 MB, dopo la tua conferma |
| `B7` | pixel art, come un piccolo videogioco | circa 800 MB, dopo la tua conferma |
| un nome del catalogo | uno dei 132 nell'[elenco completo](#elenco-completo-degli-stili), ad esempio quelli sotto | niente |

| Nome del catalogo | Adatto a |
|---|---|
| `kurzgesagt-cosmos` | scienza e spazio |
| `nasa-cosmos-sim` | pianeti, orbite, missioni |
| `branch-hardware-3d` | cosa c'è dentro un apparecchio |
| `lesics-engineering-3d` | come funziona una macchina |
| `amerra-medical-3d` | il corpo umano |
| `infographics-flat-motion` | curiosità veloci e numeri |
| `clean-vector-explainer` | spiegazioni pulite di ogni tipo |
| `vox-halftone` | attualità e inchieste |
| `lemmino-noir-dossier` | misteri |
| `fern-3d-crime-room` | delitti ricostruiti in 3D |
| `oversimplified-history-stage` | storia in chiave comica |
| `teded-editorial-cutout` | illustrazione animata, stile TED-Ed |
| `cgpgrey-stick-logic` | idee e ragionamenti con gli omini |

`B1`, `B2`, `B4`-`B6`, `B8`, `B10` e `A1`-`A10` qui non valgono: chiedono immagini o video da servizi esterni, o non danno un video finito con la voce. Si usano con `/stickman-video`.

### Elenco completo degli stili

Tutti i 132 nomi sono nel **[catalogo degli stili](../vendor/explainer-video/skills/explainer-video/references/style-catalog.md)**, in 8 raccolte. Il valore per `--style` è il nome nella colonna `Slug`; cliccandolo si apre la scheda dello stile. Il catalogo dice anche a cosa è adatto ogni stile e quale canale YouTube ricorda. Viene dal progetto originale, quindi è in inglese (con titoli anche in cinese) e non ha immagini: per quelle usa la galleria in [gli stili predefiniti](#gli-stili-predefiniti).

## Guardare ogni stile prima di scegliere

Ogni aspetto viene da un progetto pubblico con immagini di esempio. I link aprono la versione copiata in questo plugin. Le scene le disegna il plugin, quindi aspettati lo stesso stile, non un video identico.

| Comando | Skill originale | Guardalo |
|---|---|---|
| `/full-generation`, `/video-segments`, `/video-explainer`, senza indicare uno stile | [explainer-video](https://github.com/doorlessai/explainer-video) | [galleria con esempi animati](https://doorlessai.github.io/explainer-video/), vedi [gli stili predefiniti](#gli-stili-predefiniti) |
| `/full-generation --style whiteboard`<br>`/stickman-video` | [stickman-video-director](https://github.com/doorlessai/stickman-video-director), stile B9 | [B9 · Whiteboard Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b9-bridge.gif) |
| `/full-generation --style stickman-cartoon`<br>`/stickman-video --style cartoon`<br>`/stickman-short` | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts) | [Last Train](https://github.com/SyedBahjat/claude-stickman-shorts/blob/2fb64aa5c3e8a1df59a7cdd1651126cdc9cc2d9e/assets/lasttrain-p1.gif), [FreshCo](https://github.com/SyedBahjat/claude-stickman-shorts/blob/2fb64aa5c3e8a1df59a7cdd1651126cdc9cc2d9e/assets/freshco-p1.gif); [fatto con il plugin](examples/lost-en.mp4) |
| `/stickman-video --style B1`...`B10`, `A1`...`A10` | [stickman-video-director](https://github.com/doorlessai/stickman-video-director) | [gli altri stili stickman](#gli-altri-stili-stickman); in `/full-generation` anche `B3` e `B7` |
| `/full-generation --style cutout`<br>`/cutout-video` | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill), `growkaz-cutout-tales` | [esempio](https://github.com/playlikemen/roblox-reels-skill/blob/fd5397d9f4dd28640caabd70c4ccf7bcf8c03047/docs/skills/growkaz-cutout-tales.gif) |
| `/full-generation --style cartoon-3d`<br>`/cartoon-3d` | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill), `cartoon-3d-short` | [esempio](https://github.com/playlikemen/roblox-reels-skill/blob/fd5397d9f4dd28640caabd70c4ccf7bcf8c03047/docs/skills/cartoon-3d-short.gif); [fatto con il plugin](examples/solar-storm-en.mp4) |

### Gli stili predefiniti

Sono 132, in 8 raccolte. Senza indicazioni sceglie il plugin: `/full-generation` fa una versione 2D e una 3D. In `/full-generation` questi nomi valgono con `--style`; negli altri comandi scrivi il nome nella richiesta, ad esempio `/video-segments CARTELLA, nello stile kurzgesagt-cosmos`. A video fatto, lo stile usato è in `style.json`.

I nomi delle raccolte aprono la galleria, quelli degli stili un'immagine. La galleria è del progetto originale e può mostrare anche stili più recenti che il plugin non ha.

| Raccolta | Stili | Esempi, e il canale YouTube che ricordano |
|---|---|---|
| [Prodotti e lanci](https://doorlessai.github.io/explainer-video/#01-product-launch) | 10 | [`macbook-3d-showcase`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/macbook-3d-showcase.webp), [`bento-keynote`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/bento-keynote.webp), [`github-3d-skyline`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/github-3d-skyline.webp) |
| [Short virali](https://doorlessai.github.io/explainer-video/#02-viral-shorts) | 11 | [`infographics-flat-motion`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/infographics-flat-motion.webp) (The Infographics Show), [`casually-minimal-doodle`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/casually-minimal-doodle.webp) (Casually Explained), [`quiz-countdown-hook`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/quiz-countdown-hook.webp) |
| [IA e tecnologia](https://doorlessai.github.io/explainer-video/#03-ai-tech) | 18 | [`llm-transformer-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/llm-transformer-3d.webp) (3Blue1Brown), [`branch-hardware-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/branch-hardware-3d.webp) (Branch Education), [`intuitive-3d-physics`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/intuitive-3d-physics.webp) (Eugene Khutoryansky) |
| [Inchieste e crimini](https://doorlessai.github.io/explainer-video/#04-documentary) | 14 | [`vox-halftone`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/vox-halftone.webp) (Vox), [`lemmino-noir-dossier`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/lemmino-noir-dossier.webp) (LEMMiNO), [`fern-3d-crime-room`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/fern-3d-crime-room.webp) (fern) |
| [Denaro, storia e mappe](https://doorlessai.github.io/explainer-video/#05-finance-maps) | 31 | [`oversimplified-history-stage`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/oversimplified-history-stage.webp) (OverSimplified), [`geopolitics-chokepoint`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/geopolitics-chokepoint.webp) (Johnny Harris), [`empire-territory-timelapse`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/empire-territory-timelapse.webp) (RealLifeLore) |
| [Scienza e mondi 3D](https://doorlessai.github.io/explainer-video/#06-science-3d) | 33 | [`kurzgesagt-cosmos`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/kurzgesagt-cosmos.webp) (Kurzgesagt), [`clean-vector-explainer`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/clean-vector-explainer.webp) (Simply Animated Visuals), [`amerra-medical-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/amerra-medical-3d.webp) (Amerra), [`organ-physiology-anim`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/organ-physiology-anim.webp) (AniMedical), [`nasa-cosmos-sim`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/nasa-cosmos-sim.webp) (NASA Goddard), [`lesics-engineering-3d`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/lesics-engineering-3d.webp) (Lesics) |
| [Mente e libri](https://doorlessai.github.io/explainer-video/#07-courses-books) | 9 | [`cgpgrey-stick-logic`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/cgpgrey-stick-logic.webp) (CGP Grey), [`desktop-stickman-studio`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/desktop-stickman-studio.webp) (Alan Becker), [`schooloflife-vintage-collage`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/schooloflife-vintage-collage.webp) (The School of Life) |
| [Cinema e grafica](https://doorlessai.github.io/explainer-video/#08-creative-brand) | 6 | [`teded-editorial-cutout`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/teded-editorial-cutout.webp) (TED-Ed), [`sports-telestrator`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/sports-telestrator.webp) (Tifo), [`swiss-kinetic`](https://github.com/doorlessai/explainer-video/blob/54f8e68ff3c52dd3625be3bac966ed9ecfcc5336/docs/cards/swiss-kinetic.webp) |

### Gli altri stili stickman

Per `/stickman-video --style CODICE`. La prima volta, tranne che per `B9`, chiede conferma prima di scaricare circa 800 MB.

| Codice | Aspetto | Cosa serve |
|---|---|---|
| `B1` | [Minimal Line Art](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b1-minimal-handdrawn.gif): linee nere su carta quasi bianca, pochi oggetti a colori | immagini di un generatore IA, di solito a pagamento |
| `B2` | [Colorful Hand-Drawn](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b2-colorful-sleep.gif): inchiostro sottile, colori tenui, carta calda | immagini di un generatore IA, di solito a pagamento |
| `B3` | [Retro TV](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b3-tv-night-signal.gif): figure bianche luminose su un vecchio televisore scuro | nient'altro, gratis |
| `B4` | [Survival Thriller](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b4-dispatch.gif): penombra, guanti bianchi, tensione | immagini di un generatore IA, di solito a pagamento |
| `B5` | [Avatar Explainer](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b5-character-explainer.gif): un presentatore nell'angolo, gli omini recitano l'idea | immagini di un generatore IA, di solito a pagamento |
| `B6` | [Meme Story Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b6-dynamic-meme-dandelion-16x9.gif): facce da meme esagerate, sfondi a più livelli | immagini di un generatore IA, di solito a pagamento |
| `B7` | [Pixel Theater](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b7-pixel-theater.gif): pixel art, come un piccolo videogioco | nient'altro, gratis |
| `B8` | [Greek Mythology](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b8-midas-approved-r3-v1.gif): templi dipinti, luce dorata | immagini di un generatore IA, di solito a pagamento |
| `B9` | [Whiteboard Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b9-bridge.gif): disegno un tratto alla volta su bianco | nient'altro, gratis: è `whiteboard` |
| `B10` | [Slice of Life](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/b10-dark-night-16x9-v5.gif): figure bianche tonde senza volto, notte o stanze calde | disegni tuoi; senza voce |

Gli stili `A` non creano il video: scrivono i prompt per un generatore video esterno, spesso a pagamento.

| Codice | Aspetto |
|---|---|
| `A1` | [Classic Black & White](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/light-theme-demo.gif): nero su bianco, o bianco su nero |
| `A2` | [Modern Pop](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-2a-demo.gif): berretto rosso e maglia gialla, tecnologia o città |
| `A3` | [Prehistoric Cave](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-3-demo.gif): uomini delle caverne, tratto grezzo, umorismo nero |
| `A4` | [Cozy Storytelling](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-4-cozy-station.gif): luoghi di ogni giorno, luce delicata |
| `A5` | [Historical Cartoon](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-5-japan.gif): costumi ed edifici d'epoca, contorni marcati |
| `A6` | [Amber Noir](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-6-amber-noir-mcp.gif): cappuccio arancione, luce dorata, ombre profonde |
| `A7` | [Rubber Hose Animation](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-7-rubber-hose.gif): cartone d'epoca, movimenti elastici |
| `A8` | [Studio Ghibli](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-8-graphic-novel-2.gif): paesaggi dipinti a mano, cielo e mare |
| `A9` | [Voxel Sandbox](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/style-9-voxel-sandbox-2.gif): un mondo fatto di cubi |
| `A10` | [Paper Stop Motion](https://github.com/doorlessai/stickman-video-director/blob/cfe229e4ef6dd36febd540c9af40808a14124ed4/assets/readme/previews/a10-paper-stop-motion-rain-cloud.gif): strati di carta ritagliata, mossi a scatti |

### Più dettaglio nel cartoon 3D

![Due scene in cartoon 3D: prima, con gli oggetti del plugin, con le risorse HD](examples/cartoon-3d-hd.jpg)

Lo stile cartoon 3D ha una serie di oggetti pronti, sempre inclusi: mani con le dita, cornici scolpite, finestre che si aprono davvero nel muro, porte, colonne, mobili, case, mare con onde e schiuma, cielo con nuvole, spiaggia, scogli, molo, barche, gabbiani, montagne, colline, prati, fiori, tronchi, e palme, abeti, alberi e cespugli con le foglie una per una. I personaggi hanno un peso: fanno passi veri, tutto il corpo reagisce a ciò che provano, e possono tenere, portare, spingere, saltare e cadere. Hanno nove carnagioni e possono indossare 34 costumi, come l'armatura di un cavaliere, il legionario, il babilonese, il faraone, il samurai, il pirata o l'astronauta, con spade e scudi in mano. Ci sono poi circa 160 oggetti comuni di epoche diverse, dalle pitture rupestri ai droni, con attrezzi e materiali industriali come acciaio, ruggine e cemento: cavalli, cani e gatti che camminano, piccioni che camminano, beccano e volano, palazzi antichi e moderni, un treno completo, assi, pali e chiodi per costruire, computer, telefoni, microchip, vetreria da laboratorio, atomi, pianeti, spade, elmi, un carro armato, castelli, templi, automobili, una locomotiva, navi, libri, orologi; ed effetti come fuoco, fumo, vapore, esplosioni, pioggia, neve, nebbia e fulmini. Claude usa questi invece di costruire tutto con forme semplici ("step 1" nell'immagine).

Le scene al tramonto e negli interni hanno la luce più curata: ombre lunghe, un bordo illuminato attorno ai personaggi e, quando si vede una finestra, i raggi di sole con il pulviscolo. L'inquadratura cambia ogni 1-2 secondi.

`/setup --hd-assets on` ne aggiunge altri ("step 2"):

| Cosa | Da dove viene | Quando si scarica |
|---|---|---|
| 10 materiali, 14 modelli, 4 luci | [Poly Haven](https://polyhaven.com), CC0 | una volta, 42 MB, dopo la tua conferma |
| immagini vere: quadri, vedute, documenti storici | [Wikimedia Commons](https://commons.wikimedia.org), solo pubblico dominio o CC0 | per ogni video, al massimo 6, meno di 1 MB l'una |

- È spento di norma. `/setup --hd-assets off` lo spegne di nuovo e propone di eliminare i file.
- La fonte di ogni immagine è scritta in `credits.md`, consegnato insieme al video. Le immagini con altre licenze vengono rifiutate.
- Se manca qualcosa o un sito non risponde, la scena usa gli oggetti del plugin o un disegno: il video si completa lo stesso.
- Il render dura poco di più: 33 secondi per ogni segmento da 7,5 secondi, invece di 30.
- I personaggi restano sagome di carta piatta: è lo stile.

## Opzioni

| Opzione | Comandi | Significato |
|---|---|---|
| `--format 9:16\|16:9\|both` | `/full-generation`, e senza `both`: `/stickman-video`, `/cutout-video`, `/cartoon-3d` | verticale, orizzontale o entrambi |
| `--duration N` | `/full-generation`, `/stickman-video`, `/cutout-video`, `/cartoon-3d` | durata in secondi |
| `--long-video` | `/full-generation` | video orizzontale di circa 9 minuti, o della `--duration` indicata (almeno 180): un solo stile, scene divise tra tre agenti |
| `--lang it\|en\|es\|fr\|de\|pt` | `/full-generation`, `/setup`, `/script-short`, `/script-long`, `/audio-voice`, `/video-explainer`, `/stickman-video`, `/stickman-short`, `/cutout-video`, `/cartoon-3d` | lingua del video, inglese se manca; con `/setup` diventa quella predefinita |
| `--question "..."` | `/full-generation`, `/script-short` | il video [risponde a una domanda di tutti i giorni](#video-da-una-domanda-di-tutti-i-giorni), prima verificata sulle fonti |
| `--style` | `/full-generation`: [questi valori](#i-valori-di---style-in-full-generation). `/stickman-video`: `whiteboard`, `cartoon`, `B1`-`B10`, `A1`-`A10` | chi disegna le scene: [guarda ogni stile](#guardare-ogni-stile-prima-di-scegliere) |
| `--model opus\|sonnet` | `/full-generation`, `/cutout-video`, `/cartoon-3d` | un solo modello per tutti gli agenti; senza, vedi [gli agenti](#gli-agenti) |
| `--auto` | `/full-generation` | nessuna domanda; le scelte finiscono in `log.md` |
| `--economy` | `/full-generation` | 2 script, 1 giudice, 1 video: costa meno |
| `--resume` | `/full-generation` | riprende un lavoro interrotto |
| `--canva on\|off` | `/full-generation` (solo questo video), `/setup` (sempre) | uso di Canva |
| `--edits on\|off` | `/setup` | accende o spegne `/edit-edits` |
| `--hd-assets on\|off` | `/setup` | [più dettaglio](#più-dettaglio-nel-cartoon-3d) nello stile cartoon 3D; spento di norma |
| `--niche "..."`, `--reset` | `/setup` | [cambia nicchia, o riparte da zero](#cambiare-nicchia-o-ripartire-da-zero) |
| `--google` | `/setup` | prova i servizi Google e ti guida su ciò che manca |
| `--template`, `--refresh`, `--check` | `/setup` | crea il documento Google da compilare; lo rilegge; controlla senza modificare nulla |
| `--part N`, `--choice A\|B` | `/stickman-short` | puntata successiva, e la scelta votata dal pubblico |
| `--days N`, `--video ID`, `--shorts` | `/channel-analytics` | periodo, un solo video, solo gli Shorts |
| `--privacy`, `--publish-at` | `/channel-upload` | `private` (predefinito), `unlisted` o `public`; data programmata |

## Programmare un video

`/full-generation` può partire da solo all'ora che scegli, ad esempio di notte, con le **attività programmate dell'app desktop di Claude**. Si possono programmare anche gli altri comandi che creano un video, come `/cartoon-3d`, ma alcuni si fermano per farti approvare lo script.

**Cosa serve**
- Il plugin [installato in modo fisso](../README.it.md#4-installare-il-plugin) e `/setup` già fatto. Un plugin caricato solo per una sessione non viene trovato da un'attività programmata.
- Il computer acceso e sveglio, con l'app aperta. Se a quell'ora l'app è chiusa, l'attività parte la prossima volta che la apri.
- Un'attività che gira **sul tuo computer**. Quelle nel cloud non vanno bene: il video si crea con i programmi installati sulla tua macchina.

**Come si fa**
1. Crea un'attività programmata nell'app, oppure chiedila a Claude a parole: una volta sola o a ripetizione, ad esempio ogni lunedì alle 3 di notte.
2. Scegli la cartella in cui tieni i video, il modello e lo sforzo. Il modello della sessione è quello che coordina; `--model` decide quello degli agenti.
3. Come prompt scrivi solo il comando:

   ```text
   /full-generation --style cartoon-3d --duration 45 --model sonnet --auto --economy
   ```

4. Avviala una volta a mano con **Run now** e scegli "consenti sempre" per i permessi che chiede, Google Sheets compreso se usi il foglio delle idee. Altrimenti l'attività programmata si ferma ad aspettarti.

**Buono a sapersi**
- `--auto` è indispensabile: senza, il comando fa domande e nessuno può rispondere.
- Senza argomento prende la prima idea `to do` del foglio, oppure ne trova una, saltando [gli argomenti già usati](#argomenti-già-usati). Per un video a settimana puoi riempire il foglio in anticipo.
- Tieni d'occhio il limite di utilizzo: i consumi misurati sono nel [README](../README.it.md#consumi-misurati). Più video ravvicinati possono esaurirlo a metà lavoro; `/full-generation --resume` riprende da lì.
- Non pubblica nulla: il video ti aspetta nella cartella delle consegne. Guardalo e ascoltalo prima di usarlo.
- `/setup`, `/channel-upload`, `/channel-replies`, `/edit-edits` e i due comandi per TikTok non si possono programmare, di proposito: serve la tua presenza.

Il funzionamento dell'app è spiegato nella [documentazione di Claude](https://code.claude.com/docs/en/desktop-scheduled-tasks).

## Le skill

In tutto 43: 42 comandi e una skill interna.

**Tutto insieme e configurazione**

| Skill | Cosa fa |
|---|---|
| `/full-generation` | tutto il processo, con più agenti in parallelo |
| `/setup` | installa le librerie, chiede nicchia, pubblico, voce e preferenze |

**Idee e script**

| Skill | Cosa fa |
|---|---|
| `/ideas-find` | trova argomenti, con dati reali di YouTube |
| `/ideas-save` | salva un'idea nel tuo foglio Google o ne aggiorna lo stato; con `--forget` libera gli argomenti già usati |
| `/ideas-council` | cinque consiglieri e un verdetto su una decisione difficile |
| `/script-short` | script per un video verticale, con ricerca e fonti |
| `/script-long` | script per un video orizzontale di più minuti |
| `/script-hooks` | scrive e valuta i primi secondi |
| `/script-judge` | confronta da 2 a 5 script con giudici indipendenti |
| `/script-refine` | migliora lo script scelto senza cambiarne i fatti |

**Voce, video e montaggio**

| Skill | Cosa fa |
|---|---|
| `/audio-voice` | voce, tempi delle parole e sottotitoli da un testo |
| `/video-explainer` | una clip fino a circa 20 secondi, in un pezzo solo |
| `/video-segments` | un video più lungo, fatto di più segmenti |
| `/stickman-video` | spiegazione con gli omini |
| `/stickman-short` | storie "decidi tu" a puntate, con una scelta A/B alla fine |
| `/cutout-video` | racconto con personaggi piatti ritagliati, etichette, timbri e fumetti |
| `/cartoon-3d` | storia vera con personaggi di carta in un modellino 3D |
| `/canva-visuals` | immagini fatte con Canva, solo se è acceso |
| `video-scene-code` | interna: regole per il codice delle scene ([ponytail](https://github.com/DietrichGebert/ponytail), livello `lite`) |
| `/edit-join` | unisce i segmenti con voce, musica ed effetti, poi controlla il risultato |
| `/edit-ffmpeg` | taglia, converte, comprime, estrae audio, su qualsiasi file |
| `/edit-handoff` | pezzi separati da rifinire a mano in Edits, CapCut e altri |
| `/edit-edits` | ritocchi dentro Edits per Mac; spenta di norma |
| `/video-judge` | controlla un video finito o ne confronta due |

**Copertina, SEO e consegna**

| Skill | Cosa fa |
|---|---|
| `/thumb-prompt` | prompt in inglese e testo della copertina da incollare in qualsiasi generatore di immagini, più un fotogramma del video come riferimento. L'immagine la crei tu |
| `/thumb-canva` | copertina modificabile in Canva, solo se è acceso |
| `/seo-package` | titolo, descrizione, capitoli, tag, didascalie social |
| `/seo-keywords` | parole chiave e i video che già le usano |
| `/deliver` | raccoglie i file finiti in una cartella con la data, poi elimina quelli intermedi |

**Canale e social**

| Skill | Cosa fa |
|---|---|
| `/channel-audit` | stato di un canale e cosa sistemare per primo |
| `/channel-strategy` | posizionamento, temi principali, piano di crescita |
| `/channel-calendar` | calendario di pubblicazione delle prossime settimane |
| `/channel-competitor` | confronta i concorrenti e trova spazi liberi |
| `/channel-monetize` | fonti di guadagno adatte a dimensione e nicchia |
| `/channel-repurpose` | ricava altri contenuti da un video finito |
| `/channel-retention` | dove il pubblico abbandona un video pubblicato, su quale frase e scena, e cosa provare; tiene le lezioni che i prossimi script leggono; serve l'accesso Google |
| `/channel-analytics` | le tue statistiche YouTube private; serve l'accesso Google |
| `/channel-upload` | carica su YouTube, solo dopo la tua conferma; serve l'accesso Google |
| `/channel-replies` | prepara risposte ai commenti e le invia una per una dopo la tua conferma; serve l'accesso Google |
| `/social-captions` | didascalie per TikTok, Reel, Shorts, LinkedIn |
| `/social-linkedin` | un post LinkedIn completo |
| `/social-tiktok-trends`, `/social-tiktok-analytics` | dati di TikTok; spente finché non salvi una chiave Apify, che può costare |

## Gli agenti

Li avvia `/full-generation`; `/stickman-video`, `/cutout-video` e `/cartoon-3d` usano solo `stickman-builder`. Tu non li chiami mai.

| Agente | Compito | Modello senza `--model` |
|---|---|---|
| `script-writer` | uno script da un angolo | Opus |
| `giudice-script` | dà i voti a script anonimi | Opus |
| `video-builder` | un video completo in uno stile, o una parte di un video lungo | Opus |
| `stickman-builder` | un video stickman, cutout o cartoon 3D completo | Opus |
| `giudice-video` | dà i voti ai video, senza averli fatti | Opus |
| `thumb-maker`, `seo-writer` | testo della copertina; testi SEO | Sonnet |

## Combinare i passi

- **Cambiare una scena**: chiedi la modifica indicando la cartella. `/video-segments` rifà solo quel segmento, poi `/edit-join` ricompone il video.
- **Completare una puntata di `/stickman-short`**: la sua cartella è come le altre, quindi `/video-judge`, `/thumb-prompt`, `/seo-package`, `/edit-handoff` e `/deliver` ci lavorano sopra.
- **Rifinire a mano**: `/edit-handoff` ti dà segmenti, voce, musica ed effetti in file separati.
- **Usare un tuo script**: mettilo in una cartella come `script.txt`, poi `/audio-voice` e `/video-segments`.
- **Usare una tua musica**: indica il file nel campo `musica` di `style.json`.

Non c'è un comando che mescoli due motori nello stesso video, ad esempio una scena cartoon dentro una spiegazione in 3D.

## Dove si trovano le cose

Nel plugin:

| Cartella | Contenuto |
|---|---|
| `skills/` | una cartella per skill, con le istruzioni in `SKILL.md` |
| `agents/` | le istruzioni degli agenti |
| `scripts/` | i programmi che fanno il lavoro misurabile; li avvia `scripts/vs` |
| `modelli/` | basi per le scene, documento di configurazione |
| `vendor/` | copie non modificate di altri progetti; origine e versione in `vendor/sources.txt` |
| `docs/` | questa guida e quella per Google |
| `tests/` | test automatici |

Sul tuo computer:

| Posto | Contenuto |
|---|---|
| `video-projects/DATA-ARGOMENTO/`, nella cartella da cui hai avviato Claude Code | lavori in corso: `script.txt`, `voice/`, `video-2d/`, `video-3d/`, `state.json` (fasi), `log.md` (scelte) |
| `~/Movies/video-studio/deliveries/DATA/` su Mac, `~/Videos/...` su Linux | video finiti |
| `~/.claude/plugins/data/video-studio-.../` | `profile.md` con le tue preferenze, librerie, musica generata |

Dentro la cartella di un video: `segments.json` contiene segmenti ed effetti sonori, `style.json` formato, motore, lingua e musica, `scene/` i disegni, `previews/` i fogli di fotogrammi, `segments/` i pezzi renderizzati.

Fino alla versione 0.8 cartelle e file avevano nomi italiani (`lavori/`, `consegne/`, `copertina-prompt.txt`...). Se esistono già, il plugin continua a usarli: i video vecchi si possono ancora correggere.

### Spazio su disco

Le librerie si installano una volta e si riusano. Ogni video ha la sua cartella di lavoro: dopo la consegna circa 120 MB per 30 secondi e 530 MB per 3 minuti.

Quando `/deliver` ha copiato i file finiti e li ha controllati, elimina quelli intermedi, tra metà e due terzi dello spazio:

| Eliminati | Conservati |
|---|---|
| pezzi separati della colonna sonora (`mix/`) | voce e tempi delle parole, usati anche da `/channel-retention` |
| parti di un video lungo già riunite (`part-N/`) | scene, segmenti renderizzati, video finito |
| voci registrate solo per misurare gli script | script, fonti, voti dei giudici |

Dopo puoi ancora correggere una scena o usare `/edit-handoff`: `/edit-join` ricrea la colonna sonora in un paio di minuti. Il plugin non cancella mai i video consegnati. Se una cartella in `video-projects/` non ti serve più puoi eliminarla tu, ma quel video non si potrà più correggere.

## Da dove viene

| Parte | Progetto |
|---|---|
| Scene e stili | [explainer-video](https://github.com/doorlessai/explainer-video) |
| Omini | [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts), [stickman-video-director](https://github.com/doorlessai/stickman-video-director) |
| Cutout e cartoon 3D | [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill): `growkaz-cutout-tales` di Grow With Kaz, `cartoon-3d-short` di Mr omi e Fahni |
| Appunti su forme, materiali, texture e luci 3D | [threejs-skills](https://github.com/cloudai-x/threejs-skills), 4 capitoli |
| Dettagli in più del cartoon 3D, se accesi | [Poly Haven](https://polyhaven.com), [Wikimedia Commons](https://commons.wikimedia.org) |
| Canale, script brevi, SEO | [claude-youtube](https://github.com/AgriciDaniel/claude-youtube) |
| Ganci iniziali e musica | [video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| Script lunghi e rifinitura | [writers-room](https://github.com/tejalogs/writers-room) |
| Misure sui video e suono | [vargHQ/skills](https://github.com/vargHQ/skills) |
| Ricerca, caricamento, social | [claude-skills](https://github.com/tylerprogramming/claude-skills) |
| Operazioni sui file | [claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) |
| Consiglio | [llm-council-skill](https://github.com/tenfoldmarc/llm-council-skill) |
| Codice delle scene | [ponytail](https://github.com/DietrichGebert/ponytail) |

## Limiti da conoscere

- Nulla viene pubblicato o inviato senza un tuo sì esplicito.
- Un solo narratore per video: i personaggi non hanno una voce propria.
- Claude non può sentire l'audio: ascolta ogni video prima di pubblicarlo.
- Ciò che il plugin crea è in inglese (cartelle, file, voci dentro i file); i messaggi degli script e le istruzioni delle skill sono in italiano.
- Ciò che non è stato provato è elencato nel [README](../README.it.md#cosa-non-è-stato-provato).

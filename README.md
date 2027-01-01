# video-studio

**English** · [Italiano](README.it.md) · [How it works](docs/guide.md) · [Google services](docs/google.md)

> **Beta.** This is a personal project, shared as it is, without guaranteed support. See [what to expect](#what-to-expect).

Personal Claude Code plugin: animated videos in English (default) and five other languages, 9:16 and 16:9.

It creates the script, voice, animation, edit, SEO texts and the prompt for the thumbnail. Videos are drawn in code on your own computer: all you need is a Claude account and an internet connection, no paid keys.

## Examples

Four videos made with the plugin, from the script to the final edit: the first two are in English, the others in Italian. Click to watch; these are lighter copies, the originals are 1080p.

<p align="center">
  <a href="docs/examples/lost-en.mp4"><img src="docs/examples/lost-en.jpg" height="300" alt="Vertical cartoon video about people who walk in circles, in English"></a>
  <a href="docs/examples/pythagoras-en.mp4"><img src="docs/examples/pythagoras-en.jpg" height="300" alt="Vertical cartoon 3D video about the Babylonian surveyors who used Pythagoras's formula before him, in English"></a>
  <a href="docs/examples/lightning-it.mp4"><img src="docs/examples/lightning-it.jpg" height="300" alt="Vertical video about lightning, in Italian"></a>
  <a href="docs/examples/ocean-it.mp4"><img src="docs/examples/ocean-it.jpg" height="300" alt="Horizontal video about the depth of the ocean, in Italian"></a>
</p>

| Video | Style | Format | Length |
|---|---|---|---|
| [Why do lost people walk in circles?](docs/examples/lost-en.mp4) | stickman cartoon: `/stickman-video --style cartoon` | 9:16 | 63 seconds |
| [The formula older than Pythagoras](docs/examples/pythagoras-en.mp4) | cartoon 3D: `/cartoon-3d` | 9:16 | 32 seconds |
| [How hot is lightning?](docs/examples/lightning-it.mp4) (Italian) | default, `teded-editorial-cutout` | 9:16 | 42 seconds |
| [How deep is the ocean?](docs/examples/ocean-it.mp4) (Italian) | default, `kurzgesagt-cosmos` | 16:9 | 2 minutes 47 |

All the other styles, with a picture of each: [see each style](docs/guide.md#see-each-style-before-choosing).

## Before you start

> The commands' instructions and the scripts' messages are written in Italian. Claude replies in the language you write in, and the videos can be in any of the six languages. All `--options` are in English.

**Contents:** [Requirements](#1-requirements) · [Mac](#2-preparing-a-mac) · [Linux](#3-preparing-a-linux-pc) · [Installing the plugin](#4-installing-the-plugin) · [First setup](#5-first-setup) · [First video](#6-first-video) · [Updating and uninstalling](#updating-and-uninstalling) · [Troubleshooting](#troubleshooting) · [Languages](#languages) · [Stickman](#stickman-videos) · [Cutout and cartoon 3D](#cutout-and-cartoon-3d-stories) · [Edits](#touch-ups-in-edits) · [Commands](#commands) · [What to expect](#what-to-expect) · [Licence](#licence)

## 1. Requirements

| Tool | Version | What it is for |
|---|---|---|
| Claude Code | recent, already signed in | runs the plugin |
| Git | any | downloading the plugin |
| Python | **3.12 or later** | voice, editing, checks |
| Node.js | **20.11 or later** | animation engine, music, sound effects |
| ffmpeg | with subtitle support (`libass`) | editing; with `libvmaf` it also enables all of the video judge's checks |
| Browser | Chrome, Chromium, Brave or Edge | draws the frames, without opening windows |

Disk space: about 1.5 GB, plus your videos. Optional: 310 MB for the cartoon style, 860 MB for all the stickman styles, less than 1 MB for the cutout style (it also needs `cairo`, see [below](#cutout-and-cartoon-3d-stories)), about 370 MB for the cartoon 3D style, 42 MB for its [extra detail](docs/guide.md#more-detail-in-cartoon-3d). Windows is not supported.

The plugin downloads everything else (Python libraries, video engine, video judge) into its own folder, without touching the system.

## 2. Preparing a Mac

You need [Homebrew](https://brew.sh). Then:

```bash
brew install git python node ffmpeg-full
```

Optional, only for the cutout style (`/cutout-video`): `cairo`, a free drawing program.

```bash
brew install cairo pkgconf
```

If you have none of the browsers listed above:

```bash
brew install --cask google-chrome
```

If you don't have Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

`ffmpeg-full` is not the regular `ffmpeg`: it includes subtitle support. The plugin finds it by itself, even if Homebrew warns that it is not in your PATH.

## 3. Preparing a Linux PC

> **Experimental**: tested on Ubuntu 24.04 (ARM) in a Docker container, from these steps to a short finished video, but not yet on a real PC ([what is missing](#what-has-not-been-tested)). For Ubuntu 24.04 and Debian 13 or later: earlier versions ship a Python that is too old.

```bash
sudo apt update && sudo apt install git curl python3 python3-venv ffmpeg
```

Optional, only for the cutout style (`/cutout-video`): `cairo`, a free drawing program.

```bash
sudo apt install libcairo2-dev pkg-config python3-dev gcc
```

**Node.js:** check the version with `node --version`. The one in Ubuntu 24.04 is too old: install version 24 with [nvm](https://github.com/nvm-sh/nvm#installing-and-updating) (`nvm install 24`) or from the [Node website](https://nodejs.org/en/download).

**Browser:** [Google Chrome](https://www.google.com/chrome/) as a `.deb` package is recommended.

If you don't have Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

## 4. Installing the plugin

Add the plugin to Claude Code:

```bash
claude plugin marketplace add FX-88/video-studio
```

```bash
claude plugin install video-studio@fedes-plugins
```

## 5. First setup

Open Claude Code in the folder where you want to keep your work (the plugin creates `video-projects/` inside it):

```bash
claude
```

and type:

```text
/setup
```

`/setup` does the following:

1. checks the tools and, if one is missing, shows the command to install it;
2. downloads the libraries and the video engine (about 270 MB, a few minutes);
3. asks for your niche, audience, voice and preferences. You can also start from a Google document: `/setup --template` gives you the template, `/setup <link>` reads it;
4. shows a summary and saves only after you confirm.

Videos are in **English** unless you choose otherwise, for example with `/setup --lang es`. To check everything again without changing anything: `/setup --check`. To change niche or start over: `/setup --niche "cooking"` and `/setup --reset` ([how](docs/guide.md#changing-niche-or-starting-over)).

Your profile stays on that computer and never goes to GitHub: run `/setup` again on each PC. With the same Google document it takes a few seconds.

## 6. First video

```text
/full-generation Why is the sky blue? --auto --economy
```

It takes about 30-40 minutes. The finished files are in `~/Movies/video-studio/deliveries/<date>/<title>` (Linux: `~/Videos/...`): video, `seo.txt`, `thumbnail-prompt.txt` (thumbnail prompt) and a reference frame. The plugin never publishes anything by itself.

**Always watch and listen to the video before publishing it:** the plugin checks frames and audio levels, not pronunciation.

## Updating and uninstalling

Update, then restart Claude Code:

```bash
claude plugin marketplace update fedes-plugins && claude plugin update video-studio@fedes-plugins
```

An update only arrives if `version` has changed in `.claude-plugin/plugin.json`. If the dependencies have changed, run `/setup` again.

Uninstall. Without `--keep-data` your profile and the libraries are deleted too; your videos stay:

```bash
claude plugin uninstall video-studio@fedes-plugins --keep-data
```

## Troubleshooting

| Problem | Solution |
|---|---|
| `/setup` or another command doesn't start, or another plugin's command starts | use the full name: `/video-studio:setup` |
| "MANCA Python 3.12+" on a Mac after installing it | close and reopen the terminal, then check `python3 --version` |
| "MANCA ffmpeg con sottotitoli" on a Mac | you only have `ffmpeg`: install `ffmpeg-full` |
| "MANCA Librerie Python" or "Motore video" | run `/setup` again: it picks up what is missing |
| "AVVISO libvmaf" | videos are still created; the video judge has fewer measurements. On Ubuntu 24.04 it is normal: its `ffmpeg` does not include it |
| The voice is not generated | edge-tts needs the internet: check your connection and try again. If Microsoft has removed a voice, ask `/audio-voice` for the current list and use `--voice` |
| Generation was interrupted | `/full-generation --resume` resumes from the last completed phase |
| The computer is slow while rendering | this is normal: renders are queued, one at a time and at low priority |

## Languages

English (`en`, default), Italian (`it`), Spanish (`es`), French (`fr`), German (`de`), Portuguese (`pt`).

| What you want | How |
|---|---|
| A single video in another language | add `--lang es` to `/full-generation`, `/script-short`, `/script-long`, `/video-explainer`, `/stickman-video`, `/cutout-video`, `/cartoon-3d` or `/audio-voice` |
| Change the language of every video | `/setup --lang es` |
| Hear the voices of a language | `/setup --lang es`, or ask `/audio-voice` for samples |

The language applies to script, voice, subtitles, on-screen text, SEO and thumbnail text. The script is written from scratch in that language, not translated. The profile's voice is used only for the profile's language; the others have a default voice, which you can change with `--voice`.

Adding a language takes one entry in `scripts/lingue.py`. Languages that don't separate words with spaces (Chinese, Japanese) don't work.

## Stickman videos

```text
/full-generation Why do we yawn? --style stickman-cartoon --auto
```

| Style | Look | Download |
|---|---|---|
| `--style stickman-cartoon` | flat, coloured characters that walk and use objects | about 310 MB, the first time |
| `--style cartoon-3d` | paper characters inside a 3D miniature, see [below](#cutout-and-cartoon-3d-stories) | about 370 MB, the first time |
| `--style whiteboard` | stick figures drawn by hand, one stroke at a time | nothing |
| `--style cutout` | flat cutout characters, name tags, stamps, speech bubbles | less than 1 MB, needs `cairo` |
| `--style B3`, `--style B7` | old television, pixel art | about 800 MB, after you confirm |
| `--style kurzgesagt-cosmos` | any name from the 132 default styles | nothing |

The [guide](docs/guide.md#values-of---style-in-full-generation) lists the values and useful catalogue names.

`--style` changes only the drawing: script, judges, voice, music, thumbnail, SEO and delivery stay the same. It creates one video instead of comparing two. Without `--style` you get one 2D and one 3D video, and the better one wins.

- `/stickman-video`: a stickman video without the whole process. Its default style is the whiteboard, drawn by hand one stroke at a time, also available as `/full-generation --style whiteboard`. It also gives access to the other styles of [stickman-video-director](https://github.com/doorlessai/stickman-video-director) (`--style B3`), downloading the complete skill after you confirm. Many of them need images or videos generated by paid services: the command tells you beforehand.
- `/stickman-short`: episodic stories in which the audience picks A or B, from [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts).

The cartoon style uses Remotion: free for individuals and companies with up to 3 employees, paid for larger ones ([licence](https://www.remotion.dev/license)).

## Cutout and cartoon 3D stories

```text
/cutout-video What if you were born in ancient Rome as a fuller?
/cartoon-3d The bridge that fell because of a marching song
/full-generation The theft that made the Mona Lisa famous --style cartoon-3d --auto
```

| Command | Look | Best for | Download |
|---|---|---|---|
| `/cutout-video` | flat cutout characters on layered sets, with name tags, stamps and speech bubbles | lives, jobs, periods, "What if you were born as..." | less than 1 MB |
| `/cartoon-3d` | paper characters inside a 3D miniature, with real shadows, warm sunset and indoor light and a new shot every 1-2 seconds | true stories, inventions, historical events | about 370 MB, the first time |

For the whole process in cartoon 3D use `/full-generation --style cartoon-3d`: it chooses a true story with several places and characters, and adds judges, thumbnail, SEO and delivery. `--style cutout` does the same with the cutout style.

The two commands above are the short way. They write the script, show it to you, then make voice, scenes, music and effects with the same free tools as the other videos. They do not run the judges, thumbnail, SEO or delivery: add `/video-judge`, `/thumb-prompt`, `/seo-package` and `/deliver` when you want them. `--format`, `--duration`, `--lang` and `--model` work as usual.

- **`/cutout-video` needs `cairo`**, a free drawing program: `brew install cairo pkgconf` on a Mac, `sudo apt install libcairo2-dev pkg-config python3-dev gcc` on Linux. If it is missing, the command tells you and stops.
- Characters move little: tags, camera and timing do the work. To show how a physical phenomenon works, the default styles are better.
- `/cartoon-3d` uses Remotion, with the same licence terms as the cartoon style above.
- **More detail:** `/setup --hd-assets on` adds photographic materials, 3D models and real public domain pictures to the cartoon 3D style. It is off by default: [see the difference](docs/guide.md#more-detail-in-cartoon-3d).

Both come from [roblox-reels-skill](https://github.com/playlikemen/roblox-reels-skill) (`growkaz-cutout-tales` and the diorama look of `cartoon-3d-short`). Only the drawing kits are used; the plugin adds vertical format, subtitles and automatic checks.

## Touch-ups in Edits

`/edit-edits` makes precise touch-ups inside [Edits](https://edits.instagram.com/desktop), Instagram's video editor: text, volumes, cuts, colours. **It is off**: you don't need it to create videos. To turn it on, only on a Mac with Apple silicon:

1. Install Edits from the official website and sign in.
2. In Edits: Settings > Automation > Enable Automation Server.
3. Save the token in the Keychain. This command asks for it without showing it; never paste it into the chat:

   ```bash
   security add-generic-password -U -a "$USER" -s video-studio-edits -w
   ```

4. In Claude Code: `/setup --edits on`. It tells you if anything is missing. To turn it off: `/setup --edits off`.

Then, for example:

```text
/edit-edits ~/Movies/video-studio/venere-pezzi lower the music at the end
```

- It works on a **new** project, created from the pieces made by `/edit-handoff`. If another project of yours is open in Edits, it stops.
- It cannot delete projects, record from the microphone, publish, or use files outside the pieces folder.
- After 40 operations it stops and asks whether to continue.
- While the server is on, anyone with the token can change your projects: turn it off when you don't need it.

Meta does not publish documentation for this connection: an Edits update may change it.

## Commands

| Task | Commands |
|---|---|
| **Everything with one command** | `/full-generation` |
| Setup | `/setup` |
| Ideas | `/ideas-find`, `/ideas-save`, `/ideas-council` |
| Script | `/script-short`, `/script-long`, `/script-hooks`, `/script-judge`, `/script-refine` |
| Voice | `/audio-voice` |
| Video | `/video-explainer`, `/video-segments`, `/video-judge` |
| Stickman | `/stickman-video`, `/stickman-short`, `/full-generation --style stickman-cartoon` |
| Cutout and cartoon 3D | `/cutout-video`, `/cartoon-3d`, `/full-generation --style cartoon-3d` or `cutout` |
| Editing | `/edit-join`, `/edit-ffmpeg`, `/edit-handoff`; with Edits turned on, `/edit-edits` |
| Thumbnail | `/thumb-prompt`; with Canva turned on, `/thumb-canva` and `/canva-visuals` |
| SEO | `/seo-package`, `/seo-keywords` |
| Channel | `/channel-audit`, `/channel-strategy`, `/channel-calendar`, `/channel-competitor`, `/channel-monetize`, `/channel-repurpose` |
| Channel, with Google access | `/channel-retention`, `/channel-analytics`, `/channel-upload`, `/channel-replies` |
| Social | `/social-captions`, `/social-linkedin` |
| TikTok, off by default | `/social-tiktok-trends`, `/social-tiktok-analytics` |
| Delivery | `/deliver` |

Every command also works with the prefix, for example `/video-studio:setup`.

## Keys, all optional

None is needed to create videos.

| What | What it is for | Where it goes |
|---|---|---|
| YouTube access (personal Google project) | where viewers leave, statistics, uploads, comments | [guide](docs/google.md), then `/setup --google` |
| Apify key, may have costs | TikTok | Mac: Keychain, service `video-studio-apify`. Linux: `sudo apt install libsecret-tools`, then `secret-tool store --label video-studio service video-studio-apify` |
| Edits token, Mac only | `/edit-edits` | Keychain, service `video-studio-edits`: see [Touch-ups in Edits](#touch-ups-in-edits) |
| Google Drive, Docs, Sheets and Canva connectors | `/setup` document, ideas sheet, delivery, thumbnails | claude.ai settings |

Keys don't go through `userConfig`: the scripts started by the skills could not read them. Uploads and comment replies are sent only after an explicit confirmation.

## Development

From the folder of the downloaded repository:

```bash
python3 -m venv .venv && mkdir -p .data && ln -sfn ../.venv .data/venv
scripts/vs .data installa
.venv/bin/python -m unittest discover -s tests
claude --plugin-dir .
```

`tests/google_finto.py` simulates Google Drive and Sheets with well and badly filled documents, to try `/setup` without an account. It starts a real session, about $0.20 per case, with a separate profile: `python3 tests/google_finto.py sbagliato /setup LINK`.

`.venv/`, `.data/` and `video-projects/` are excluded from git.

## Repositories in vendor/

`vendor/sources.txt` lists the repositories, commits and folders copied, unmodified. To update one, change its commit and run `scripts/aggiorna-vendor.sh name`, then rerun the tests and make a trial video.
The copies in `vendor/` keep their own licence, found in each folder; `tyler-skills` and `llm-council` state the MIT licence in their README.

## Music and sound effects

18 tracks and 16 effects are generated in code by `vendor/music-engine` and `scripts/effetti.mjs`: no cost and no royalties. The first use of a track takes a few seconds, then it is cached. You can also use your own file by naming it in `style.json` (`"musica": "path/track.mp3"`).

## /full-generation

```
/full-generation [topic] [--question "..."] [--format 9:16|16:9|both] [--duration N] [--long-video] [--lang it|en|es|fr|de|pt]
                 [--style cartoon-3d|stickman-cartoon|whiteboard|cutout|B3|B7|catalogue-name] [--model opus|sonnet] [--auto] [--economy] [--canva on|off] [--resume]
```

The script writers, the judges, the two video builders, and thumbnail and SEO work in parallel. Renders are queued and run at low priority, so the computer stays usable. The state is in `state.json` and the decisions in `log.md`, in the work folder: if it is interrupted, `--resume` resumes from the last completed phase.

`--model sonnet`: every agent uses Sonnet, which costs less; `--model opus`: every agent uses Opus. Without it, Opus for scripts, scenes and judges, Sonnet for thumbnail and SEO. The coordinating session keeps its own model: to use only Sonnet, choose Sonnet there too.

`--long-video`: horizontal video of about 9 minutes, or the `--duration` you give (at least 180). Three agents share the scenes; script, voice and music stay in one piece. It uses far more than a short video: without `--auto` you approve a sample scene before the expensive part.

`--economy`: 2 scripts, one judge, and a single complete video whose style is chosen from two samples.

`--question "Why is my charger hot with no phone on it?"`: the video answers an everyday question. Leave the question out and the plugin looks for an interesting one in your niche, or invents one if the search finds nothing suitable. The question is checked on sources first (normal, a fault, or a myth) and the script follows from that, with careful advice. Also in `/script-short`. See the [guide](docs/guide.md#videos-from-an-everyday-question).

### Measured usage

| Run | Time | Tokens written | Tokens read from cache | Cost at API list price |
|---|---|---|---|---|
| `--auto --economy --duration 45`, 9:16, topic found by itself | 33 min | about 205,000 | about 10 million | $9.79 |
| All Sonnet at high effort, `--auto --economy --duration 30`, 9:16 | 25 min | about 180,000 | about 10.5 million | $5.16 |
| `--long-video --duration 180 --auto --economy --model sonnet`, 16:9: 3 minutes 10 | 56 min | about 415,000 | about 21 million | $10.88 |
| `/cutout-video` with Sonnet at high effort, `--duration 30`, 9:16, up to the finished video | 13 min | about 66,000 | about 3.5 million | $1.76 |
| `/stickman-video --style cartoon` with Sonnet at high effort, `--duration 60`, 9:16, up to the finished video | 12 min | about 53,000 | about 3 million | $1.54 |
| `/cartoon-3d` with Sonnet at high effort, `--duration 60`, 9:16, up to the finished video | 20 min | about 105,000 | about 6.5 million | $2.57 |
| All Sonnet at high effort, in cartoon 3D style, `--auto --economy --duration 45`, 9:16, topic found by itself | 51 min | about 232,000 | about 12.6 million | $6.24 |
| `--resume` from delivery only | 1 min | | | $0.84 |
| Full version `--auto --duration 90`, 16:9: 3 scripts, 2 videos, 6 judgements | about 40 min | about 325,000 | about 13.5 million | $16.59 |

Single text skills cost between $0.10 and $0.50, `/ideas-council` about $1.30 (measured with the Sonnet model).

The cost is what Claude Code reports at API list prices: with a subscription it is not a charge, but it counts towards your usage limit.

**On the Claude Pro plan**, the 45-second cartoon 3D video in the table used **about 40% of the 5-hour limit and about 6% of the weekly one, with Sonnet 5.6 at high effort**. It is a rough estimate, read from the usage bar for a single video: longer videos, other styles or Opus use a different amount.

## Voice

The Italian voice is Diego and the English one is Andrew (edge-tts, free, needs the internet); every language has its own. The script directs it with tones in square brackets, for example `[curious]` or `[reveal]`; the tone names are in English in every language. Each punctuation mark has a measured pause. The original audio is not processed: pitch changes and echo made it sound robotic.

## Video judge

`/video-judge` uses media-judge with the dictionary of the video's language. The first time it downloads about 500 MB into the data folder (Python 3.12, OpenCV and a small text recogniser). It does not transcribe the voice or download face models.

## What to expect

**Support.** This is a personal project in beta. You can open an issue, but I don't promise an answer or a fix. Always check a video before publishing it: facts, sources and audio.

**Maintenance.** The plugin relies on other people's programs and services. If one changes, a part may stop working until it is updated:

| Used for | Depends on |
|---|---|
| Voice | [edge-tts](https://github.com/rany2/edge-tts), which uses Microsoft's online voices without an official agreement |
| Scenes and render | [explainer-video](https://github.com/doorlessai/explainer-video), Three.js, Playwright and your browser |
| Cartoon stick figures, cartoon 3D | [Remotion](https://www.remotion.dev), with its own licence |
| Editing | ffmpeg |
| Checks on the video | media-judge, OpenCV, RapidOCR |
| YouTube searches | [yt-dlp](https://github.com/yt-dlp/yt-dlp), which often has to follow YouTube's changes |
| Channel statistics, uploads, comments | Google's YouTube APIs |
| TikTok | Apify, a paid service |
| Touch-ups in Edits | Edits' local connection, not documented by Meta |

**Good use.** It is meant to help you make videos you care about, not to flood platforms with unchecked content. That is why it asks for sources, uses judges and never publishes without your yes.

## Licence

Open source under the [MIT licence](LICENSE): you can use, change, share and sell the plugin, as long as you keep the copyright and licence notice. The videos you make are yours. The third-party parts in `vendor/` stay under their own licences.

## What has not been tested

- `/setup` with a real Google document and `/ideas-save` as a command: tested with simulated connectors, on well and badly filled documents and sheets. The ideas sheet itself was created, written and read on a real Google account.
- `/setup --niche` and `/setup --reset` inside Claude: the reset was tested on made-up data, the sheet's old ideas never.
- Delivery to a real Google Drive, updating the ideas sheet by itself at the end of a video, Canva (`/thumb-canva`, `/canva-visuals`).
- `/channel-retention` on a real video with a retention graph, and the channel lessons that the next scripts read: the calculations were tested on made-up graphs and the command with a fake channel. Signing in was tested with a real account.
- `--long-video` at full length, 8-9 minutes: tested up to 3 minutes 10.
- `/channel-analytics` on a channel with enough data (it read a real channel with no statistics yet); `/channel-upload`, `/channel-replies` with a real account: only the checks and the block without confirmation were tested.
- TikTok with an Apify key.
- An A/B series with several episodes, and a stickman video longer than a minute: a 63-second cartoon video and a 22-second whiteboard one were completed, with all technical checks passed. `/full-generation --style stickman-cartoon` has never been run from start to finish.
- `/cutout-video`: one complete 31-second vertical video, with all technical checks passed but no judge's score. In 16:9 only a sample scene.
- Cartoon 3D: six complete vertical videos, from 30 to 60 seconds, with all technical checks passed. The third came out bare, so since version 0.14 the preview reports too few shots, too few characters and empty backgrounds; the fourth, made with that version and `/full-generation --style cartoon-3d`, was judged good enough to publish; so was the fifth, made with 1.0.0. The sixth (1.6.2, 30 seconds) passed the video judge with 72/100 but showed faults that only a person saw, fixed in 1.6.3. Never tried in 16:9.
- The sunset and indoor light and the 1-2 second shots of version 1.3.0: used in one complete video (the sixth above).
- The cartoon 3D fixes of version 1.6.3 (red telephone handset, headphones that follow the head, shadows that follow the drawn sun or moon, textures that repeat, a warning for hand-made pieces left floating): tried by rendering one existing video again, not by generating a new one. The warning only sees pieces 3 to 60 cm above the ground; an object sunk into another is not detected.
- `--hd-assets`: tried on two silent scenes, 15 seconds in all, prepared for the comparison, with only 13.6 of the 42 MB downloaded. No complete video has been made with it.
- The ready-made cartoon 3D objects: about 30 of the 210 were used in a complete video. The others have only been seen in still images, and the pigeon in a silent 10-second clip.
- The weight of the cartoon 3D characters (steps, carrying, pushing, jumping, falling, whole-body emotions): holding and carrying things worked in a complete video; walking, jumping, pushing and falling were mostly seen in silent clips. Of the 34 costumes five were used in that video, the others mostly in still images.
- The script rules and the higher vertical subtitles of version 0.13: tried in one complete video, in the cartoon 3D style. The other styles have not been seen with the new subtitles.
- Complete videos in Spanish, French, German and Portuguese: only the voice was tested.
- Linux on a real PC, on Intel or AMD processors and on Debian. In an Ubuntu 24.04 ARM container the plugin and all three optional styles installed, the automatic tests passed and a 6-second video was made with voice and music. Not tried there: `/setup` and the other commands inside Claude, videos in the stickman, cutout and cartoon 3D styles, the video judge.
- `/full-generation` from a [scheduled task](docs/guide.md#scheduling-a-video).
- `--format both`.
- `--question`: tried in one complete video (31 December 2026, `/full-generation --question --auto --economy --model sonnet`, in English): the plugin picked the question itself, checked it on sources and finished the vertical video, approved by the video judge with 73/100. Never tried: `/script-short --question`, a question written by you, the "fault" and "myth" cases, the full version without `--economy`, and `--question` together with `--style`.
- `--style whiteboard`, `cutout`, `B3`, `B7` and catalogue names in `/full-generation`: the instructions are new and no video has been made this way. `B3` and `B7` have never been tried at all, not even with `/stickman-video`.
- The Spanish, French, German and Portuguese voices have not been listened to yet. The English one was, in several videos: natural, and more expressive than the Italian one. The Italian one thoroughly: the test videos were listened to in full and the voice came out well made, though not very expressive. The plugin itself measures the audio but cannot hear it, so listen to every new video.
- `/edit-edits` with the real Edits app: only tested against a fake server that imitates it, based on what other open-source projects verified with versions 454 and 455.

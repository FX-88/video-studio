# video-studio

[Italiano](README.md) · **English**

Personal Claude Code plugin: animated videos in six languages, 9:16 and 16:9.

It creates the script, voice, animation, edit, SEO texts and the prompt for the thumbnail. Videos are drawn in code on your own computer: all you need is a Claude account and an internet connection, no paid keys.

> The commands' instructions and the scripts' messages are written in Italian. Claude replies in the language you write in, and the videos can be in any of the six languages. Option names stay Italian: `--formato` (format), `--durata` (seconds), `--lingua` (language), `--economico` (cheaper run), `--riprendi` (resume).

**Contents:** [Requirements](#1-requirements) · [Mac](#2-preparing-a-mac) · [Linux](#3-preparing-a-linux-pc) · [Installing the plugin](#4-installing-the-plugin) · [First setup](#5-first-setup) · [First video](#6-first-video) · [Updating and uninstalling](#updating-and-uninstalling) · [Troubleshooting](#troubleshooting) · [Languages](#languages) · [Stickman](#stickman-videos) · [Edits](#touch-ups-in-edits) · [Commands](#commands)

## 1. Requirements

| Tool | Version | What it is for |
|---|---|---|
| Claude Code | recent, already signed in | runs the plugin |
| Git and GitHub CLI (`gh`) | any | downloading this private repository |
| Python | **3.12 or later** | voice, editing, checks |
| Node.js | **20.11 or later** | animation engine, music, sound effects |
| ffmpeg | with subtitle support (`libass`) | editing; with `libvmaf` it also enables all of the video judge's checks |
| Browser | Chrome, Chromium, Brave or Edge | draws the frames, without opening windows |

Disk space: about 1.5 GB, plus your videos. Optional: 310 MB for the cartoon style, 860 MB for all the stickman styles. Windows is not supported.

The plugin downloads everything else (Python libraries, video engine, video judge) into its own folder, without touching the system.

## 2. Preparing a Mac

You need [Homebrew](https://brew.sh). Then:

```bash
brew install git gh python node ffmpeg-full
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

> Not yet tested on a real Linux PC. These instructions are for Ubuntu 24.04 and Debian 13 or later: earlier versions ship a Python that is too old.

```bash
sudo apt update && sudo apt install git gh curl python3 python3-venv ffmpeg
```

**Node.js:** check the version with `node --version`. The one in Ubuntu 24.04 is too old: install version 24 with [nvm](https://github.com/nvm-sh/nvm#installing-and-updating) (`nvm install 24`) or from the [Node website](https://nodejs.org/en/download).

**Browser:** [Google Chrome](https://www.google.com/chrome/) as a `.deb` package is recommended.

If you don't have Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

## 4. Installing the plugin

The repository is private, so the computer must be signed in to your GitHub account. You do this once; when asked, choose **GitHub.com**, **HTTPS** and signing in with the browser:

```bash
gh auth login
```

```bash
gh auth setup-git
```

Then add the plugin to Claude Code:

```bash
claude plugin marketplace add FX-88/video-studio
```

```bash
claude plugin install video-studio@fedes-plugins
```

## 5. First setup

Open Claude Code in the folder where you want to keep your work (the plugin creates `lavori/` inside it):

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
3. asks for your niche, audience, voice and preferences. You can also start from a Google document: `/setup --modello` gives you the template, `/setup <link>` reads it;
4. shows a summary and saves only after you confirm.

To make videos in English by default, run `/setup --lingua en` afterwards. To check everything again without changing anything: `/setup --controlla`.

Your profile stays on that computer and never goes to GitHub: run `/setup` again on each PC. With the same Google document it takes a few seconds.

## 6. First video

```text
/full-generation Why is the sky blue? --lingua en --auto --economico
```

It takes about 30-40 minutes. The finished files are in `~/Movies/video-studio/consegne/<date>/<title>` (Linux: `~/Videos/...`): video, `seo.txt`, `copertina-prompt.txt` (thumbnail prompt) and a reference frame. The plugin never publishes anything by itself.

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
| `marketplace add` says the repository doesn't exist or asks for a password | run `gh auth login` and `gh auth setup-git` again with the account that owns the repository |
| `/setup` or another command doesn't start, or another plugin's command starts | use the full name: `/video-studio:setup` |
| "MANCA Python 3.12+" on a Mac after installing it | close and reopen the terminal, then check `python3 --version` |
| "MANCA ffmpeg con sottotitoli" on a Mac | you only have `ffmpeg`: install `ffmpeg-full` |
| "MANCA Librerie Python" or "Motore video" | run `/setup` again: it picks up what is missing |
| "AVVISO libvmaf" | videos are still created; the video judge has fewer measurements |
| The voice is not generated | edge-tts needs the internet: check your connection and try again. If Microsoft has removed a voice, ask `/audio-voice` for the current list and use `--voce` |
| Generation was interrupted | `/full-generation --riprendi` resumes from the last completed phase |
| The computer is slow while rendering | this is normal: renders are queued, one at a time and at low priority |

## Languages

Italian (`it`), English (`en`), Spanish (`es`), French (`fr`), German (`de`), Portuguese (`pt`).

| What you want | How |
|---|---|
| A single video in another language | add `--lingua en` to `/full-generation`, `/script-short`, `/script-long`, `/video-explainer`, `/stickman-video` or `/audio-voice` |
| Change the language of every video | `/setup --lingua en` |
| Hear the voices of a language | `/setup --lingua en`, or ask `/audio-voice` for samples |

The language applies to script, voice, subtitles, on-screen text, SEO and thumbnail text. The script is written from scratch in that language, not translated. The profile's voice is used only for the profile's language; the others have a default voice, which you can change with `--voce`.

Adding a language takes one entry in `scripts/lingue.py`. Languages that don't separate words with spaces (Chinese, Japanese) don't work.

## Stickman videos

```text
/full-generation Why do we yawn? --lingua en --style stickman --auto
```

| Style | Look | Download |
|---|---|---|
| `--style stickman` | stick figures and diagrams drawn by hand on a whiteboard, one stroke at a time | nothing |
| `--style stickman-cartoon` | flat, coloured characters that walk and use objects | about 310 MB, the first time |

`--style` changes only the drawing: script, judges, voice, music, thumbnail, SEO and delivery stay the same. It creates one video instead of comparing two. Without `--style` nothing changes.

- `/stickman-video`: a stickman video without the whole process. It also gives access to the other styles of [stickman-video-director](https://github.com/doorlessai/stickman-video-director) (`--stile B3`), downloading the complete skill after you confirm. Many of them need images or videos generated by paid services: the command tells you beforehand.
- `/stickman-short`: episodic stories in which the audience picks A or B, from [claude-stickman-shorts](https://github.com/SyedBahjat/claude-stickman-shorts).

The cartoon style uses Remotion: free for individuals and companies with up to 3 employees, paid for larger ones ([licence](https://www.remotion.dev/license)).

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
| Stickman | `/stickman-video`, `/stickman-short`, `/full-generation --style stickman` |
| Editing | `/edit-join`, `/edit-ffmpeg`, `/edit-handoff`; with Edits turned on, `/edit-edits` |
| Thumbnail | `/thumb-prompt`; with Canva turned on, `/thumb-canva` and `/canva-visuals` |
| SEO | `/seo-package`, `/seo-keywords` |
| Channel | `/channel-audit`, `/channel-strategy`, `/channel-calendar`, `/channel-competitor`, `/channel-monetize`, `/channel-repurpose` |
| Channel, with Google access | `/channel-analytics`, `/channel-upload`, `/channel-replies` |
| Social | `/social-captions`, `/social-linkedin` |
| TikTok, off by default | `/social-tiktok-trends`, `/social-tiktok-analytics` |
| Delivery | `/deliver` |

Every command also works with the prefix, for example `/video-studio:setup`.

## Keys, all optional

None is needed to create videos.

| What | What it is for | Where it goes |
|---|---|---|
| Google access ("Desktop" OAuth client) | YouTube statistics, uploads, comments | a `client.json` file in the folder shown by `/channel-analytics` |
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

`.venv/`, `.data/` and `lavori/` are excluded from git.

## Repositories in vendor/

`vendor/sources.txt` lists the repositories, commits and folders copied, unmodified. To update one, change its commit and run `scripts/aggiorna-vendor.sh name`, then rerun the tests and make a trial video.
The plugin is MIT licensed ([LICENSE](LICENSE)). The copies in `vendor/` keep their own licence, found in each folder; `tyler-skills` and `llm-council` state the MIT licence in their README.

## Music and sound effects

18 tracks and 16 effects are generated in code by `vendor/music-engine` and `scripts/effetti.mjs`: no cost and no royalties. The first use of a track takes a few seconds, then it is cached. You can also use your own file by naming it in `style.json` (`"musica": "path/track.mp3"`).

## /full-generation

```
/full-generation [topic] [--formato 9:16|16:9|entrambi] [--durata N] [--lingua it|en|es|fr|de|pt]
                 [--style stickman|stickman-cartoon] [--auto] [--economico] [--canva on|off] [--riprendi]
```

`entrambi` means both formats. The script writers, the judges, the two video builders, and thumbnail and SEO work in parallel. Renders are queued and run at low priority, so the computer stays usable. The state is in `state.json` and the decisions in `log.md`, in the work folder: if it is interrupted, `--riprendi` resumes from the last completed phase.

`--economico`: 2 scripts, one judge, and a single complete video whose style is chosen from two samples.

### Measured usage

| Run | Time | Tokens written | Tokens read from cache | Cost at API list price |
|---|---|---|---|---|
| `--auto --economico --durata 45`, 9:16, topic found by itself | 33 min | about 205,000 | about 10 million | $9.79 |
| `--riprendi` from delivery only | 1 min | | | $0.84 |
| Full version `--auto --durata 90`, 16:9: 3 scripts, 2 videos, 6 judgements | about 40 min | about 325,000 | about 13.5 million | $16.59 |

Single text skills cost between $0.10 and $0.50, `/ideas-council` about $1.30 (measured with the Sonnet model).

The cost is what Claude Code reports at API list prices: with a subscription it is not a charge, but it counts towards your usage limit.

## Voice

The Italian voice is Diego and the English one is Andrew (edge-tts, free, needs the internet); every language has its own. The script directs it with tones in square brackets, for example `[curioso]` (curious) or `[rivelazione]` (reveal): the tones keep their Italian names in every language. Each punctuation mark has a measured pause. The original audio is not processed: pitch changes and echo made it sound robotic.

## Video judge

`/video-judge` uses media-judge with the dictionary of the video's language. The first time it downloads about 500 MB into the data folder (Python 3.12, OpenCV and a small text recogniser). It does not transcribe the voice or download face models.

## What has not been tested

- `/setup` reading a Google document directly: only tested with pasted text, because the Docs and Drive connectors were not connected.
- Delivery to a real Google Drive, the ideas sheet, Canva (`/thumb-canva`, `/canva-visuals`).
- `/channel-analytics`, `/channel-upload`, `/channel-replies` with a real account: only the checks and the block without confirmation were tested.
- TikTok with an Apify key.
- Complete stickman videos: voice, scenes, contact sheets and one-second encodes were tested, never a whole video with music and judge.
- Complete videos in languages other than Italian: the voice was tested in all of them, plus one script in English.
- Linux. `--formato entrambi`.
- The non-Italian voices have not been listened to yet. The Italian one has: the test videos were listened to in full and the voice came out well made, though not very expressive. The plugin itself measures the audio but cannot hear it, so listen to every new video.
- `/edit-edits` with the real Edits app: only tested against a fake server that imitates it, based on what other open-source projects verified with versions 454 and 455.

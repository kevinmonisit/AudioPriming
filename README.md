# audioPrime Natural

Learning Spanish from real podcasts and videos. Two projects in one repo, sharing the step that turns a link into a transcript. **The whole plan is in [PLAN.md](PLAN.md).**

| Project | What it makes | Status |
|---|---|---|
| [**priming/**](priming/README.md) | **Primed episodes**: each natural chunk of Spanish is introduced by a short English line (the prime), then plays in the speaker's real voice. Published to a private feed you follow in Apple Podcasts. | Working |
| [**mining/**](PLAN.md#part-3-mining-cards-from-the-real-audio) | **Automatic mining**: finds the words and expressions in a source that are new to you, and turns them into Anki cards with the real audio. | 149 cards from three episodes, on a private website |

## How you use it

You work in Claude Code, in this folder, and just ask. The skills live at the top level (`.claude/skills/`) and know which project to run:

| You say | Skill | Project |
|---|---|---|
| Paste a link, "prime this" (optionally a clip or a level) | `prime-episode` | priming |
| "Delete the Lecumberri clip", "rename the spider story to La araña", "what's in my feed?" | `manage-library` | priming |
| "Make cards from this" | by hand, following [the steps](mining/tools/episode/README.md) | mining |
| "Do my card feedback" | by hand, following [these steps](mining/prompts/after-a-batch.md) | mining |

Anything that costs ElevenLabs credits is shown and confirmed first.

## Layout

```
.claude/skills/     the skills you talk to (top level for both projects)
shared/             link → transcript: intake, ad removal, Scribe transcription, credit ledger
priming/            primed episodes: chunker, primes, Kokoro voice, library and feed
mining/             Anki cards from real audio
  episodes/         one folder per episode: its words and cards
  tools/            the steps from transcript to cards; the known-words list
  prompts/          rules for reading, ranking and writing cards
  site/             the website and the Anki file maker
  docs/, history/   reviews; retired things
CLAUDE.md           start here if you're an AI agent
docs/decisions.md   the choices you've made and why, for both projects (read after PLAN.md)
GLOSSARY.md         the words we use
work/<slug>/        one folder per source, shared: transcript and primes are in git, audio stays local
library/            (local) the primed-episode library, mirrored to R2
```

Commands run from the repo root with `.venv/bin/python`, e.g. `.venv/bin/python shared/intake.py "<link>"`.

## Setup

```bash
brew install ffmpeg
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp secrets.example.env secrets.env   # then fill in ELEVENLABS_API_KEY (used for transcription)
```

`secrets.env` is git-ignored and must never be committed. Priming needs two more one-time steps (the Kokoro voice and Cloudflare login): see [priming/README.md](priming/README.md#setup).

## Tests

```bash
.venv/bin/python -m unittest discover -s shared/tests -t shared                # ad removal
python3 -m unittest discover -s priming/natural_interleave/tests -t priming     # chunker
```

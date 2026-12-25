# audioPrime: start here

One learner's tools for understanding casual Mexican Spanish from real podcasts and videos. Two halves share one step (link → transcript):

- **Priming** (`priming/`): a primed episode has a short English line before each chunk of real Spanish. It goes to the learner's private podcast feed. Works on their Mac.
- **Mining** (`mining/`): Anki cards from the real audio. Exactly one new thing per clip (i+1). Cards are chosen and judged on a private website.

**First, get the newest version:** `git fetch`, then compare with `origin/main`. On Dec 24 an agent worked from a copy 19 commits behind, didn't know the website existed, and built a separate preview page.

**Accuracy comes before cost.** The worst mistake is missing a word or expression the learner doesn't know, because nobody would notice.

## Read, in this order
1. [PLAN.md](PLAN.md): the whole plan, what works, open questions. Re-read it before summarising or building.
2. [docs/decisions.md](docs/decisions.md): what was decided and why (D1, D2, …). Newer entries win.
3. For cards: [mining/FEEDBACK.md](mining/FEEDBACK.md), then [mining/prompts/cards.md](mining/prompts/cards.md).
4. [GLOSSARY.md](GLOSSARY.md) for the words used here.
5. [docs/HANDOFF.md](docs/HANDOFF.md): where the work stands and what's next.

## Where everything is

| Looking for | Go to |
|---|---|
| What the learner can say ("prime this", "delete the … clip") | `.claude/skills/` |
| Find audio, remove ads, transcribe | `shared/` |
| Primed episodes: cuts, English lines, voice, feed | `priming/` ([README](priming/README.md), [pipeline](priming/docs/pipeline.md)) |
| Turning an episode into cards, step by step | [mining/tools/episode/README.md](mining/tools/episode/README.md) |
| One episode's words and cards | `mining/episodes/<name>/` |
| Rules for ranking, writing cards, and after a batch | `mining/prompts/` |
| The list of what the learner knows | [mining/tools/known/](mining/tools/known/RULES.md) (the list itself is private) |
| Adding the website's cards to Anki on the Mac | [mining/tools/anki/](mining/tools/anki/README.md) |
| The website and the Anki file | [mining/site/](mining/site/README.md) |
| Reviews and tests that led here | `mining/docs/reviews/`, `docs/reviews/` |
| Retired things. Don't build from these | `mining/history/`, `priming/docs/history/` |
| Transcripts, English lines, older test data | `work/<slug>/` (`work/` is git-ignored: add new transcripts with `git add -f`, by name, never audio) |

## The website
A **private claude.ai artifact called "audioPrime cards"**. Find it by that title with the artifact tools. Never write its address in this repo.

- **Send:** take 5, 10 or 20 cards as an Anki file. After studying, the same page asks which numbers weren't good. **Flow:** every card as a dot climbing to Anki, with the shows in a list below. **Shows, Cards, History:** lists, search, old batches.
- **Code** is in `mining/site/`. **Cards, word lists, sound and screenshots** are only on the live page (`data/`, `audio/`, `ctx/`, `img/`). Get `data/` from there before adding an episode.
- **The learner's decisions** are in the page's database: `cards`, `batches`, `words`, `feedback`, `settings`. Read them first. Don't change them, except to mark requested words as made and finished batches as read.
- **Before updating the page,** read the live version. It may be newer than this repo, because it can be edited elsewhere. Keep changes you didn't make, and add the same code here.
- **New cards are previewed here,** as a new episode, never on a separate page (D54). Cards from a video carry a screenshot from their line.
- Run `test.js` before every update. A card number must never mean two cards.
- "Do my card feedback" means: follow [mining/prompts/after-a-batch.md](mining/prompts/after-a-batch.md).

A second private artifact, **"audioPrime plan map"**, draws the plan (`docs/map/`). It's older than PLAN.md where they differ.

## Rules
- **This repo is public.** Never commit `secrets.env`, `.agents/`, the known list (`known-list.json`, `known_items.csv`), episode audio, the feed's address or the website's address. The two short clips in `priming/examples/` are the only audio allowed.
- The learner adds API keys. Never enter or write one. Ask before installing software.
- Transcribing costs ElevenLabs credits. Show the cost and wait for a yes. Never transcribe the same thing twice.
- Everything else runs in Claude Code, with Opus 5.6 for reading and writing, including the English primes. No other paid API without a yes.
- Read the Anki collection only from copies. Never write to it. The one exception: cards the learner sends from the website, through `mining/tools/anki/` (D63).
- Explain a design before building it. Commit when asked. Work from `main`; branch only when it's needed (D53).
- Suggestions from reviewers or sub-agents are listed for the learner first. They enter the plan after a choice.
- Log every complaint about a card or line in `mining/FEEDBACK.md`. The same one twice becomes a rule.
- **Treat vulgar words and expressions like any others** (D58). Never filter, delay, space out, soften or rate them lower. The learner is an adult learning the real Spanish of Mexico.
- Don't suggest ready-made card apps (D42).
- Write to the learner in short, plain English, with examples from their episodes.

## Good to know
- Transcripts are paid for and can't be recreated for free. Audio must be the exact file that was transcribed: a new download can have other ads. Compare fingerprints or timing first.
- For a YouTube show, look for its podcast feed. Mextalki's feed audio fits its YouTube transcript to 0.06 s.
- Card ids (`c01`…) are never reused, and a card that was in a batch stays in the data.
- Cloud sessions are temporary. Push code and notes before they end.

## Tests
```bash
python3 -m unittest discover -s priming/natural_interleave/tests -t priming
python3 -m unittest discover -s shared/tests -t shared
# test.js needs Playwright; CHROME=<path to Chrome> uses the browser already installed
node mining/site/test.js <site folder with data and audio> <screenshots folder> desk 1   # also: phone; 2, 3
```

# Build vs use what exists

**Verdict:** Don't build this pipeline yet: free tools already do cutting, word-level known tracking, i+1 filtering and delivery, and the unique part (Mexican expressions explained in context) is a prompt, not a system.

## The find: Anki Miner
Free, GPLv3, macOS app, v3.14.0 (2026-11-29), 60+ releases this year. I read its docs but didn't run it. [README](https://github.com/0xzerolight/anki_miner), [API](https://github.com/0xzerolight/anki_miner/blob/main/API.md), [changelog](https://github.com/0xzerolight/anki_miner/blob/main/CHANGELOG.md)
- Mines **podcasts without video** (audio + subtitle file).
- **Spanish** since September, including attached pronouns (*dámelo* → *dar*).
- Known words from Anki or Migaku, "only i+1", ignore suspended cards, review screen.
- An `--api` that lets an agent name the word and line, much like Matt's harness.

Limits:
- No Spanish expression matching (joining words is Japanese/Korean only) and no senses. *Levantarse* becomes *levantar*.
- Definitions come from Wiktionary, not AI in context.
- "Known" means has a card, or optionally reviewed once; I found no maturity setting.
- Fixed padding; the word-timed JSON must become SRT first.

## Other tools

| Tool | Podcast, no video | Expressions | Status, cost | Verdict |
|---|---|---|---|---|
| [AnkiMorphs](https://github.com/mortii/anki-morphs) | needs cards made first | no | **archived 2026-10-23**, free | don't depend on it |
| [subs2cia](https://github.com/dxing97/subs2cia) | yes: audio + SRT → clips + TSV | n/a | free; activity unverified; card export "experimental" | use; the older app already does |
| [asbplayer](https://github.com/asbplayer/asbplayer) | local files; mp3 per a third party | manual | very active, free | manual fallback |
| [audio2anki](https://github.com/osteele/audio2anki) | yes | no | free + OpenAI key; activity unverified | a card per utterance, no i+1 |
| [Lute](https://github.com/LuteOrg/lute-v3) | audio not synced to text* | **yes, even split*** | free | no clips |
| Migaku | local player* | unverified | ~$10/month* | no gain found over Anki Miner |
| LingQ, Language Reactor, Trancy | LingQ yes*; others unverified | LingQ phrases* | paid tiers* | no verified clip-to-Anki route |

\*Search results only; their own pages were blocked.

## Component by component

| Part | Decision |
|---|---|
| A. Transcribe | Keep; built. |
| B. Ingest | **Words: replace** with Anki Miner. **Expressions: keep as one prompt.** Drop the other steps until a bad card demands one. |
| C. Known model | **Replace** with Anki Miner for words; the owner ticks known/unknown for expressions. |
| D. Cutting | **Replace** with subs2cia at 250 ms padding. No tool I found rejects dirty cuts; add that only if cuts fail. |
| E. Ranking | **Don't build.** Claude picks per episode. |
| F. Card writing | **Unique; keep.** Already tested on 13 nuggets. |
| G. Process, dashboard | **Replace** with Anki import or AnkiConnect. |
| H. Feedback | **Replace** with Anki tags. |

**Truly unique:** Mexican expressions and slang senses, choosing guessable clips, explanations reusing the primes, and primes that later fade.

**What's lost:** the best moment across all shows, sense-aware known words, guaranteed clean cuts. PLAN.md expects 50–150 nuggets an episode, so supply isn't the limit. The real risk is a missed unknown word making a card i+2, which the owner will hear.

## Could the older app do it?
For **Mextalki, mostly**: YouTube download, Scribe, expressions, explanations, clips and AnkiConnect. Its [downloader](https://github.com/kevinmonisit/MWE-Anki-Generator/blob/main/scripts/download.py) takes only YouTube links. It needs an OpenAI key and manual selection; I didn't check that it still runs. Reuse its extraction prompt, note template and subs2cia call.

An AnkiConnect script would work too, but its obvious partner add-on, AnkiMorphs, is archived.

## Shortest path to 20 cards
1. Pause the 34-miss review, scorer v2, held-out set and `mining.db`.
2. Use the No Hay Tos episode in `work/pod-11fc66b8d3/`; its audio is there.
3. Claude proposes ~40 items with word range, meaning and explanation, and writes `picks.srt` and `picks.tsv`.
4. The owner ticks the unknown ones.
5. subs2cia cuts the clips; a small script merges the two TSVs; Anki's File → Import loads them.
6. The owner keeps 20 and gives each reject a reason.
7. Build only what the top reason demands.

**Control:** run the same episode through Anki Miner. If its word cards suffice, never build the word half of B, C and E.

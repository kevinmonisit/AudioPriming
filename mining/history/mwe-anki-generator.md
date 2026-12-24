# MWE Anki Generator: what it is and the ideas behind it

Source: https://github.com/kevinmonisit/MWE-Anki-Generator (read at commit `f74d1fa`, "multi-lemma source; hide-able videos").
Blog post the README links to: https://kevinmonisit.me/#/blog/language-part1

## In one sentence

An Electron desktop app that turns a Mexican-Spanish YouTube video into a study session: it transcribes the video, lets you select phrases you don't understand, has an LLM explain them in context, and sends them to Anki as cards with the original audio clip and a screenshot, while tracking which words and **multiword expressions (MWEs)** you already know.

## The core idea: the unit of learning is the chunk

The name says it. The project's bet is that for real colloquial speech the thing to learn is the **multiword expression**, not the single word. "Se me olvidó", "caer el veinte", "o sea", "a lo mejor", "pasarse de lanza" mean things that the words in them don't add up to. A word list can't teach these. So the app:

1. **Finds chunks automatically.** An LLM reads the transcript in batches of 20 sentences using a prompt based on the **PARSEME Shared Task** guidelines (the academic standard for annotating verbal MWEs): VID (verbal idiom), LVC.full / LVC.cause (light-verb constructions), VPC, IRV (inherently reflexive verbs), MVC (verb periphrases). It adds six categories of its own for Mexican speech: `mexicanismo`, `marcador_discursivo`, `locucion_adverbial`, `locucion_prepositiva`, `colocacion`, `expresion_fija`. It is told to lean toward including things in colloquial speech ("if a native says it as a unit, extract it") and to skip ser/estar + adjective combinations whose meaning is just the sum of the words.
2. **Normalizes them to dictionary form.** A second LLM pass maps each surface form to its citation form: "me di cuenta" → *darse cuenta*, "se me olvidó" → *olvidársele*, periphrases → *ir a + infinitivo*. It keeps Mexican forms rather than switching them to Spain's. This lets every instance you meet count toward one item (one *type* with many *instances*).
3. **Stores them in SQLite** (`mwe_types` ↔ `mwe_instances`) with a known/unknown flag per type, so the app builds a picture over time of which chunks you have and haven't learned.

`mwe-experiment/extract_mwes.py` is the Python prototype of this same pipeline. It was later moved into `src/main/mwe/`.

## Learning only from real, native input

Everything starts from authentic video, never from a textbook sentence:

- **Download:** yt-dlp. **Transcribe:** MLX Whisper on the Mac (Apple Silicon), or ElevenLabs Scribe as a paid alternative.
- **Synced transcript:** clickable lines that light up as the video plays, so you read and hear at the same time.
- **Cards keep the moment:** each card has the ffmpeg-cut audio of that exact line (via subs2cia, falling back to ffmpeg) and a screenshot from the video. This is the subs2srs idea: you review the *real voice* in the *real scene*, not text alone.

## Explanations in context, aimed at a learner

You select some text and click **Explain**. The prompt sends the selection, its sentence, and about 6 sentences on each side, and asks for:

- a short English explanation (under 100 words, "as though you're explaining it to a friend", no grammar jargon, slang explained directly, ending with what it means *here*);
- the same explanation in simple Mexican Spanish;
- an English translation of the whole line.

The point is meaning *in this moment of this conversation*, not a dictionary entry.

## Two kinds of card, two skills

| Note type | Front | Back | Trains |
|---|---|---|---|
| **Comprehension** ("vocab" deck) | Audio only | Sentence, the phrase, explanation in Spanish (English behind a toggle), context lines before/after, a toggle for the translation, screenshot | **Listening comprehension**: can you understand it by ear? |
| **Spanish Chunking Cloze** ("chunking" deck) | The sentence with the chunk blanked out, plus a 1–3 word English hint (from a cheap model) | Full sentence, audio, image | **Production**: can you come up with the chunk yourself? |

The front is deliberately audio-only, and the Spanish explanation comes before the English one: the design pushes you to stay in Spanish and to start from listening.

## Modeling what you already know

The second half of the app (the "Corpus" page) estimates your level so it can show only what's new:

- **Import your existing Anki decks.** It pulls the sentences from notes that aren't suspended (and handles Migaku's bracket-annotated lemma format), lemmatizes them, and records each lemma as *known* (`known_lemmas`). It can also mine MWEs from those decks for you to approve.
- **Lemmatize each new transcript** with spaCy (`es_core_news_md`), plus fixes for enclitics (*repítelo*, *vámonos*) and irregular imperatives (*pon*, *haz*, *di*) that spaCy gets wrong. There is also a GPT-based lemmatizer, and the two can be compared side by side ("multi-lemma source").
- **Score words** as `1.5 × Zipf frequency + log2(count in transcript + 1)`, so common words that come up a lot in *this* video float to the top.
- **Assign a CEFR level** from a Spanish CEFR list (`data/cefr_spanish.json`, built from ELELex). If a word isn't on it, the level is guessed from Zipf frequency (≥5 → A1 … <1 → C2).
- **Infer your level.** For each CEFR band it computes how much you cover: lemmas in your decks, plus words in the list more frequent than the 25th percentile of what you know. Your "floor" is the highest band where you cover at least 80%. Anything at or below your floor counts as known (`known_source: 'level'`), and anything in your decks counts as known (`known_source: 'deck'`).

What you're left with is close to **i+1 selection**: in any video, highlight only the lemmas and chunks just beyond what you already know.

## Smaller pieces

- **API cost tracking** for each call (OpenAI by tokens, ElevenLabs by seconds of audio), shown live in the UI.
- **Speech analysis** (still in progress): transcribe a whole YouTube playlist (e.g. recordings of the user speaking) and run a "correction" or "parent" analysis prompt on it. The prompts are still placeholders.
- **Standalone Python scripts** from before the app existed: `make_subs2srs.py`, `make_apkg.py`, `build_custom_deck.py`, `playlist_transcribe.py`.

## Architecture at a glance

```
YouTube URL
  └─ yt-dlp → MLX Whisper / ElevenLabs → video.srt          (scripts/download.py)
       └─ Electron renderer: video + synced transcript
            ├─ select → OpenAI explain (EN + ES + translation) → Card (saved per video)
            │     └─ Export → AnkiConnect: Comprehension note + optional Cloze note
            │                 (audio clip + screenshot via subs2cia/ffmpeg)
            ├─ MWE panel → extract (PARSEME prompt) → normalize → SQLite types/instances
            └─ Lemma panel → spaCy/GPT lemmas → Zipf + CEFR → known vs. new
Anki decks ──(AnkiConnect)──► known_lemmas / MWEs ──► CEFR coverage → level floor
```

Stack: Electron + TypeScript + esbuild + Tailwind; better-sqlite3; Python subprocesses for spaCy, wordfreq, Whisper and genanki; OpenAI (`gpt-5.4` for explanations and extraction, `gpt-5.4-mini` for cloze hints); AnkiConnect.

## The essence, condensed

1. **Authentic input:** learn from real Mexican Spanish video, not made-up examples.
2. **Chunks over words:** multiword expressions, classified by a real linguistic taxonomy (PARSEME + Mexican extensions), are the main unit.
3. **Meaning in context:** the LLM explains what a phrase means *in this scene*, simply, in Spanish first.
4. **Keep the moment:** every card carries the original audio and image (the subs2srs tradition).
5. **Listening first, then production:** audio-front comprehension cards, then cloze cards that make you come up with the chunk.
6. **Know what you know:** your existing Anki decks plus frequency and CEFR data form a model of what you know, so only new material (i+1) stands out.

## How it relates to audioPrime-natural

Both projects come from the same belief: comprehensible, authentic audio, organized around natural chunks. MWE-Anki-Generator works at the level of **one phrase, studied actively** (select, explain, flashcard). audioPrime works at the level of **a whole episode, absorbed passively** (primed listening). The MWE taxonomy and the known/unknown model could feed into priming: deciding which chunks in an episode deserve a gloss.

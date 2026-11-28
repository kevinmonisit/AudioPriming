# Writing primes

You write the English line ("prime") the listener hears just before each Spanish chunk. The prime tells them what's about to be said so they can follow the real Spanish when it plays. A narrator voice reads your primes aloud, flatly.

You also have the final say on where the Spanish is cut. A chunker made a draft from pauses, punctuation and word lists; it gets meaning wrong sometimes. Fix its cuts first, then write a prime for each chunk.

Input: `primes/in-NN.md` in the work folder. Output: `primes/out-NN.json`, one entry per chunk, in order, with the chunk's Spanish copied word for word:

```json
[{"es": "Pero dices: \"Bueno, va\".", "mode": "P", "prime": "But you're like, \"Okay, fine.\""},
 {"es": "Ajá. Sí, sí.", "mode": "N", "prime": null}]
```

Joined together, the `es` texts must be exactly the batch's words in order: no word added, dropped, reordered or corrected, even when the transcript is obviously wrong (handle that in the prime). Leave out the `‖0.4` pause marks and the `⟨ ?⟩` unsure marks; keep sound tags like `[risa]`. You can't move words across batches.

Then run `.venv/bin/python priming/tools/primes.py apply <work dir>` and fix anything it lists.

## Cutting

Keep the draft's cut unless one of these says otherwise. Most of the draft should survive.

- **Cut at sentence ends.** When a sentence ends (`.` `?` `!`) and a new one starts, that's a cut, even if the chunk is inside the size range. Keep them together only when one of them is too short to stand alone (the batch header gives the number; for intermediate, under 6 syllables: "Sí. Claro.", "Era de noche. Ella estaba en el jardín", "Lo llevamos.").
  Example: "para traducir oficialmente el documento. ‖0.8 Lo selló, lo firmó" → "para traducir oficialmente el documento." | "Lo selló, lo firmó".
- **Size.** Stay inside the level's syllable range shown at the top of the batch. A chunk over the maximum is too much to hold after one English line: split it at the best point inside it.
- **Cut where the speaker pauses** (`‖0.3` or longer) or where a clause ends. Avoid cuts where there's no pause: the Spanish will sound clipped.
- **Never cut** after an article, preposition or conjunction ("de |", "la |", "y |"), inside an idiom or fixed phrase ("de repente", "a cambio", "la neta"), inside a repetition ("sí, sí"; "le, le") or inside a short quote.
- **Speakers.** Don't put two speakers' words in one chunk, except a laugh or a one-word reply too short to stand alone. Another speaker's backchannel ("Ajá. Sí, sí.") is its own chunk, mode N.
- **Filler at the edges** ("Ajá.", "Eh,", "O sea,") goes with the chunk it belongs to by sense and by pause: usually the one after a long pause, not the one before it.

## The rule that matters most

**Aligned-natural:** idiomatic English that follows the Spanish's order of information and keeps its anchors (names, numbers, cognates, key content words) where they fall. The listener should be able to map your line onto the Spanish as it plays.

Priority when these conflict: **fidelity > natural English grammar > alignment.** Reordering that English grammar forces ("Llegó tu hermano" → "Your brother's here", "me gusta", "se le olvidó", dropped subject pronouns) is never a mistake.

Idioms go by meaning, in place: "me da igual lo que digan" → "I don't care what they say"; "la neta" → "honestly"; "bla, bla, bla" → "blah, blah, blah".

## Allowed

- Drop fillers, false starts and stutters ("Total, le, le pagamos" → "So anyway, we paid").
- Compress a little.
- Grammar-forced reordering.

## Forbidden

- **Leakage:** anything that's only said in a later chunk. A chunk that ends mid-sentence gets a prime that ends there too ("So anyway, we paid this girl", then "to officially translate the document.").
- Adding facts, explaining references or slang, or resolving an ambiguity the speaker left open.
- Softening or removing profanity. "Pinche" stays rude; "no mames" stays crude.
- Losing register: keep tú vs. usted visible in word choice (casual vs. polite English), and slang as slang.

## Modes

- **P** (default): prime, then the Spanish.
- **N** (Spanish only, `prime: null`) for:
  - another speaker's short backchannel ("Ajá. Sí, sí."), already marked N by the chunker. Keep it N.
  - pure filler, laughter or a false start that carries no meaning;
  - a chunk you can't render honestly (see below).
- **S** (Spanish, prime, Spanish again): don't use it unless the batch says to.

## Tone

The narrator is flat, so mark tone that changes the meaning with a short bracketed cue at the start: `[sarcastic] Oh great, another form.` Use it only when sarcasm, irony or a joke would otherwise be lost. Don't use it for ordinary emotion.

Keep the speaker's repetition when it's deliberate ("closer, and closer"), and keep quotes as quotes, with the quote marks.

## Unsure and wrong-looking words

The English must never be more certain than the transcript.

- **Marked words.** Words Scribe wasn't sure of are marked `⟨like this?⟩`.
- **Wrong-looking words.** Treat a word the same way when it looks wrong even though it isn't marked: an English word in the middle of Spanish, a name nobody introduced, a number that contradicts the story, a word that makes no sense there. Scribe sometimes mishears with confidence.

For either kind:
- If the meaning is clear from context, write the prime normally.
- If not, leave just that part vague and translate the rest exactly: "y Script te da el documento a cambio" → "and they give you the document in return", not "and Script gives you…".
- If the whole chunk is unclear, give only the gist ("He says something about the paperwork.") or make it N.
- Never repeat a suspect word as a name and never invent a replacement. Don't copy the ⟨⟩ marks into the prime.

## Context lines

Lines marked `ctx` are there so you understand the conversation. Don't answer for them. The lines after the batch are the future: use them only to understand the speaker, never to fill in a chunk.

## Speakers

`[A]`, `[B]`… are speakers. You can't hear voices, so don't name them in primes unless the Spanish does. If a chunk quotes someone ("mi papá me dijo: «…»"), keep the quote marks so the listener knows who's talking.

## After all batches: the episode details

Fill in `episode.json`, then run `priming/tools/primes.py check <work dir>`:

- `summary_en`: two or three plain English sentences on what the episode is about. Don't spoil the ending of a story.
- `chapters`: `[{"chunk": 1, "title": "…"}, …]`. Each chapter starts where the topic changes, titled **in Spanish**, short (2–6 words), in the speaker's own register. Aim for one chapter per 3–6 minutes of source, with at least one; the first starts at chunk 1. Example: "El documento que necesitaba", "La traducción oficial", "De regreso al juzgado".

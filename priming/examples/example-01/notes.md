# Example 01 — "La araña" (95 s kids' horror story)

Source: youtube.com/watch?v=Ndvu2fBQsvQ (Cuentos Medio de Miedo). Transcript from the earlier ElevenLabs run.
**Made by hand, following plan v3's rules.** Settings: intermediate level (8–22 syllables, target 14), mode P (English → Spanish) everywhere.

> Limit: the saved transcript only has timings per subtitle block, not per word, so cut points here use meaning and punctuation plus the block gaps. Real pause data would come from a new transcription.

## What you'd hear

Intro music trimmed to ~1.5 s, then:

| # | 🇬🇧 English prime | 🇪🇸 Spanish chunk | Syl. | Why the cut is here |
|---|---|---|---|---|
| 1 | It was night, and she was out in the garden. | Era de noche. Ella estaba en el jardín | 14 | "Era de noche" alone (5) is too short; joined with the next sentence, which is the same scene |
| 2 | And everything was really dark. | y todo estaba muy oscuro. | 10 | Sentence end |
| 3 | Suddenly, a huge spider started coming down from a tree, | De repente, una enorme araña comenzó a bajar de un árbol, | 22 | At the maximum; the whole sentence (30) would be too long |
| 4 | hanging from its web, | colgando desde su tela, | 8 | ⚠ Judgment call: short, and a fragment, but it's a complete descriptive phrase |
| 5 | and she realized it was going to land right on top of her. | y ella se dio cuenta que iba a caer justo sobre ella. | 19 | Sentence end |
| 6 | She tried to move, but she couldn't. | Se quiso mover y no pudo. | 9 | Sentence end, and a dramatic beat |
| 7 | Had she frozen with fear? | ¿Se habría paralizado del miedo? | 12 | Question; its own beat |
| 8 | The spider kept coming down. It was black and hairy. | La araña seguía bajando. Era negra y peluda. | 17 | Two short sentences, same image, joined |
| 9 | The horrible spider came closer, and closer, | La horrible araña se fue acercando, acercando | 17 | Keeps the repetition: the rhythm *is* the meaning |
| 10 | and she stayed frozen, not knowing what to do. | y ella seguía inmóvil sin saber qué hacer. | 15 | Sentence end |
| 11 | Until the horrible spider landed right on her. | Hasta que la horrible araña se paró sobre ella. | 17 | Sentence end; a real 1.3 s pause follows |
| 12 | She didn't know what to do. She couldn't scream. | No sabía qué hacer. No pudo gritar. | 12 | Two short sentences joined |
| 13 | Then she thought, and said to herself: | Entonces pensó y se dijo a sí misma: | 13 | The colon sets up the quote |
| 14 | "What do I care? I'm just a flower in the garden anyway." | «¿Qué me importa? Si total, yo solo soy una flor en el jardín». | 19 | The punchline |

Outro music trimmed.

## Choices I made that you might disagree with

**A. The twist gets spoiled.** In English-first mode, chunk 14's English gives away "I'm just a flower" before you hear it in Spanish. Options:
- (a) Keep it. Understanding comes first.
- (b) Play the punchline Spanish-first: Spanish → English → Spanish.
- (c) Give a gist prime only ("She says something to herself…") and let the Spanish deliver it.

**B. How close the English stays to the Spanish.** Chunk 14 three ways:
- *Aligned (used above):* "What do I care? I'm just a flower in the garden anyway."
- *Looser and more natural:* "Eh, whatever. I'm only a flower."
- *Gist:* "She shrugs it off — she's just a flower."

**C. "Si total"** is colloquial ("anyway / after all"). I rendered it as "anyway" at the end, which is natural English but moves it away from where it sits in the Spanish.

**D. Chunk 4 is a short fragment** (8 syllables). The alternative is one long 30-syllable chunk for chunks 3 and 4 together.

**E. Repetition kept.** "acercando, acercando" → "closer, and closer". A smoother translation would drop it.

**F. Joined short sentences** (chunks 1, 8, 12) vs. giving each its own prime.

## Audio version (Nov 26)
Files in this folder:
- `example-01-prime-first.mp3` (1:52): every chunk English → Spanish.
- `example-01-sandwich-ending.mp3` (1:57): the same, except the punchline is Spanish → English → Spanish (choice A, option b).
- `chunks.json` / `chunks-sandwich-ending.json`: the chunk plan for each version. They differ only in the last chunk's mode.

Rebuild with `.venv/bin/python priming/tools/build_example.py priming/examples/example-01 [chunks file]`.

How it was made:
- **Word timings:** ElevenLabs Scribe, saved in `scribe.json`.
- **Voice:** English by **George** (ElevenLabs Flash v2.5), with neighbouring lines passed in for smoother intonation.
- **Spanish cuts:** at real word boundaries, with 15 ms fades.
- **Gaps:** 0.3 s before each Spanish chunk and 0.6 s after it.
- **Loudness:** the English is matched to the Spanish, then set 1 dB quieter. The whole mix is at podcast loudness (−16 LUFS).
- **Background sounds:** the two moans in the recording stay with the chunk they follow.

What the real timings showed about this hand-made chunking:
- **Chunk 3 / 4 (árbol | colgando):** a 0.12 s gap, weak. The real pause (0.62 s) is after "tela", so the algorithm would likely merge 3 and 4.
- **Chunk 1:** a 0.8 s pause after "noche." and 0.5 s inside "Ella … estaba". Strong pauses I didn't use.
- **"De repente,":** a 0.56 s pause follows. A natural cut point, or at least a natural breath.

Plan questions this answered:
- ElevenLabs Scribe *does* return per-word confidence (`logprob`).
- Flash v2.5 *does* accept `previous_text` / `next_text`.

Practical finding:
- **Free ElevenLabs plans can't use library voices via the API.** The app's saved voice, Rachel, fails with "402 paid_plan_required". Standard voices (George, Sarah, Jessica, Alice) work.

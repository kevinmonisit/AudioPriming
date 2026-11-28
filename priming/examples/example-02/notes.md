# Example 02 — Mextalki podcast, 8:02–8:43

Source: youtube.com/watch?v=pgHs7-tnTbI, "cheleando con Mextalki" #192 (La Prisión Lecumberri). Two hosts, casual Mexican Spanish.
Audio: `example-02.mp3` (1:08).

**New compared with Example 01:**
- the chunking used **real word timings and pauses**
- the transcript has **two speakers**
- the audio is at podcast loudness
- built with the reusable `priming/tools/build_example.py`

**Range:** you asked for 8:00–8:45. I trimmed to the nearest natural boundaries. 8:00 lands mid-laugh, and 8:45 lands mid-sentence ("Dile: Oye, y para…").

**Story:** speaker 1 needed an officially translated document for a court case, paid someone to translate and stamp it, and went back to the courthouse. Their dad's take: "Honestly, I think he wants money" (a hint at a bribe).

| # | Speaker | 🇬🇧 English prime | 🇪🇸 Spanish chunk | Why the cut is here |
|---|---|---|---|---|
| 1 | Host B | But you see, you kind of have to give them a document, | Pero ves que tienes, tienes como que darle un documento | Clause end; the false start "tienes, tienes" is dropped from the English |
| 2 | Host B | and they give you the document in return. | y Script te da el documento a cambio. | **Gist:** "Script" is only 52% confident, so the English doesn't name it |
| 3 | Host A | *(Spanish only)* | Ajá. Sí, sí, va, no sé. | The other host's backchannel; no prime |
| 4 | Host B | Well, that's where I found it. | Bueno, yo lo encontré ahí. | 1.7 s pause before it |
| 5 | Host B | I didn't find it on the official website of blah, blah, blah. | No lo encontré en la página oficial de bla, bla, bla, bla. | 2.6 s pause after it |
| 6 | Host B | But you're like, "Okay, fine." | Pero dices: «Bueno, va». | Short (7 syllables), but a 1.3 s pause follows |
| 7 | Host B | So anyway, we paid this girl | Total, le, le pagamos a una morra | ⚠ Weak cut: no pause before "para" |
| 8 | Host B | to officially translate the document. | para traducir oficialmente el documento. | Joined with 7 it would be 27 syllables, over the 22 maximum |
| 9 | Host B | She stamped it, signed it, everything. | Lo selló, lo firmó, todo. | Pauses on both sides |
| 10 | Host B | We took it in. Today we went back to the courthouse, | Lo llevamos. Hoy fuimos de regreso al juzgado | "Lo llevamos" alone is only 4 syllables |
| 11 | Host B | and before that, my dad told me: | y antes de esto mi papá me dijo: | Sets up the quote |
| 12 | Host B | "Honestly, I think he wants money." | «La neta, yo creo que quiere dinero». | The punchline; a 1.3 s pause sits inside it |

## Choices you might disagree with
**A. Slang.**
- *morra* → "this girl" (casual).
- *la neta* → "honestly". A more Mexican-flavoured option is "for real".
- *va* → "fine".
- Should slang be explained, or just matched in tone?

**B. The bribe is implied, not stated.** "He wants money" keeps it implicit, like the speaker. "He wants a bribe" would be clearer but explains more than the speaker said.

**C. Backchannels in Spanish only** (chunk 3). Or should the English cover them ("Uh-huh, yeah, okay")?

**D. One narrator for both hosts.** George speaks every prime. Host A's line has no prime, so it doesn't matter here, but in a real back-and-forth: one English voice, or one per host?

**E. False starts dropped** ("tienes, tienes", "le, le"). The English is cleaner than the Spanish.

**F. Long pauses kept inside chunks.** The 1.3 s pause in "La neta, … yo creo" stays, because it's comic timing.

## Transcription note
"Script" (0:07.5) is probably a mistranscription of something else. This is exactly the case the plan's confidence rule is for.

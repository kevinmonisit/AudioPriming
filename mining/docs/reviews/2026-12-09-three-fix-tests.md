# Three fixes, tested on the gold set (2026-12-09)

These are the fixes the adversarial panel ([report](2026-12-09-adversarial-panel.md)) proposed for sense-key drift, basic expressions flooding the ranking, and silent false-knowns. Each was tested on the 10 gold batches (`work/ingest-gold-v3/`). The scripts and outputs are in `work/sense-tests/` (gitignored).

## Test 1: sense keys from a menu

**Setup:**
- The ingest prompt gets a list of existing senses with IDs: 48 lemmas, 50 senses, taken from the gold keys after merging 3 duplicates.
- Sonnet (medium) must answer `null` (basic), an ID, or `new: …`. It never writes its own key text for a listed word.
- 10 `claude -p` calls. The menu added ~1.5k input tokens per call.

| | Without menu | With menu |
|---|---|---|
| Same key as gold, where both gave a sense | 39 / 84 (46%) | **110 / 110 (100%)** |
| Gold sense missed (no sense given) | 28 | **2** (*espero* = hope, *míralo* = consider) |
| Keys drifting inside the run (*mano/bro* vs *mano/buddy*) | 4 lemmas | **0** |
| Basic use given a special sense | n/a | 15, mostly where gold itself is inconsistent (*pinche* = damn, *pasar* = happen) |

**Format:** one batch (b03) missed one word, which the format check would catch and retry.

**Caveat (important):** the menu was built from the same batches it was tested on. That shows the **mechanism works**: Sonnet always picks an ID and never rewords one. But it overstates how many senses get **found**: the menu also hinted which words have special senses. A fair test of recall needs a menu built from other episodes.

## Test 2: which expressions can block and become cards

**Rules tested:**
- Only these kinds can block or become cards: idioms, verbs whose meaning shifts with *se*, verb + particle, *mexicanismos*, discourse markers, set phrases and locuciones.
- Periphrases (*ir a + inf*), light-verb phrases and collocations never block.
- A general list of ~100 beginner (A1–A2) constructions is treated as known (`work/sense-tests/a1a2-seed.txt`).

| | Before | After |
|---|---|---|
| Expression nuggets | 146 | 75 |
| Lines (of 300) with 0 / 1 / 2+ unknown expressions | 132 / 115 / 53 | **220 / 71 / 9** |

**Top of the ranking:**
- **Before:** *ir a + inf*, *o sea*, *poder + inf*, *tener que + inf*, *lo que*, *ya no*, *estar + gerundio*, *hasta que*…
- **After:** *no mames*, *quedarle*, *ante los ojos de*, *forjarse*, *igual y*, *la neta*, *por decir algo*, *punto débil*, *a huevo*…

**Caveat:** the seed list was written after seeing the gold's expressions, so a few entries fit these batches (*de x para y*, *por ciento*). The real seed should come from a published A1–A2 list.

## Test 3: silent false-knowns per 1,000 words

**What counts:**
- a gold special sense that the run missed, where the plain word looks known because it appears in a mature card in your Anki Spanish decks;
- a cognate flag gold doesn't have, on a word not in your Anki.

**What "known" means here:** the word appears anywhere in a mature card of your Spanish decks, conjugation deck excluded. That's generous, so this is an upper bound.

| | Without menu | With menu |
|---|---|---|
| Missed special sense | 23 (9.6 / 1,000) | 2 (0.8) |
| Extra cognate flag | 6 (2.5 / 1,000) | 3 (1.3) |
| **Total** | **12.2 / 1,000** | **2.1 / 1,000** (target was < 5) |

**What remains:** *traducida*, *crimi--* (a cut-off word), *indocumentados*. The cognate rule (a cognate passes only in its sentence, never becomes known for good) would cover them.

**Caveat:** same as Test 1. The sense part of the drop is partly the menu hinting at these words.

## What this means

- **D32 (the menu):** keep it. Sonnet copies IDs perfectly, so keys stop drifting.
- **The blocking table and beginner seed:** keep them. Lines with two or more unknown expressions, which can never be i+1, drop from 53 to 9.
- **False-knowns:** a large drop. The real size depends on a fair recall test.

**Still to do:**
- Test 1 with a menu from other episodes.
- Replace the seed with a published A1–A2 list.
- Clean up the gold's inconsistent senses (*pinche*, *pasar*).

## Fair version of Test 1 (Dec 10)

**Setup:** the menu was built without the test batches' own senses.
- **A seed list:** 260 Mexican and Latin American senses, written by a subagent that saw no project data.
- **Plus the gold senses from the other show only.** The Lecumberri batches got a menu with Radio Ambulante's senses, and the reverse.
- **Coverage:** the menu covered 12 of 25 special-sense words in Lecumberri and 7 of 23 in Radio Ambulante.
- **Size:** ~280 senses, adding ~6k input tokens per call.

| | No menu | Fair menu |
|---|---|---|
| Special senses found, word in the menu | 29 / 41 | 26 / 41 |
| Special senses found, word not in the menu | 55 / 71 | 52 / 71 |
| Words in the menu answered with an ID | n/a | **45 / 45** (10 wrote it inside the key, `coyote/S118`; code can read both) |
| Words with more than one key | 4 | 3, all words **not** in the menu (*mano*, *cagado*, *peso*) |
| Silent false-knowns per 1,000 words | 12.2 | 12.6 |

**What it shows:**
- **The menu fixes consistency, not recall.** Every listed word gets the same ID every time. The remaining drift is in words the menu doesn't yet have, which is what the same-or-new check (step 6) and a growing table cover.
- **The earlier drop in false-knowns came from the leaked hints, not the menu.** Without the hints, Sonnet finds the same share of special senses as before (~73%).
- **Listing a sense doesn't make Sonnet use it.** *papel* = paperwork, *sacar* = obtain (a document), *parar* = pull over, *jalar* = smuggle and *mirar* were all in the menu and still labelled basic.

**What the misses are (34):**
- **Paperwork and police senses:** *forma*, *papeles*, *sacar*, *migración* ×4, *federales*.
- **Slang and markers:** *che*, *Total*, *Ahuevo*, *INE*.
- **Debatable gold labels:** *pasar* = happen ×4, *esperar* = hope, *mirar*, *más* = rather, *medio* = means. Many of these are arguably basic meanings.

So part of the 12.6 is the answer key being too strict. Your review of the 34 would settle the real rate.

**Format problems with the longer prompt:**
- b06 came back broken: no expressions, and one context word labelled.
- Three batches skipped one word each.
- b09 took ~170k tokens in two turns, against ~25k for the others.

The format check would catch the first two. The b09 cost spike needs watching.

**Next fix to try for false-knowns: a targeted yes/no question.**
- **When:** for every word whose lemma has a special sense in the table but which ingest labelled basic.
- **Question:** "in this sentence, does *papeles* mean paper, or documents/paperwork?"
- **Who answers:** the Decisions API or Haiku. A narrow choice between two meanings is easier than spotting the sense during full annotation.
- **Test:** the same 10 batches. Count how many of the 34 it recovers, and how many basic uses it wrongly flips.

## The targeted yes/no sense check (Dec 16)

**Setup:**
- **When it fires:** a word labelled basic in the fair run whose lemma has special senses in that show's table (the blind seed plus the other show's gold).
- **The question:** Haiku gets the sentence with the word in bold and the listed special meanings, and answers "basic" or an ID.
- **Size:** 190 questions in 2 `claude -p` calls, ~40k input and ~6k output tokens each.

| | Result |
|---|---|
| Misses the check can reach (lemma has a special sense in the table) | 14 of 34 |
| Recovered | **1 of 14** (*jalando*) |
| Basic uses flipped to a special sense | **32 of 176** |

**Why it barely recovers anything:** Haiku agreed with Sonnet on 13 of the 14. Read in context, most of them are basic, or close enough that a learner wouldn't misunderstand:
- *pasar* = happen / go through (×6);
- *mirar* = see / consider;
- *parar* = stop, for "pull over";
- *medio* = means;
- *papeles* = papers.

So these misses are mostly **the answer key being stricter than the prompt's own test**: "would someone who knows only the first meaning misunderstand this line?"

**Why it flips so much:** the blind seed list has senses that the ingest prompt says never to give:
- *bueno* / *pues* = well (12);
- *mira* = listen (5);
- *bien* = very (7);
- *este* = um.

Nearly all 32 flips come from these conflicting seed entries, not from Haiku misjudging. The rest are borderline (*igual* = maybe, *puro* = only) or belong to an expression (*a huevo*).

**What this means:**
- **Don't add the targeted check.** It costs calls and mostly re-asks a question Sonnet already answered reasonably.
- **The measured rate of 12.6 false-knowns per 1,000 words is inflated.** About 13 of the 34 misses are debatable gold labels. Of the other 20, which no table entry covered, some are real: *che*, *Total* = so anyway, *INE*, *Ahuevo*, *forma* = form, *federales*. Others are borderline cognates: *migración* = the immigration authorities works much like English "immigration".
- **The seed list must follow the ingest rules.** Drop function uses (*bueno*, *pues*, *bien*, *mira*, *este*) before it's used anywhere.
- **The real lever is coverage of the senses table:** regional slang and acronyms (*che*, *INE*), and paperwork and police senses. That means a better seed, plus the table growing with each episode. A second pass doesn't help.

**Before more engineering:** you review the 34 misses (keep or drop each gold sense). That gives the true false-known rate, which this test shows is lower than measured.

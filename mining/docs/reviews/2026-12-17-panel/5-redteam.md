# Red team: ingest prompt, untested failure modes, held-out data

Ranked by expected damage to accuracy. Gold isn't reachable here, so nothing is re-scored.

## A. Prompt defects (ranked)

**1. The sense test has no fixed baseline, and the lists override it with no stated precedence.** The prompt says "first dictionary meaning". card-algorithm.md:72 says "most common dictionary sense". The panel says "basic sense". Dictionary order is historical (RAE *pasar* 1 = "llevar de un lugar a otro"; *pues* 1 = causal "since"), so an annotator applying the test literally gives *pasar*=happen and *pues*=well a sense. An annotator applying the "don't" list does not. That explains the *pasar*/*bueno* split in gold and the 32 Haiku flips (Dec 16).
Fix: replace the test with: "*Basic meanings* are every meaning a B1 learner meets in a textbook, not only the first one (*pasar* = pass, happen, spend time; *mirar* = look, watch; *papel* = paper, role). Give a sense only for a meaning outside these. **The two lists below override this test.**" Also carve out *¿bueno?* = hello (phone). Structural fix: the D32 menu stores a `basic:` field per lemma, so this becomes a lookup.

**2. *pinche* is contradicted inside the prompt.** The "only slang meaning" exemption covers *chido*, *cuate*, *chamba*. *pinche* is not on it, and its basic meaning is kitchen hand, so the test says to give a sense. But the flags section gives "*pinche* → `vulgar`" as the worked example, which implies no sense. Fix: add *pinche* to the exemption list explicitly ("*pinche*, *güey*, *chido*: flag register, no sense"), and give a second example with both a sense and a flag.

**3. "A false friend usually also needs a sense" contradicts the sense test.** *decepcionado* = disappointed **is** its basic meaning, so the test says null. Fix: "Flag `false_friend` only. Give a sense only if the meaning is also non-basic."

**4. Item = lemma + POS (PLAN:60), but POS for discourse words is unspecified.** *bueno*, *pues*, *este*, *mira*, *¿no?* and *nada* each have 2–3 defensible UD tags, so the same item splits across runs. Participles are also unruled (*cagado*/*casado*: ADJ+participle or VERB+infinitive?). Diminutives too (*ahorita* vs *ahora*, *poquito*). Fix: a short convention table. Discourse uses → INTJ. Participle after *estar*/*ser* or a noun → ADJ, lemma = masc. sg. participle. A diminutive is its own lemma only when lexicalised (*ahorita*); otherwise use the base word.

**5. Spelling variants split items.** *ahuevo* (one token) must be a word sense, but *a huevo* must be an expression: same item, two representations, depending on how Scribe spaced it. The same goes for *wey/güey/guey*, *pos/pus*→*pues*, *'ta*→*estar*, *nomás*/*no más*. Fix: "A single token that is a fused spelling of an expression (*ahuevo*, *alomejor*, *osea*) is listed in `expressions` with one word number and the expression's usual form." Add a normalisation table, and exempt this case in `score_ingest.py`'s single-word check.

**6. Expression boundary rules are underspecified.** Concretely:
- "Collocations" vs "free combinations": collocation F1 is 36–66 and they never block. **Drop `colocacion` from ingest** (cheaper, and removes the largest source of disagreement).
- *estar* + slang adjective (*estar cagado*): Dec 5 asked for a decision; the prompt still doesn't give one. Fix: "*estar* + adjective is never an expression; *estar de* + X with a shifted meaning is (*estar de pinche*)."
- Nesting: the prompt lists both *ni modo* and *ya ni modo* as examples. Say "list both".
- Grammatical words that gold lists generously (*lo que*, *ya no*, *por qué*, *hasta que*) are all A1-seeded known. Put them on a closed "never list" line.
- `IRV` lumps *casarse* (no meaning shift) with *irse*/*quedarse* (shifted). Test 2 blocks on "meaning shifts with *se*", so the category cannot carry that. Split it into `IRV_shift` / `IRV_plain`.
- Placeholders are inconsistent (*tomarle el pelo a alguien* vs *echarle ganas*). Rule: none except `+ infinitivo/gerundio`.

**7. The cognate direction is unstated.** A cognate flag means "always known", which makes it the silent-false-known path. Add: "If unsure, don't flag `cognate`. Never flag `cognate` on a word that has a sense."

**8. `regional` is relative to nothing.** For a learner of Mexican Spanish, *güey* is "regional", and so is *pisto*/*che*. Fix: put the speakers' country in the batch header (`gold_batches.py` label), and define `regional` as "not understood across most of Latin America".

**9. Mention scope:** "every word that's part of the mention" is ambiguous for *la palabra cuate*. Say: "only the word(s) being talked about, never *palabra*, *significa*, *como*."

## B. Untested failure modes

| Mode | Current behaviour | Fix |
|---|---|---|
| Cut-off words (*crimi--*, *co-*) | gets a real lemma; became a false-known in Test 3 | POS X, lemma as written, new flag `truncated`: never known, never a nugget |
| Restarts (*le echó, eh, le echó ganas*) | unclear which *le echó* is part | "only the completed instance; the abandoned start is not part" |
| Scribe mishearings | "label what's written", a real lemma, so it becomes a rare-looking nugget | add `suspect` (the panel already proposed it; it's not in the prompt) |
| Code-switching | `english` is **not scored** (`FLAGS` in score_ingest.py omits it), yet English counts as known | lemma = the English word, POS X; adapted loans (*checar*, *troca*) are Spanish; score `english` and `number` |
| Speaker overlap | diarisation interleaves backchannels inside an expression | "words from another speaker are never part of an expression" |
| Proper nouns | multiword names (*Estados Unidos*, *La Bestia*); capitalised mishearings flagged `name` silently drop | multiword names aren't expressions; don't infer `name` from capitals |
| Numbers | digit lemma unspecified; *dos mil nueve* as expression? | lemma = token as written; multiword numbers aren't expressions |
| Non-Mexican speakers | voseo lemmas OK, but *che*/*pisto* are missed (Dec 16) | header country; seed per region |
| Very long lines | batches are 30 lines, not N words; b09 hit 170k tokens; 4 batches dropped a word | cap batches by word count (~350) |
| Batch-edge expressions | context lines are unnumbered, so an expression crossing the edge is listed partially (wrong clip span) or not at all | number context-after words as "may be included in an expression, never annotated"; dedupe at save |
| Format check | step 3 "built" lives in `work/ingest-gold/check.py`, which is **gitignored**: untestable here and not backed up | commit it to `mining/tools/` |
| Scorer | sense is scored by presence, not key (still true in code) | score menu IDs |

## C. Held-out data

**Yes, add a fresh held-out set; keep the old gold as a dev/regression set.** The A1–A2 seed, the menu's "other show" senses and three prompt revisions were all fitted on gold-v3. The gold itself is unreviewed Opus output, labelled with the same prompt, so it shares Opus's blind spots and these ambiguities.

Shape:
- ~4,500 words (15 batches). Special senses run ~4.7 per 100 words, so ~200 senses gives recall ±6 pts.
- Speech mix: 60% casual multi-speaker Mexican chat (not Lecumberri), 15% northern/popular-class spontaneous speech, 10% vlog with code-switching, 15% non-Mexican Latin American.
- Must include Scribe output so mishearings are real.
- Labels: Opus + Sonnet, independently. The user adjudicates **only the disagreements** on senses, slang expressions and cognate/false-friend flags.
- Frozen before any seed or menu edit. Old gold never contributes to its menu.

**Verified source (reachable now):** PRESEEA Monterrey, 108 semi-directed interviews (2007–08), ~1M words of human transcription. They're balanced by sex, age and education, with real *pos*, *este*, *nomás* and cut-offs (*co-*).
- Repo: https://github.com/Fredin/El-Habla-de-Monterrey (folder `TEXT/`)
- e.g. https://raw.githubusercontent.com/Fredin/El-Habla-de-Monterrey/master/TEXT/MONR_H11_HMP001.txt (HTTP 200, 48,722 bytes, UTF-8 with BOM)

Caveats:
- It's interviews, not podcast chat, and northern speech.
- The MIT licence covers the repo's code; the transcripts are PRESEEA/UANL's (research use, cite them).
- Headers contain speakers' real names: strip them, keep the data in `work/`, never commit it.
- The conventions (`/`, `//`, `<risas>`) must be converted into Scribe-like lines.
- Bonus: its audio (preseea.uah.es, desktop only) run through Scribe gives ground truth for `suspect`.

**Code-switching probe:** https://raw.githubusercontent.com/vsoto/crowdsourced_bangor/master/herring1.cha.conll (HTTP 200). This is Miami Bangor with per-token `eng`/`spa` tags and UD POS, a ready key for the `english` flag. The speech is Miami/Caribbean, not Mexican. Licence: cite the corpus and Soto & Hirschberg 2017 (TalkBank CC BY-NC-SA).

**Testable here without gold:**
1. A ~40-line probe file with assertions (one per failure mode above).
2. 3× Sonnet self-agreement on PRESEEA batches. Tokens where runs disagree locate prompt ambiguity directly.
3. Fuzzing the format check with malformed JSON.

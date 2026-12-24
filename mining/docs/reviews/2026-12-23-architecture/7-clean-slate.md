# Clean-slate design: cards from podcast audio

## What the two transcripts show
- **Candidates are plentiful.** I found about 40 worthwhile expressions in the first episode. Review time is the limit.
- **Known words hide unknown meanings.** *Espectaculares* means billboards, *luego* means "sometimes", *bote* means jail. *Pedo* appears 13 times: *buen pedo*, *en pedos*, *al pedo*.
- **Confidence scores miss errors.** *No Hay Dos* (the show is No Hay Tos), *salario por medio* and *pinche visco* are wrong, yet score almost perfectly.
- **Cutting is hard.** Only 38% of sentences have 150 ms of quiet on both sides, and word times hide crosstalk.
- **Expressions rarely repeat.** About a fifth of the 50 or so I searched for occur in both episodes.

## 1. Components

| Component | Who | Failure without it |
|---|---|---|
| **Clean transcript**: joins sentences split by "Mhm"; drops intro, sponsors and closing song | Code | Fragments and song lyrics become cards |
| **Finder**: reads the whole episode plus the learner's Anki fronts; proposes about 30 expressions by word position, each with its meaning *here* | Claude | Word lists skip *luego* and split *dar el gatazo* |
| **Checker**: a fresh Claude writes its own meaning without seeing the first, and flags Spanish that looks misheard. Disagreements are looked up or dropped | Claude | Confident wrong slang |
| **Published transcript**: this show sells one with slang explained; it overrules both the transcript and Claude | Learner buys, code compares | Nobody else in the loop can catch a plausible error |
| **Clip cutter**: cuts at real silence, evens volume, rejects clips over 8 seconds | Code | Chopped words |
| **Ear check**: a local page plays each clip *before* showing text. Buttons: *Got it*, *Missed just this*, *Lost the whole line*, *Something's wrong*. A box adds anything the finder missed | Learner, 10 minutes | Cards for things already understood, or lines too hard to learn from |
| **Anki sender**: only *Missed just this* becomes a card, at most 10 per episode | Code | Review pile-up |
| **Log**: one file of every answer | Code | Repeats, and no evidence |

The ear check is the centre. It replaces any model of what the learner knows.

**Card front:** audio only. **Back:** the line with the expression in bold, its meaning here, one usage note, and replay.

## 2. Build order
1. **Cutter and Anki sender.** Claude proposes 10 expressions from one episode in chat; the learner approves them. *In hand: 10 real cards. **First study happens here**, before anything else is built.*
2. **Checker and published transcript.** Recheck those 10, then do the second episode. *In hand: about 20 checked cards and a first error rate.*
3. **Ear-check page and log.** *In hand: cards chosen by ear.*
4. **One command per episode**, including the clean transcript step. *In hand: the weekly routine.*
5. **Day-14 review.** Decide what to add, if anything.

## 3. Left out, and what would bring it back

| Left out | Add it when |
|---|---|
| Known-word model | Over half of clips are *Got it* |
| Scoring or ranking formula | Ear check regularly exceeds 10 minutes |
| Database of meanings across episodes | The same meaning gets carded twice, more than once |
| Test set, model comparisons | The log can't settle a prompt change |
| Second transcription engine | A show without a published transcript has over 1 wrong line in 20 |
| Several clips per card | A carded expression is missed elsewhere |

## 4. Working within two weeks?
- **Accuracy:** a Mexican tutor checks every card, about 40. Pass: at most 2 wrong.
- **Choice:** at least 8 of 30 clips are *Missed just this*.
- **Habit:** no ear check skipped, and under 10% of cards deleted.
- **Transfer:** hold back three *Missed* expressions per episode at random. When any carded or held-back expression recurs, play it unannounced in the ear check. Carded ones should be caught more often. Small numbers make this a hint, not proof.

If accuracy fails, stop adding cards and fix the checker.

## 5. Riskiest assumptions
1. **Learning a clip teaches the expression.** They may only memorise that recording, and with few repeats, two weeks may not reveal it.
2. **Plausible errors get caught.** Claude can't hear the audio, both Claude passes share blind spots, and the learner is intermediate. The published transcript covers this show only.

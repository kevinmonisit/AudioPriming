# audioPrime mining: architecture brief for review (2026-12-23)

## Goal
One learner, listening to 1–3 podcast episodes a week (casual Mexican Spanish), gets Anki cards made from real audio clips of those episodes. Each clip should contain exactly one thing they don't know (i+1). They want accurate, high-quality cards. Usage cost is not a concern. Runs in Claude Code on a Pro plan. The learner has ~3,700 mature Spanish Anki cards.

## The planned architecture
A. Transcribe (ElevenLabs Scribe, word times) — BUILT, shared with the priming project
B. Ingest: 1 build prompt → 2 annotate every word (lemma, sense, flags) and list every multiword expression → 3 format check → 4 second independent pass + Opus ruling → 5 ruling/disputes → 6 sense same-or-new check → 7 save to mining.db → 8 rate items 1–5. Steps 2–3 prototyped, the rest designed only.
C. Known model: Anki mature cards + one-time triage of ~150 items + marks + CEFR floor. Designed; Anki copy investigated.
D. Candidates: cut points from waveform → all spans → hard filters → quality formula. Designed.
E. Ranking on page load: value formula (recurrence, expression bonus, level, recency) × quality. Designed.
F. Card writing: Claude writes from the top candidates, keeps ~15 ready. Tested on 13 nuggets in a side-by-side; no pipeline.
G. Delivery: always-running local process + dashboard (Send, Shows, Cards, History...) → AnkiConnect. Designed.
H. Feedback: dud reasons → FEEDBACK.md → rules. Designed; the log is empty.

## Where the current fixes fit (all in B, or in measuring B)
- 34-miss review: learner marks 34 disputed senses keep/drop, to learn the true sense-miss rate. (measures B2)
- Scorer v2: score only card-worthy expressions, check form/type/sense, count skipped words. (measures B2)
- Prompt fixes: one definition of "basic", spelling normalisation, never-list, new flags. (B2)
- Seed list / senses menu or "no keys at ingest" design. (B2, B6)
- Second pass + ruling. (B4–5)
- Held-out set (~930 unused lines + 2 No Hay Tos episodes being transcribed), new answer key pooled from Opus x2 + Sonnet x2, learner settles 40–150 disagreements. (measures B)
- Compare 4 step-4 variants and 2 sense designs, then pick models.

## The owner's own roadmap (from their handoff note)
1. Settle the 34 misses. 2. Fix the seed list. 3. Walking skeleton: one episode → mining.db → a few real cards in Anki. 4. A 4–6 week trial.

## State today
- Mining design work started 2026-11-28. Cards made: 0. mining.db: doesn't exist. Mining code: 3 gold-set tools (357 lines) and one prompt. Mining docs + decision log: ~29,000 words.
- 33 decisions. Two earlier panels (2026-12-09 and 2026-12-17). Measured: Sonnet vs an Opus key: expressions P92/R81; senses P72/R75; Opus vs itself F1 91.

## Files (repo /home/user/AudioPriming; read-only for you)
mining/PLAN.md, mining/docs/card-algorithm.md, docs/decisions.md, mining/docs/reviews/*.md, mining/prompts/ingest.md,
work/ingest-gold-v3/ (gold, runs), work/sense-tests/ (tests, review-34-misses.md, a1a2-seed.txt), work/model-compare/,
work/pgHs7-tnTbI-000_3000/ (Mextalki Lecumberri: scribe.json, chunks.json, primes/, episode.json), work/pod-8d624124a2/ (Radio Ambulante). No audio and no Anki data here.

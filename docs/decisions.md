# Decision log

A living record of the choices you've made across both projects, and my best guess at why. It's for you to look back on and see how your thinking moves, and for me to keep later work in step with your taste.

**It is not a rulebook.** An entry says what you chose at the time, not what must always be done. When there's a good reason to try something else, I can propose it; I'll name the entry I'm departing from and why, and if you agree, that becomes a new entry.

**How it's kept**
- Entries are summaries in my own words, not quotes.
- "Why" is inferred unless you told me; correct it when it's wrong.
- Every entry carries a status: **current**, **open** (not settled), **revised by Dn** (partly changed) or **replaced by Dn**. Old entries are never deleted, only re-marked, so the history stays readable.
- When a new decision conflicts with an older one, both entries are marked and the change is written up in [Where your thinking changed](#where-your-thinking-changed), including tensions that aren't resolved yet.

---

## Where things stand now

The whole plan for both projects: [PLAN.md](../PLAN.md).

**Priming**
- English prime before each Spanish chunk (D1, open), in natural English that keeps the Spanish order of ideas (D2, open on how loose).
- Code drafts the cuts; Claude makes the final ones, cutting at sentence ends and staying vague on words that look misheard (D3, D14). Spanish cut padding stays as is (D19).
- Voice: Kokoro Fenrir, local and free (D16).
- One command from link to episode (D8), with a cost check first and no half-finished episodes (D12).
- One private podcast feed with chapters (D9, D13). The library is managed by asking Claude; no website (D15).
- Podcast ads removed by comparing two downloads, plus the transcript for what's left (D17).

**Mining**
- Lives in `mining/`, sharing intake and transcription with priming through `shared/` (D18).
- Opus reads each episode once, listing every word and expression with its meaning in that line (D28, D35). Everything runs in Claude Code; no API (D29, D35).
- What's new to you is decided by meaning, against a list made from your Anki cards (D37). Suspended cards are ignored (D27).
- What to learn first: a four-level scale judged by Claude from written criteria, slang included (D34).
- A private website gives you 5, 10 or 20 cards as an Anki file. You study first, then judge by card number (D36, D46). Dark, with a Flow page (D50).
- A similar form is its own item, never hidden: *y cacho* and *y cachito* are separate (D44).
- One card type, with the audio on the front (D27).
- Cards from a video show a screenshot from their line, with the text and on the Anki back (D54).
- Real cards come before better measuring (D39). No ready-made card apps (D42).

**Across both**
- Plan before building (D6). Each project stays isolated from the rest of the app (D5).

---

## Where your thinking changed

Contradictions and reversals, newest first. Each says what moved and what seems to have driven it.

**What decides what you learn first (points formula → D31 → D34)**
A points formula with official language levels (CEFR) came first, then your own 1–5 rating, then the four-level scale. Each step got simpler and closer to your question: how often would you hear this? Your early wish for expressions to weigh a bit more survives as a tie-breaker inside a level. The region tag from the 1–5 rating is now only a note on the card.

**How meanings are kept apart (D32 → D37)**
Fixed labels like *mano/bro* kept drifting between readers, and hours went into making them agree. Plain meanings compared by reading them did the same job without the labels.

**One reading pass or two (D30 → D33 → D35)**
A second model's review, then a second Claude pass, then one pass, because the second pass added 1 of 180 items and you already had that one. To be checked once more on the second episode.

**Better measuring or real cards (Dec 5–17 → D39)**
Weeks went into scoring how well episodes are read. You asked whether this was a rabbit hole, and the answer was to make real cards.

**Private or public (handoff rule → D41)**
Your Anki collection was never to leave your Mac. On Dec 23 you chose to push the card text with everything else, and said a public repo is fine. Your known list still stays out.

**Who writes things: Claude Code or the API? (D7 → D20, D21, D24–D26 → D29 → D33, D35) — back to Claude Code, settled**
D7 said primes are written in Claude Code, not through the API, to avoid per-token bills. Mining then moved ingest (D21) and card writing (D24–D26) to the API, and added OpenAI for quick checks (D20). On Dec 5 you moved ingest back to Claude Code on the Pro plan (D29), once a real measurement showed an hour-long episode would cost several dollars at API prices. So the principle seems to be "subscription over per-token bills, unless a step really needs to run unattended". **Settled on Dec 24 (D33, D35, D36):** everything is in Claude Code, the Decisions API is out, and there is no unattended top-up; you ask for the next batch.

**Card models (D24 → D25 → D26)**
Opus at ~3¢ a card felt too expensive; Haiku was to be used if good enough; a blind test showed it missed the warnings that matter most (vulgarity, regional meanings), so Sonnet. Cheaper won until quality on the important cases was at stake.

**How many cards to make, and when (D22 → D23 → D24 → D36)**
First a ready buffer of 40–50 (D22), then every i+1 card made up front per source (D23), then a review panel showed up-front writing was slow, went stale after feedback, and locked in worse spans, so now candidates up front and cards on demand (D24). You went from "a buffer" to "everything" and landed in between. On Dec 24 the automatic top-up went too (D36): you ask for the next cards.

**Where the Decisions API is used (D20 → D21 → D33)**
Chosen for the first parsing layer, then moved to mining time once a single Sonnet pass replaced the whole layered ingest. Simplicity beat the cheaper multi-step design. On Dec 17 it left the pipeline (D33). On Dec 23 you came back to it for one job: rechecking words that were skipped as known. That is on hold until the first 20 cards, and would send the word and its short meaning to OpenAI.

**Websites (D10 → D15, and D22) — a deliberate split, worth watching**
D10 planned a management site; D15 dropped it, since rename and delete by asking Claude was enough. D22 then brought a website back for mining. These don't strictly conflict (managing a library vs. looking at cards before they go to Anki), but the leaning against "another place that can change things" from D15 may come up again as the dashboard grows.

**Voice: realism vs. cost (D4 → D16)**
ElevenLabs was chosen for realism. Once it was clear it was the main cost per episode, a tuned free local voice was close enough. You accepted a slightly less punchy sound to remove the cost.

**Feeds: per show → one (D10 → D13 → D15)**
Per-show feeds were planned, then dropped for one feed with shows as labels on a website, then the website itself went. Each step removed friction or machinery.

**Chunking: algorithm → judgment (D3 → D14)**
D3 put the cuts in a cost function. After hearing real output, the misses were about meaning, so Claude now makes the final cuts and the algorithm only drafts. Not a reversal of the goal (natural cuts), but of who achieves it.

**Cut padding: priming and mining differ on purpose (D19)**
Mining gets a grow-to-silence cutter; priming keeps fixed pads because the early cuts weren't audible in context. Not a contradiction, but the two projects now cut audio differently.

### Patterns I see (inferred)
- **Less machinery wins** when the extra parts only save a little (D13, D15, D16, D21).
- **Judgment over tuning:** where an algorithm's misses are about meaning, you move the decision to Claude rather than tune weights (D14, D17's transcript step).
- **Cheap until it matters:** you push costs down hard, but not on the parts you notice (D26).
- **Hear it, then decide:** most settled choices came after listening to or seeing a real example (D16, D19, D26), and two that haven't had one are still open (D1, D2).

---

## Log

### D1 — English comes before the Spanish (Nov 17) · **open**
- **Decided:** each Spanish chunk is preceded by its English prime.
- **Why (inferred):** you want to understand the Spanish as it plays, not work it out afterward.
- **Changes:** English → Spanish is the main mode. A review panel worried English first lets you stop processing the Spanish, so the default waits on a comprehension test on you.

### D2 — Natural translations, not one-to-one (Nov 17) · **open**
- **Decided:** primes are idiomatic English, not word-for-word.
- **Why (inferred):** literal translations sound stilted and pull attention to the English wording instead of the meaning.
- **Changes:** "aligned-natural" primes: idiomatic, but following the Spanish order of information. Open: how far from literal to go (Example 01, B).

### D3 — Chunking follows the speech, not a fixed count (Nov 17) · **revised by D14**
- **Decided:** chunk lengths follow the speaker's rhythm, not a set size.
- **Why (inferred):** fixed sizes cut through phrases and sound robotic.
- **Changes:** cut points chosen by a cost function over pauses, punctuation, clauses and idioms, across the whole file. D14 made this a draft only.

### D4 — Realistic voices (Nov 17) · **replaced by D16**
- **Decided:** the English voice should sound human.
- **Why (inferred):** robotic TTS tires you over long listens and makes the English stand out.
- **Changes:** ElevenLabs instead of Piper.

### D5 — Isolated module (Nov 17) · **current; the connection to the old app is no longer planned**
- **Decided:** the new work lives apart from the main app.
- **Why (inferred):** the app is in maintenance mode; you want to iterate freely without breaking it or being blocked by it.
- **Changes:** a standalone package with one adapter into the app.

### D6 — Plan first, then build (Nov 17) · **current**
- **Decided:** shape the idea in plans and examples before code.
- **Why (inferred):** code locks in choices before you've settled them.
- **Changes:** examples first, implementation on your go-ahead.

### D7 — Claude Code writes the primes, not the API (Nov 26) · **current for priming; see "Who writes things"**
- **Decided:** prime writing happens in this session.
- **Why (inferred):** no per-token bill on top of the subscription, and the same Claude that learned your rules writes the primes.
- **Changes:** long episodes are batched (one helper per section) to fit usage limits. The API is an optional fallback.

### D8 — One repeatable command: link in, episode out (Nov 26) · **current**
- **Decided:** you give a link; everything else is handled.
- **Why (inferred):** the hand-made examples proved the idea; now you want daily use without walking through steps.
- **Changes:** one workflow: fetch, transcribe, chunk, prime, build, publish.

### D9 — A podcast app that remembers your place, with chapters (Nov 26) · **current**
- **Decided:** episodes go to a private podcast feed, not loose MP3s.
- **Why (inferred):** episodes are long and heard in pieces; a player that loses your place makes them unusable.
- **Changes:** private feed on Cloudflare R2 at an unguessable address; chapter markers.

### D10 — Shows, episodes and a management site (Nov 26) · **revised by D13 and D15**
- **Decided:** one show per channel or podcast; episodes titled with the source's Spanish title; Spanish topic chapters; recipe and source description in the notes; a site to rename and delete; YouTube thumbnail as art.
- **Why (inferred):** you want a real library, organised the way you think about it (by channel), and in Spanish wherever the content is.
- **Changes:** show notes = source link, English summary, recipe, chapters; full ES/EN text on the episode page; same-level re-makes replace. The per-show feeds went in D13, the site in D15.

### D11 — Spotify links via public feeds (Nov 26) · **current**
- **Decided:** Spotify links should work, falling back to YouTube.
- **Why (inferred):** Spotify is where you find podcasts.
- **Changes:** oEmbed → Apple directory → public RSS → episode by title (ADR 0002), else YouTube, else say it can't be done.

### D12 — Confirm cost, track credits, no partial episodes (Nov 26) · **current, but the credit check doesn't work yet: the price per minute was never filled in**
- **Decided:** you see the cost before every paid run; credits are tracked; if they're short, no episode.
- **Why (inferred):** ElevenLabs is the one real cost and you don't want surprises or half-built episodes.
- **Changes:** cost confirmation, a local credit ledger, Intermediate as the default level. Since D16 this covers transcription only.

### D13 — One feed for everything (Nov 26) · **current; site part replaced by D15**
- **Decided:** one feed; shows become labels.
- **Why (inferred):** following a feed per channel is friction; in the player you just want one list.
- **Changes:** a single "audioPrime" feed; show is a label, grouped on the site. Replaces D10's per-show feeds.

### D14 — Claude makes the final cuts from the chunker's draft (Nov 26) · **current**
- **Decided:** Claude adjusts the chunker's cuts; cut at sentence ends; stay vague on words that look misheard; no per-episode transcript corrections.
- **Why (inferred):** the first automatic episode's misses were about meaning, which you heard and the algorithm didn't. You'd rather the tool get there itself than tune weights or hand-fix transcripts.
- **Changes:** the chunker ([chunking.md](../priming/docs/chunking.md)) drafts; the prime writer may move, split or merge cuts within its batch, copying the Spanish exactly. Code checks coverage and flags oversized or two-sentence chunks. A suspicious word gets a vague prime, never a guess.

### D15 — No website: manage the library by asking Claude (Nov 27) · **current**
- **Decided:** drop the site; rename and delete by naming an episode loosely, with Claude confirming the match.
- **Why (inferred):** the site's only jobs were rename and delete, and a second place that changes the library would push the master copy into Cloudflare for two buttons.
- **Changes:** site and its plan dropped. The Mac's `library/` is the master, mirrored to R2. `library.py` gains find, rename, delete; the `manage-library` skill uses them. Renames survive re-makes.

### D16 — English voice: Kokoro Fenrir, local and free (Nov 27) · **current; replaces D4**
- **Decided:** after comparing against ElevenLabs, a tuned Kokoro Fenrir.
- **Why (inferred):** ElevenLabs was the main cost per episode. Plain Kokoro was duller; light tuning closed most of the gap, and Fenrir was your favourite.
- **Changes:** Kokoro (`am_fenrir`, speed 1.08) plus a tuning filter by default; `--voice elevenlabs` stays an option. ElevenLabs still transcribes.

### D17 — Remove inserted ads by comparing two downloads (Nov 27) · **current**
- **Decided:** find ads robustly without an ad library; then, for ads both downloads share, use the transcript.
- **Why (inferred):** hosts insert different ads per download, which costs transcription credits and ends up in the episode. What differs between two copies is the ad.
- **Changes:** `shared/deads.py` aligns two downloads and cuts what matches nowhere, with checks against the feed's length; leftover shared ads are found in the transcript and their chunks dropped. Details in [pipeline.md §1b](../priming/docs/pipeline.md). Deferred: an ad library, host-read ads, SponsorBlock, a third download.

### D18 — Two projects in one repo: priming and mining (Nov 28) · **current**
- **Decided:** split priming and mining (originally "MWE") into folders, keeping skills and shared docs at the top.
- **Why (inferred):** mining will be as big as priming, but you want one place to talk to without knowing which project a request belongs to.
- **Changes:** `priming/`, `mining/`, and `shared/` for link → transcript. A source is transcribed once in `work/<slug>/`.

### D19 — Priming's Spanish cuts stay as they are (Nov 28) · **current**
- **Decided:** after listening to current vs. extended cut ends, no change.
- **Why (inferred):** about a third of ends cut ~90 ms early, but with the next prime right after, it isn't audible enough to matter.
- **Changes:** fixed pads stay. The grow-to-silence cutter is for mining, where a sentence plays alone.

### D20 — Quick decisions go to OpenAI's Decisions API (Nov 28) · **replaced by D33**
- **Decided:** the Decisions API, over Jev and Haiku, for quick typed decisions.
- **Why (inferred):** available now, gives probabilities (a dial for what goes to a bigger model), batches hundreds of questions per call, costs a fraction of a cent.
- **Changes:** needs `OPENAI_API_KEY`. An exception to D7 for quick decisions only, kept behind a small interface so others can be compared later. D21 moved it from ingest to mining time.

### D21 — No spaCy: one Sonnet pass parses each source, via the API (Nov 28) · **current; "via the API" revised by D29, model by D35**
- **Decided:** the simpler, more practical route: drop spaCy and the layered ingest.
- **Why (inferred):** a few cents per episode is worth one step that runs by itself; spaCy handled casual Mexican speech poorly.
- **Changes:** Sonnet through the API returns every lemma and expression per batch as fixed JSON (~20–30¢ per 30 minutes). Decisions API moves to mining time.

### D22 — Send cards in batches from a dashboard; duds improve the next ones (Nov 28) · **current; buffer part replaced by D23/D24, where it runs by D36**
- **Decided:** see the top 5 cards, uncheck any, send to Anki, repeat as often as you like; see which shows they come from; explain duds and have card-making learn from them.
- **Why (inferred):** you want to see each card before it reaches Anki and set your own pace, and you expect the system to learn from corrections.
- **Changes:** a **Send** page with a show funnel, one-click removal reasons, and a Send button. All dud feedback goes into [FEEDBACK.md](../mining/FEEDBACK.md); patterns become rules in `mining/prompts/cards.md`; dud rate tracked per batch. A website for mining, despite D15.

### D23 — Make every i+1 card when a source comes in (Nov 28) · **replaced by D24**
- **Decided:** no fixed buffer; make all of a source's i+1 cards, however many; shows as sorted lists merged on the Send page.
- **Why (inferred):** a buffer is bookkeeping; a source has its own natural number of good cards.
- **Changes:** per-show heaps with a k-way merge, each card re-checked before showing.

### D24 — Candidates up front, cards written to keep ~15 ready (Nov 29) · **current in idea; no top-up process for now (D36)**
- **Decided:** accept the review panel's fixes, including this change to D23.
- **Why:** writing every card up front took 45–90 minutes of Claude per episode, went stale after feedback, and let the first source claim an item a later source did better ([review](../mining/docs/reviews/2026-11-29-card-algorithm-panel.md) §3).
- **Changes:** every i+1 span is kept as a scored candidate; the Send page re-ranks all of them against what you currently know, keeping the best per item-sense across sources; cards are written only to keep ~15 ready. The per-show view becomes a filter. Details: [card-algorithm.md](../mining/history/card-algorithm.md).

### D25 — Haiku if good enough, else Sonnet; not Opus (Nov 29) · **replaced by D26**
- **Decided:** ~3¢ a card is too much; test Haiku, fall back to Sonnet.
- **Why:** card writing is short and grounded; Opus mostly paid for re-sending the same instructions.
- **Changes:** 5 cards per call with cached instructions; primes reused for primed sources; a blind Haiku-vs-Sonnet test; Opus only redoes flagged duds.

### D26 — Sonnet writes the cards (Dec 2) · **replaced by D35**
- **Decided:** Sonnet, after the blind test.
- **Why:** Sonnet won 6 of 13, Haiku none, 7 ties. Haiku's misses were the ones that matter most (vulgarity, a meaning-changing gloss, regional meanings). The cost difference is about $2 a month. ([write-up](../mining/docs/reviews/2026-12-02-haiku-vs-sonnet.md))
- **Changes:** Sonnet via the API (~0.6¢ a card), batched and cached. Opus only for flagged duds. Haiku may be re-tested once writers get dictionary entries.

### D27 — No cloze cards for now; suspended Anki cards are ignored (Dec 2) · **current**
- **Decided:** drop cloze cards; skip suspended cards when reading Anki.
- **Why (inferred):** one card type keeps v1 simple; a suspended card isn't being studied, so it says nothing about what you know.
- **Changes:** one note type, the audio-front listening card. Suspended cards never make an item known or count as its active card. Suspending a mined card is still logged as a possible dud.

### D28 — Ingest lists every multiword expression, however basic (Dec 5) · **current**
- **Decided:** expressions are a listing task: every multiword expression and grammatical construction (*por qué*, *a veces*, *poder + infinitivo* as well as *de plano*). Whether one matters is decided by the known-words model, not by ingest.
- **Why:** the old rule ("a meaning you couldn't predict from its parts") was a judgment call. Opus and Sonnet split on basic items like *por qué*, and real ones got dropped along with them. You sided with listing everything.
- **Changes:** `mining/prompts/ingest.md` rewritten to match. The gold set's expressions, which Opus labelled inclusively, stay the reference.

### D29 — Ingest runs in Claude Code on the Pro plan, not through the API (Dec 5) · **current; revises D21; model settled by D35; since Dec 24 by helper agents in the session, not separate command-line calls**
- **Decided:** ingest runs as headless `claude -p` calls under your subscription. The answer key and the model being tested always get exactly the same prompt.
- **Why:** measured per batch, an hour-long episode is ~$8.5 at Opus API prices and ~$2–4 at Sonnet's. On Pro there's no bill, only usage allowance. You also caught that the first answer key had an extra instruction Sonnet never saw, which made the comparison unfair.
- **Changes:** one lean call per batch (~16k tokens, against ~64k for a subagent). Still open: Sonnet (F1 86 vs Opus, about a third of the allowance) or Opus (more thorough). Also open: what share of a 5-hour window one episode takes.

### D30 — A second model reviews ingest, Claude rules, one round (Dec 7) · **replaced by D35 (one pass, blind check of finished cards)**
- **Proposed:** your idea. A second opinion from the OpenAI Decisions API (which you call Jev). It answers typed questions with probabilities and can't write a free list. So code proposes possible missed expressions (pieces of known expressions close together, unlisted word groups), and the API answers "is this an expression here?" for each. Claude then accepts or rejects each flag against the prompt's rules. Anything still disputed after one round goes to you.
- **Why:** every score so far is Opus graded by Opus, and only a different model or a human can find its blind spots. One round, because a back-and-forth costs each time and may never settle.
- **Changes:** none yet. Test it on the 10 gold batches first. Unknowns:
  - how well the Decisions API handles Spanish;
  - whether code-proposed candidates catch enough of what Claude misses, or a chat model is needed for an open review;
  - whether it runs on every episode or only on the answer key.

### D31 — Rate each new item 1–5 for how common it is, with a region (Dec 7) · **replaced by D34**
- **Proposed:** your idea. The Decisions API rates each new item-sense once, as one of 1–5 with probabilities: 5 = daily in casual Mexican speech, down to 1 = a one-off. It also tags a region (Mexico / Latin America / general / Spain).
- **Why (inferred):** while the library is small, recurrence across your sources can't rank anything. Frequency lists don't cover expressions or slang.
- **Changes:** none yet. Its weight in the nugget value is still to be set. Test it by having two models rate the same ~200 items.

### D32 — One shared list of sense keys; merge only when sure (Dec 7) · **replaced by D37**
- **Proposed:** sense keys (`fresa/posh`) come from a `senses` table that ingest is shown and must reuse. The Decisions API checks any new key (Haiku as fallback) for a word that already has senses, by comparing example sentences, and a merge happens only above a high probability threshold. Merged keys become aliases.
- **Why:** free-written keys would split one meaning into several (`fresa/posh` vs `fresa/snobby`), so learning one wouldn't count for the other. A wrong merge is worse than a wrong split, because it hides a meaning you don't know.
- **Changes:** none yet. Test the check on ~50 same/different sentence pairs from the gold set.

### D33 — The Decisions API leaves the pipeline (Dec 17) · **current; replaces D20; its second reading pass is revised by D35, its ratings by D34, its sense checks by D37**
- **Decided:** no OpenAI Decisions API in ingest or mining. It may still be used as an extra, non-Claude voter when building a new answer key, as a testing tool only.
- **Why:** it can only judge candidates, never find what was missed; it came third of three in a test of usefulness ratings, but narrowly (0.87 against Haiku's 0.89 and Sonnet's 0.93, compared with Opus), and that test never asked it about word meanings; and its one advantage, cost, doesn't matter at 1–3 episodes a week, which also keeps everything in Claude Code. Recommended by the Dec 17 adversarial panel.
- **Changes:** step 4 becomes a second independent Claude pass, with a Claude ruling on items where the two differ (D30); sense checks (D32) and ratings (D31) are done by Claude; the guessability check moves into the card writer's clip choice. The Dec 17 tests that were to settle which model does each were never run; D35 settled it. `OPENAI_API_KEY` is no longer needed (revoke the key that was pasted in chat).

### D34 — One four-level scale decides what to learn first, and Claude judges it (Dec 24) · **current; replaces D31 and the CEFR "level fit"**
- **Decided:** use CEFR's idea (some things come first) without its word lists. Every new word or expression, slang included, gets a level from 1 (Core, heard every day) to 4 (Rare), for its meaning in casual Mexican Spanish. Claude rates it, following a written set of criteria.
- **Why:** you pointed out that slang like *güey* matters even though no official list ranks it. Counting across your episodes can't rank anything yet, with so few of them.
- **Changes:** criteria, anchors and first ratings in [mining/prompts/ranking.md](../mining/prompts/ranking.md). Order is level, then easier clip, then variety. Real counts take over after about 10 episodes. The old value formula (recurrence 55%, expression 20%, level 15%, recency 10%) is not used.

### D35 — Opus does all the reading and card writing, inside Claude Code, in one pass (Dec 24) · **current; replaces D26 and D30, settles D29**
- **Decided:** Opus for parsing your Anki cards, reading episodes and writing cards. Nothing goes through the API; only transcription is paid.
- **Why:** you put accuracy first and do 1–3 episodes a week, so the allowance isn't a limit.
- **Changes:** one reading pass per episode, because a second pass added 1 of 180 items on the first one (to be checked once more). Finished cards are checked blind by a fresh Opus. This also ends the back-and-forth over API or Claude Code for card writing.

### D36 — The website is a private online page, and Anki gets a file (Dec 24) · **current; revises D22 and D24; revised by D46**
- **Decided:** build the planned website now and learn from how you use it. Home page: the top 5 cards across your shows.
- **Why:** it has to work with your Mac off, so it can't be a program on your Mac.
- **Changes:** no always-running process and no automatic top-up. Cards reach Anki as a file you open; sending through AnkiConnect from your Mac may come later. You turned down replacing parts of this with existing apps.

### D37 — Meanings are written out and compared, with no fixed sense labels (Dec 24) · **current; replaces D32**
- **Decided:** each item is stored as root form + plain meaning + example line, and compared by meaning. Unsure counts as new.
- **Why:** labels drifted (*mano/bro*, *mano/buddy*) and only matter if you match on them. Hiding a meaning you don't know is worse than showing one you do.
- **Changes:** your known list has one row per meaning on each card (3,725 rows for 2,829 different items). The shared label list comes back only if duplicates or wrongly skipped meanings show up.

### D38 — Bury: a good line whose audio is too hard for now (Dec 24) · **current**
- **Decided:** a third choice between keeping and rejecting. No card is made, and the word isn't marked known.
- **Why (inferred):** a line can be worth learning before your ear is ready for it, and rejecting it would lose it.
- **Changes:** buried items return when a clearer clip turns up or when you ask. Many buried cards are a sign that the clips are too fast.

### D39 — Real cards before better measuring (Dec 23) · **current**
- **Decided:** after you asked whether the project was going down a rabbit hole, eight reviewers looked at it. The outcome: make about 20 real cards first and stop tuning the reading step. No new answer keys, no review of the 34 disputed misses, no new scorer.
- **Why:** perfect reading would add an estimated 3–9 usable cards an episode; better clips, 16–27.
- **Changes:** the first 42 cards were made on Dec 24. Reading tests come back only if you add words that Claude missed. Still yours to decide: about 15 new cards a week, a listening check, choosing cards by ear ([PLAN.md](../PLAN.md#waiting-for-your-decision)).

### D40 — Keep ElevenLabs Scribe, and give it a word list (Dec 24) · **recommended; you haven't objected**
- **Decided:** no switch to another transcriber. The next new transcription gets a short list of expected words: names, places, slang.
- **Why:** nothing clearly better was found for casual Mexican Spanish, and its mistakes are mostly slang and names.
- **Changes:** a second transcriber comes in only if errors keep reaching your cards.

### D41 — The repo may be public, with some things always left out (Dec 23) · **current**
- **Decided:** transcripts, primes, tests and the text of your Anki cards may be public.
- **Never public:** keys, the feed address, your known list, audio (except the two short hand-made examples in `priming/examples/`, which have been in the repo since November).
- **Why:** you wanted everything pushed so work could go on in the cloud with your Mac off.
- **Changes:** revises the rule that Anki data is never sent anywhere. Claude still only reads copies of your collection.

### D42 — No ready-made card apps (Dec 23) · **current**
- **Decided:** you turned down a reviewer's advice to use existing apps (Anki Miner, subs2cia and similar).
- **Why:** you gave no reason.
- **Changes:** the steps stay our own. Nobody should suggest it again unless you do.

### D43 — Which Anki cards count as known (Dec 24) · **current**
- **Decided:** cards at 21 days or more between reviews, not suspended, without the conjugation deck. So far three decks were read (3,255 cards); about 435 learned cards in other decks weren't. Only what a card teaches counts, not every word in its sentence.
- **Why:** a wrong "known" hides a word from you for good.
- **Changes:** settles a question left open in both older plans. Still open: whether cards you haven't reviewed for a year should count.

### D44 — A similar form is its own item (Dec 24) · **current**
- **Decided:** *y cacho* and *y cachito* stay separate. Being close to a card you have never hides a new one.
- **Why (inferred):** you'd rather see one card too many than miss a form you hear.
- **Changes:** replaces Claude's plan to treat near matches as known. The new card only notes "you have: y cachito". The list of what you know still files *abrazote* under *abrazo*, but that no longer decides what gets offered.

### D45 — Every card is i+1, counting words and expressions (Dec 24) · **current**
- **Decided:** a clip has exactly one thing you don't know, whether that's a word or a multi-word expression. No exceptions for things that look easy to guess.
- **Why:** you marked *una madre* too hard because of *abogado del diablo*, then said plainly that cards should be i+1 and that both words and expressions count.
- **Changes:** every word and expression in a clip is checked against your cards, by meaning. Before, a second new thing only cost points and got a line of explanation. Now the clip is cut shorter, another line is used, the other word's card comes first, or the card goes on hold. Basic words without a card are shown as assumptions you can correct with one tap. The price: fewer cards per episode (24 of 39 passed).

### D46 — Study first, judge afterwards, by number (Dec 24) · **current; revises D36**
- **Decided:** you take 5, 10 or 20 cards at once without judging them, study them in Anki, suspend or delete the bad ones, then come back, find each by its number and pick one of the existing judgments, with a note if needed. Nothing said means it was fine.
- **Why (inferred):** choosing on the website and again in Anki was double work.
- **Changes:** every card has one running number, printed on its back with its show. Home shows the batch that's out. The 5 / 10 / 20 switch is at the top. A word you say you don't know holds every card it's in.

### D47 — A fixed card comes back as a new card (Dec 24) · **Claude's choice; not discussed with you yet**
- **Decided:** a card you rejected returns with a new number. The old one stays as you left it.
- **Why:** Anki can't bring back a suspended card through an update, so you'd never see the fix.
- **Changes:** replaces the plan's idea that a fix updates the old card.

### D48 — A slider for slower speech (Dec 24) · **open; you asked to see it, not build it**
- **Made:** an animated preview, not shown yet. Two reviewers advise waiting: nothing shows yet that speed made your cards hard.
- **If built:** three stops, every fifth card ignores speed, and the measuring has to leave out laughter first.

### D49 — Grading on the Anki card itself (Dec 24) · **open; explored only**
- **Found:** probably possible without a server. The card remembers each grade, and one link at the end opens the website with them filled in. A card can't suspend itself. Whether an iPhone remembers from card to card needs a short test.

### D50 — Dark website, with a Flow page (Dec 24) · **current**
- **Decided:** dark in every setting, in turquoise, yellow and orange in place of pink (Claude picked the colors). The Flow page shows every card climbing from its show to Anki, in its show's color, and where cards get stuck.

### D51 — Three more transcripts into the mix (Dec 24) · **current**
- **Decided:** make cards from *Loco México Mágico* and Mextalki #192, then Radio Ambulante. This skips the optional listening check, which needed *Loco* unheard.
- **Found:** Mextalki is also a podcast. Its feed's audio fits the paid YouTube transcript (0.06 s apart), so nothing has to come from the Mac.

### D52 — One place to start: CLAUDE.md, and a tidier repo (Dec 24) · **current**
- **Decided:** any agent without context starts at `CLAUDE.md`. The code goes to `main`.
- **Changes:** each episode has its own folder in `mining/episodes/`, the tools work for any episode, and retired things are in `mining/history/`. The website's data came out identical after the move.

### D53 — Everything on main (Dec 24) · **current**
- **Decided:** the transcripts, primes and test data from `gold-data` move to `main`, and that branch is deleted. Work happens on `main`; branch only when it's needed.
- **Changes:** `work/` stays git-ignored, so audio can't get in by accident. New transcripts are added by name.

### D54 — A screenshot from the line, on the website and the Anki back (Dec 24) · **current**
- **Decided:** a card from a YouTube video shows a picture of the moment the line is said. New cards are previewed on the website, not on a separate page.
- **Why (inferred):** the picture ties the expression to a real scene.
- **Changes:** five cards from Proyecto Escolar, *Incomodando Políticos 3* (c171 to c175), picked and cut by hand. When you listen first, the picture stays hidden until the text shows, and the Anki front stays audio only (D27). In Anki it uses the empty "More" field, so older cards aren't affected.
- **Still open:** choosing screenshots automatically. These were picked by eye, because a fixed moment often lands on the back of a head. The rest of the episode hasn't been read, and these five haven't had the blind check.

### D55 — Opus 5.6 writes the primes (Dec 24) · **current**
- **Decided:** new primes are written by Opus 5.6, and the label on every episode in the repo now says 5.6.
- **Note:** the primes made before Dec 24 were written by Opus 5.5. The old test reports still name the models that were tested.

### D56 — A clearer card, with the conversation around the line (Dec 24)
- **Decided:** the inside of a card is sorted into labelled parts instead of one run of text: the line with its English, the new expression in a box, What's happening, In the conversation, Note, You have, Other words, Level. All the information stays.
- **Decided:** the card shows the sentences before and after the line, on the website and the Anki back. How many isn't fixed: back to where the topic starts, and after the line only if it adds something. Try it on the five Proyecto Escolar cards first.
- **Why:** the old card read like one long paragraph, and the line alone doesn't give enough context.
- **Changes:** all 154 cards have it, and the old layout is gone. The lines and English for an episode are in `mining/episodes/<episode>/talk.txt`; `talk.py` copies the Spanish from the transcript. Words in the surrounding sentences don't count for i+1, which is about the clip (D45).
- **Then:** on the website the conversation is folded behind "Show what was said", because the card got long on a phone. On the Anki back it's open. After looking at the five, the learner asked for it on all cards (Dec 24).
- **Dropped:** a new layout for the Cards list. Claude misread which part felt cluttered; it was only a sketch.

### D57 — The website works with any number of shows (Dec 24)
- **Decided:** Flow, Send and Shows draw a few shows and count the rest. Flow: the shows are a list under the dots, biggest first, five until "Show all"; tapping one lights up its cards. Send: at most five rows, for shows in the next batch only. Shows: one line each, opened by a tap, with a search and a "Paused" filter.
- **Decided:** no color per show. A dot's color says how common the word is, the same as its number.
- **Why:** four shows already broke the Flow boxes, there were only four colors, and many more shows are coming.
- **Checked with:** 4, 15 and 50 shows, at phone, side panel and desktop width. Those checks stay in `test.js` (part 3).

### D58 — Vulgar words and expressions are treated like all others (Dec 24)
- **Decided:** vulgarity never affects which words get a card, their level, or their order. The note may still say "vulgar", as a fact about how the word is used.
- **Why:** the learner is an adult learning the real slang of Mexico, and it's not Claude's place to choose for them. Treating these words as lesser disrespects the people and the culture that use them.
- **Changes:** drops the rule "no more than two vulgar cards in a row" from the ranking and from both scripts. Claude had added it without asking. Removing it moved none of the 154 cards.

### D59 — An "i" button explains how cards are chosen (Dec 24) · **current**
- **Decided:** a button in the website's top bar opens a popup: how cards are ranked, how the next batch is chosen, how the shows are merged, and how many cards are ready, on hold and paused right now.
- **Keep it true:** when the ranking, batch or merge rules change, change the popup's text in `mining/site/index.html` too.

### D60 — Spanish first, English on a tap (Dec 24) · **current**
- **Decided:** a card explains itself in Spanish (meaning, what's happening, note, conversation). "Show English" adds the English under every part. The next card starts in Spanish again. The Anki back works the same way. Buttons and the level stay in English.
- **How to write it:** the way a Mexican friend would naturally explain it, not in simplified language (the learner's choice after the first version, which was simplified to about B1). Explain the expression, don't translate it. The English tap is there for any harder word. As short as possible: a second sentence only if it adds something, because *parejo* first came out far longer than its English for no reason. Vulgar words are explained as directly as in English (D58).
- **After the trial (Dec 25):** the learner likes the five as they are, so all 154 cards have it, until they give other feedback. They asked to drop "Never say the same thing twice" from the card rules: Claude had added it, they never said it.
- **Changes:** a card has `es` (mean, scene, note, have, and `also` for the Anki back) in its data. The texts are in `mining/episodes/<episode>/es.txt`, added by `tools/episode/es.py`; those of the first five are in `politicos-3/cards.py`.

### D61 — A player you can pause, continue and repeat (Dec 25) · **current**
- **Decided:** the big button plays, pauses and continues. "Repeat" starts again from the beginning. Leaving the card, the page, the tab or the app pauses the sound, and it doesn't start again by itself.
- **Why:** the learner couldn't pause, and the sound went on after they left the page.
- **Changes:** "Hear before and after" turns into "Just the clip" while it's in use. Keys: space plays and pauses, R repeats, C switches. The checks are in part 2 of `test.js`.

### D62 — Everything Spanish on a learned card is known (Dec 25) · **current**
- **Decided:** every word and expression in the Spanish of a counted card is known, whatever the card was made to teach. The labels "target" and "seen" are gone, from the list and from the ongoing sync.
- **Claude's reading, told to the learner:** Spanish on the back counts too; a word is known only in the meaning it has on the card; cards count from 21 days, as before.
- **Decided:** three decks count (1 Sentence Mining, 1.31 Spanish Vocab, 1.2 Audio Sentence Mining), and the learner can change them on the website. A term they mark as unknown stays unknown, whatever Anki says.
- **Replaces:** the rule that a card proves only what it teaches. *Tener razón* was on two learned cards and still counted as unknown.
- **Changes:** the list is rebuilt, the website recounts, and waiting cards that turn out to be known are shown to the learner before any is removed. Rules: `mining/tools/known/RULES.md`.

### D63 — Cards go from the website straight into Anki (Dec 25) · **current**
- **Decided:** the website adds its cards through AnkiConnect, and shows whether Anki is connected, when cards are being added and when they're in.
- **How:** a page can only reach the Mac from inside the Claude app there, through a small local helper: `mining/tools/anki/`. Elsewhere the request waits. The Anki file stays as the other way.
- **Later that day:** the learner's Claude app didn't let the page reach the helper. So the button wakes a Claude chat, which copies the cards into `~/audioprime-anki-inbox` on the Mac and calls the helper. The learner agreed to the task, access to that one folder, and a first test with one card.
- **Changes:** "never write to Anki" has one exception, the website's own cards. The helper can't delete and refuses anything else.

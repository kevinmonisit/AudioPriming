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

**Priming**
- English prime before each Spanish chunk (D1, open), in natural English that keeps the Spanish order of ideas (D2, open on how loose).
- Code drafts the cuts; Claude makes the final ones, cutting at sentence ends and staying vague on words that look misheard (D3, D14). Spanish cut padding stays as is (D19).
- Voice: Kokoro Fenrir, local and free (D16).
- One command from link to episode (D8), with a cost check first and no half-finished episodes (D12).
- One private podcast feed with chapters (D9, D13). The library is managed by asking Claude; no website (D15).
- Podcast ads removed by comparing two downloads, plus the transcript for what's left (D17).

**Mining**
- Lives in `mining/`, sharing intake and transcription with priming through `shared/` (D18).
- Ingest: one Claude pass per batch, no spaCy (D21), run in Claude Code on the Pro plan, not the API (D29). It lists every expression, however basic (D28). Sonnet or Opus for it is still open. Proposed and not yet tested: a second model reviews and Claude rules (D30), a 1–5 usefulness rating (D31), one shared list of sense keys (D32). No OpenAI Decisions API in the pipeline (D33).
- Every i+1 span is kept as a scored candidate; cards are written only to keep ~15 ready (D24), by Sonnet (D26).
- You send cards in batches of 5 from a dashboard, and every dud feeds back into the card rules (D22).
- One card type, the audio-front listening card; suspended Anki cards are ignored (D27).
- What to learn first: a four-level scale judged by Claude from written criteria, slang included (D34).

**Across both**
- Plan before building (D6). Each project stays isolated from the rest of the app (D5).

---

## Where your thinking changed

Contradictions and reversals, newest first. Each says what moved and what seems to have driven it.

**Who writes things: Claude Code or the API? (D7 → D20, D21, D24–D26 → D29) — swinging back to Claude Code; card writing unresolved**
D7 said primes are written in Claude Code, not through the API, to avoid per-token bills. Mining then moved ingest (D21) and card writing (D24–D26) to the API, and added OpenAI for quick checks (D20). On Dec 5 you moved ingest back to Claude Code on the Pro plan (D29), once a real measurement showed an hour-long episode would cost several dollars at API prices. So the principle seems to be "subscription over per-token bills, unless a step really needs to run unattended". Still open: card writing (D26) and its unattended top-up rely on the API. Do they move too, and if so, how does the top-up run when you're not in a session? Using the OpenAI Decisions API for review, sense checks and ratings (D30–D32) adds a non-Claude bill back in, though a very small one.

**Card models (D24 → D25 → D26)**
Opus at ~3¢ a card felt too expensive; Haiku was to be used if good enough; a blind test showed it missed the warnings that matter most (vulgarity, regional meanings), so Sonnet. Cheaper won until quality on the important cases was at stake.

**How many cards to make, and when (D22 → D23 → D24)**
First a ready buffer of 40–50 (D22), then every i+1 card made up front per source (D23), then a review panel showed up-front writing was slow, went stale after feedback, and locked in worse spans, so now candidates up front and cards on demand (D24). You went from "a buffer" to "everything" and landed in between.

**Where the Decisions API is used (D20 → D21)**
Chosen for the first parsing layer, then moved to mining time once a single Sonnet pass replaced the whole layered ingest. Simplicity beat the cheaper multi-step design.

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

### D5 — Isolated module (Nov 17) · **current**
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

### D12 — Confirm cost, track credits, no partial episodes (Nov 26) · **current**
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

### D21 — No spaCy: one Sonnet pass parses each source, via the API (Nov 28) · **current; "via the API" revised by D29**
- **Decided:** the simpler, more practical route: drop spaCy and the layered ingest.
- **Why (inferred):** a few cents per episode is worth one step that runs by itself; spaCy handled casual Mexican speech poorly.
- **Changes:** Sonnet through the API returns every lemma and expression per batch as fixed JSON (~20–30¢ per 30 minutes). Decisions API moves to mining time.

### D22 — Send cards in batches from a dashboard; duds improve the next ones (Nov 28) · **current; buffer part replaced by D23/D24**
- **Decided:** see the top 5 cards, uncheck any, send to Anki, repeat as often as you like; see which shows they come from; explain duds and have card-making learn from them.
- **Why (inferred):** you want to see each card before it reaches Anki and set your own pace, and you expect the system to learn from corrections.
- **Changes:** a **Send** page with a show funnel, one-click removal reasons, and a Send button. All dud feedback goes into [FEEDBACK.md](../mining/FEEDBACK.md); patterns become rules in `mining/prompts/cards.md`; dud rate tracked per batch. A website for mining, despite D15.

### D23 — Make every i+1 card when a source comes in (Nov 28) · **replaced by D24**
- **Decided:** no fixed buffer; make all of a source's i+1 cards, however many; shows as sorted lists merged on the Send page.
- **Why (inferred):** a buffer is bookkeeping; a source has its own natural number of good cards.
- **Changes:** per-show heaps with a k-way merge, each card re-checked before showing.

### D24 — Candidates up front, cards written to keep ~15 ready (Nov 29) · **current; cost and model revised by D25/D26**
- **Decided:** accept the review panel's fixes, including this change to D23.
- **Why:** writing every card up front took 45–90 minutes of Claude per episode, went stale after feedback, and let the first source claim an item a later source did better ([review](../mining/docs/reviews/2026-11-29-card-algorithm-panel.md) §3).
- **Changes:** every i+1 span is kept as a scored candidate; the Send page re-ranks all of them against what you currently know, keeping the best per item-sense across sources; cards are written only to keep ~15 ready. The per-show view becomes a filter. Details: [card-algorithm.md](../mining/docs/card-algorithm.md).

### D25 — Haiku if good enough, else Sonnet; not Opus (Nov 29) · **replaced by D26**
- **Decided:** ~3¢ a card is too much; test Haiku, fall back to Sonnet.
- **Why:** card writing is short and grounded; Opus mostly paid for re-sending the same instructions.
- **Changes:** 5 cards per call with cached instructions; primes reused for primed sources; a blind Haiku-vs-Sonnet test; Opus only redoes flagged duds.

### D26 — Sonnet writes the cards (Dec 2) · **current**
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

### D29 — Ingest runs in Claude Code on the Pro plan, not through the API (Dec 5) · **current; revises D21**
- **Decided:** ingest runs as headless `claude -p` calls under your subscription. The answer key and the model being tested always get exactly the same prompt.
- **Why:** measured per batch, an hour-long episode is ~$8.5 at Opus API prices and ~$2–4 at Sonnet's. On Pro there's no bill, only usage allowance. You also caught that the first answer key had an extra instruction Sonnet never saw, which made the comparison unfair.
- **Changes:** one lean call per batch (~16k tokens, against ~64k for a subagent). Still open: Sonnet (F1 86 vs Opus, about a third of the allowance) or Opus (more thorough). Also open: what share of a 5-hour window one episode takes.

### D30 — A second model reviews ingest, Claude rules, one round (Dec 7) · **open; Decisions API part replaced by D33**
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

### D32 — One shared list of sense keys; merge only when sure (Dec 7) · **open; checker changed by D33**
- **Proposed:** sense keys (`fresa/posh`) come from a `senses` table that ingest is shown and must reuse. The Decisions API checks any new key (Haiku as fallback) for a word that already has senses, by comparing example sentences, and a merge happens only above a high probability threshold. Merged keys become aliases.
- **Why:** free-written keys would split one meaning into several (`fresa/posh` vs `fresa/snobby`), so learning one wouldn't count for the other. A wrong merge is worse than a wrong split, because it hides a meaning you don't know.
- **Changes:** none yet. Test the check on ~50 same/different sentence pairs from the gold set.

### D33 — The Decisions API leaves the pipeline (Dec 17) · **current; replaces D20, revises D30–D32**
- **Decided:** no OpenAI Decisions API in ingest or mining. It may still be used as an extra, non-Claude voter when building a new answer key, as a testing tool only.
- **Why:** it can only judge candidates, never find what was missed; it came third of three in a test of usefulness ratings, but narrowly (0.87 against Haiku's 0.89 and Sonnet's 0.93, compared with Opus), and that test never asked it about word meanings; and its one advantage, cost, doesn't matter at 1–3 episodes a week, which also keeps everything in Claude Code. Recommended by the Dec 17 adversarial panel.
- **Changes:** step 4 becomes a second independent Claude pass, with a Claude ruling on items where the two differ (D30); sense checks (D32) and ratings (D31) are done by Claude; the guessability check moves into the card writer's clip choice. Which model does each is being settled by the Dec 17 tests. `OPENAI_API_KEY` is no longer needed (revoke the key that was pasted in chat).

### D34 — One four-level scale decides what to learn first, and Claude judges it (Dec 24) · **current; replaces D31 and the CEFR "level fit"**
- **Decided:** use CEFR's idea (some things come first) without its word lists. Every new word or expression, slang included, gets a level from 1 (Core, heard every day) to 4 (Rare), for its meaning in casual Mexican Spanish. Claude rates it, following a written set of criteria.
- **Why:** you pointed out that slang like *güey* matters even though no official list ranks it. Counting across your episodes can't rank anything yet, with so few of them.
- **Changes:** criteria, anchors and first ratings in [mining/prompts/ranking.md](../mining/prompts/ranking.md). Order is level, then easier clip, then variety. Real counts take over after about 10 episodes. The old value formula (recurrence 55%, expression 20%, level 15%, recency 10%) is not used.

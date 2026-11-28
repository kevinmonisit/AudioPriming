# Decision log

Every preference you state goes here: what you decided, why I think you decided it, and what changes in the plan.
**"Why (inferred)"** is my guess at your reasoning. Correct it when it's wrong, because the reasoning is what lets later choices follow your taste instead of just your past answers.

---

### D1 — English comes before the Spanish
- **Said (Nov 17):** "English audio, priming the audio before the Spanish sentence."
- **Why (inferred):** you want to understand the Spanish *as it plays*, not work it out afterward.
- **Plan impact:** mode P (English → Spanish) is first-class. The panel pushed back (English first may let you stop processing the Spanish), so the default is settled by a comprehension test on you, not by assertion.

### D2 — Natural translations, not one-to-one
- **Said:** "not direct translations… an LLM version of the sentence itself."
- **Why (inferred):** literal translations sound stilted and pull attention onto the English wording rather than the meaning.
- **Plan impact:** "aligned-natural" primes: idiomatic English that still follows the Spanish order of information. *Open: how far from literal you want to go. See Example 01, B.*

### D3 — Chunking follows the speech, not a fixed count
- **Said:** "not some N length… dynamic based on rhythm, timing… just all natural."
- **Why (inferred):** fixed-size chunks cut through phrases and break the speaker's rhythm, which makes the result feel robotic.
- **Plan impact:** cut points chosen by a cost function over pauses, punctuation, clauses and idioms, optimized over the whole file.

### D4 — Realistic voices
- **Said:** "realistic audio, not the robotic audio that comes from the current project."
- **Why (inferred):** robotic TTS is tiring over long listens and makes the English stand out as artificial.
- **Plan impact:** ElevenLabs narrator instead of Piper.

### D5 — Isolated module
- **Said (Nov 17):** "all this code is in a particular file… largely unaffected by changes to the general application."
- **Why (inferred):** the app is in maintenance mode, so you want to iterate on this idea freely without breaking or being blocked by the rest.
- **Plan impact:** a standalone `priming/natural_interleave/` package with one adapter file into the app.

### D6 — Plan first, then build
- **Said (Nov 17):** "Tell me the plan first. Don't actually implement."
- **Why (inferred):** you want to shape the concept before code locks in choices.
- **Plan impact:** iterate on examples like this before writing code.

### D7 — Claude Code writes the primes, not the API
- **Said (Nov 26):** "I'd rather just use the Claude Code. Just use it here."
- **Why (inferred):** no per-token bill on top of the subscription, and the primes come from the same Claude you've been shaping the rules with.
- **Plan impact:** prime writing happens in this session, not inside the app. Long episodes need batching (for example one helper per section) so a full hour fits in usage limits and context. The API stays an optional fallback.

### D8 — One repeatable command: give a link, get an episode
- **Said (Nov 26):** "I give you the Spotify link, and then you just sort of just deal with it."
- **Why (inferred):** the hand-made examples prove the idea; what you want now is something you can use daily without walking through every step.
- **Plan impact:** a single repeatable workflow from link to finished episode: fetch, transcribe, chunk, prime, build, publish.

### D9 — Listen in a podcast app that remembers your place, with chapters
- **Said (Nov 26):** "it never like saves my spot… when I put it on Spotify, it plays it like a song. It's not like a podcast."
- **Why (inferred):** episodes are long and you listen in pieces, so losing your place makes them unusable.
- **Plan impact:** publish to a private podcast feed instead of handing over loose MP3s. Episodes get chapter markers.
- **Host (Nov 26):** Cloudflare R2, at an unguessable address, for you only.

### D10 — Shows, primed episodes and the management site (Nov 26, grilling session)
- **Said:** one show per YouTube channel or podcast; one primed episode per source, titled with the source's Spanish title; chapters by topic, titled in Spanish; the recipe listed on every episode; the source's own description kept; a management site where you can rename and delete; YouTube thumbnail as art.
- **Why (inferred):** you want this to feel like a real podcast library you curate, organised the way you think about the content (by channel), and kept in Spanish wherever the content itself is.
- **Plan impact:** ~~per-show feeds~~ (replaced by D13) on R2; Cloudflare Worker site behind Access (ADR 0001); show notes = source link, English summary, recipe, chapters; the full ES/EN text by chunk lives on the episode page (show notes have a length limit); re-makes at the same level replace, other levels are separate episodes; an emptied show stays until you delete it.

### D11 — Spotify links via public feeds (Nov 26)
- **Said:** "I'm going to be pasting in Spotify… are you able to take that and create an audio?"; fallback to YouTube is fine.
- **Why (inferred):** Spotify is where you find podcasts, so intake should start from there.
- **Plan impact:** resolve via oEmbed → Apple directory → public RSS → episode by title (ADR 0002); otherwise YouTube; otherwise say it can't be done.

### D12 — Confirm cost first, track credits, no partial episodes (Nov 26)
- **Said:** "Tell me how much it will cost"; "keep track of how much credits I have left"; if there aren't enough credits, "just tell me I can't make it."
- **Why (inferred):** ElevenLabs is the one real cost, and you don't want surprises or half-finished episodes.
- **Plan impact:** a cost confirmation before every paid run; a local credit ledger (your stated balance, monthly reset, actual use per episode); no partial episodes. Intermediate is the default level.

### D13 — One feed for everything; shows only on the website (Nov 26)
- **Said:** "I don't think we need to have all these separate shows… just one feed… The separate shows is something organized on the website itself."
- **Why (inferred):** following a new feed for every channel is friction; in the podcast app you just want one list of what you've put up.
- **Plan impact:** a single feed ("audioPrime") with every primed episode; the show (channel) is a label on each episode, with its logo kept for the management site, which groups episodes by show. Replaces D10's per-show feeds and the "empty show stays" rule.

### D14 — Claude makes the final cuts, from the chunker's draft (Nov 26)
- **Said:** "Would it be better to just have you create the chunks and then just have like a repeatable skill?" Then the two rules: "cut at sentence ends even when the chunk is within the size limit, and give the gist for words that look wrong." A per-episode corrections file for misheard words was "too specific".
- **Why (inferred):** on the first automatic episode, the chunker's misses were about meaning (a new sentence, too much to hold), which is what you noticed by ear. The hand cuts were better, and you'd rather the tool get there by itself than tune weights or fix transcripts by hand.
- **Plan impact:** the chunker (`priming/docs/chunking.md`) only makes a draft. The Opus prime writer may move, split or merge cuts inside its batch, copying the Spanish word for word, then writes the primes. Code checks that every word is covered once and in order, and notes chunks over the size limit or holding two sentences that could stand alone. Prime rules: cut at every sentence end unless one sentence is under the level's minimum − 2 syllables; a word that looks wrong (an English word in Spanish, an unintroduced name, a contradicting number) is treated like an unsure word: the prime stays vague there, never repeats it, never guesses. No transcript corrections.

### D15 — No website: manage the library by asking Claude (Nov 27)
- **Said:** "Do I really need this website?… I think I'll just ask you. Just make a skill to do that. So let's scrap everything about this plan." Rename and delete by naming the episode loosely ("I'm just gonna tell you like the word or the title"); Claude picks the match and confirms it before acting.
- **Why (inferred):** the site's only real jobs were rename and delete, and doing them from the Mac in Claude Code is enough. A second place that can change the library would force the master copy into Cloudflare (a Worker, a timer, a login), which is a lot of machinery for two buttons.
- **Plan impact:** the management site (step 1b, ADR 0001's Worker behind Access) is dropped and its plan deleted. The Mac's `library/` stays the master copy that R2 mirrors. `library.py` gains `find`, `rename` and `delete`; the `manage-library` skill finds the episode from the user's words, confirms it, acts, uploads. A rename is kept through re-makes (`title_custom`). Supersedes the site parts of D10 and D13 and of ADR 0001.

### D16 — English voice: Kokoro Fenrir, local and free (Nov 27)
- **Said:** After hearing Kokoro tuned and untuned against ElevenLabs George: "The 11 Lives has a sort of like clearer, punchier sound to it than the Kokoro. Is there any way to like make it better". Then, after the tuned version: "Yeah, I like the friend rear one... FRENIR." (Fenrir, tuned).
- **Why (inferred):** the ElevenLabs voice was the main cost of every episode. A free voice that runs on the Mac removes it, as long as it sounds clear enough to follow. Plain Kokoro was duller than George; a light tuning pass (less rumble, more presence and top end, gentle compression) closed most of the gap, and Fenrir was the voice you liked best.
- **Plan impact:** `build_example.py` voices primes with Kokoro (`am_fenrir`, speed 1.08) by default, then applies the tuning filter. `priming/tools/setup_kokoro.sh` sets it up once (about 350 MB). Cached lines are named by voice, so Kokoro and ElevenLabs lines never mix. `--voice elevenlabs` keeps the old voice as an option. ElevenLabs stays for transcription (Scribe). The cost estimate and the credit ledger now cover transcription only, unless the ElevenLabs voice is chosen.

### D17 — Removing inserted ads: compare two downloads (Nov 27)
- **Said:** "Is there any way you can remove the ads?" Then: "Think of a robust algorithm to deal with the ads." After a Haiku panel reviewed the plan, you chose to build the fixes it found (the "Tier 1" list below).
- **Why (inferred):** podcast hosts (Omny, via podtrac) insert different ads into every download, so the file is longer than the feed says (Radio Ambulante: feed 36:58, file 46:00). Ads in the transcript cost credits and end up in the episode. The episode itself is the same in two downloads and the ads are not, so what differs can be cut, with no ad library or guessing about wording.
- **Plan impact:** `shared/deads.py` downloads a second copy (a plain request, no spoofed headers), matches the two by audio landmarks and cuts what matches nowhere. The Tier 1 fixes:
  - **A.** Identical copies stop early: nothing to compare.
  - **B.** The same ad in the same slot in both copies looks like shared audio. It is never kept silently: if the kept length is over the feed's, shared stretches next to cut points or the file's ends that could explain the surplus are listed for you to decide (`--also-cut` applies your choice).
  - **C.** Silence that matches nowhere is "unknown", not "ad": only non-silent unmatched audio is cut. A pause at the same offset on both sides stays.
  - **D.** Repeated audio (theme music) can't mislead the alignment: hashes seen more than 3 times in a copy are ignored, runs must be at least 10 s, and the chain of runs is chosen by dynamic programming over both copies' time.
  - **E.** A length match isn't enough: decoded kept length within 3 s of the feed's, and at least 85 % of the non-silent audio in every kept minute matched in the other copy.
  - **F.** The pipeline reads `clean.mp3` (`source.mp3` points at it; a clip is re-cut from it, its times meaning the ad-free timeline). `ads.json` lists every cut and the checks. `full.mp3` and the second copy stay untouched.
  - **G.** Intake's cost is for the ad-free length, with an `ads:` line; the skill asks one combined question (ad minutes, download size, transcription cost). A feed with no length is reported as "can't be checked", never as "no ads".
- **Deferred:** an ad library (fingerprints of known ads), host-read ads flagged by the prime writers, SponsorBlock for YouTube, a third download, review audio files for the cuts.
- **First real run (Radio Ambulante, Nov 27):** the second copy had different ads, and comparing removed 6:07. 2:54 more were the same in both copies (B), and the listed candidates were useless (windows of the surplus length, mostly episode). Asked how to find the rest, you said: "Use the transcript." So `--keep-rest` writes the clean file anyway, and the leftover ads are found in the transcript around each join and their chunks dropped before the primes are written. The total removed, 9:01, matched the 9:02 gap.

### D18 — Two projects in one repo: priming and mining (Nov 28)
- **Said:** "I'd like to separate the implementation of the audio priming and then what we're about to do with the MWEs… but still keep the skills at the top level of the directory, so I can just prompt you." Then: "Instead of MWE, let's make it just Anki or automatic mining", and chose `mining/`.
- **Why (inferred):** mining is going to be as big as priming, and mixing the two in one `tools/` folder would blur which code belongs to which. But you want one place to talk to: you shouldn't have to know which project a request goes to.
- **Plan impact:** `priming/` holds the chunker, primes, voice and library; `mining/` holds the i+1 mining and Anki work; `shared/` holds link → transcript (intake, ad removal, Scribe, the credit ledger) so mining reuses the ElevenLabs step without depending on priming. Skills, `docs/decisions.md`, `GLOSSARY.md`, `secrets.env` and `work/` stay at the top; a source is transcribed once in `work/<slug>/` and both projects use it.

---
*Next entries will come from your reactions to the episodes.*

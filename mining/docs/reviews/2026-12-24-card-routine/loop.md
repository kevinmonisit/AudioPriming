# C. The loop: from "here are 20" to "just send 20"

Built on the learner's clarification: study, come back, find the card by its number, pick a judgment, add a note if needed. "Tested" means on a copy of today's page, at phone size.

## Five recommendations, in order of effect

1. **One numbered list per batch, with the judgments opening inside the row.** A card gets its number when it goes into a file: 1–20 in Anki's order, then 21, 22… never reused, and printed on the Anki card.
   *Why (tested):* today it's 3 taps per card plus 1.3–3.6 screens of scrolling, and the list jumps back to the top each time. My mock-up needs 2 taps. *Medium.*
2. **Make late judgments count.** The page expects them before sending. *Why (tested):* in a batch of 20 I rejected 1 before sending and 3 after. History still said 5% rejected (really 20%), and "Get this Anki file again" handed back those 3. Two more leaks: *no hay de otra* waits for *efectivo*, but is let go even if *efectivo* was "Too hard"; and "I don't know *o sea*" stops one card, not the 5 others with it. *Small.*
3. **At every Done, re-check the finished cards before anything else.** *Why:* three batches' worth of cards exist already (55 ready, 5 waiting for another card), made before any judgment. Without a re-check, what you say about batch 1 first helps in batch 4. The page can do the simple part itself, at once, for a learner who takes the next 20 without waiting. *Medium.*
4. **A fixed card returns as a new card with a new number. Suspend rather than delete.** *Why (Anki's source, `apkg/import/cards.rs` and `notes.rs`):* an update leaves a suspended card suspended, so you'd never see the fix; a deleted card returns if its file is opened again. This changes the plan, which wanted fixes to update the old card. *Small, but the number must be there from the first file: once a field is added, Anki stops updating cards it already has (its manual).*
5. **Count bad cards apart from "not for you", with a finish line:** 4 or fewer bad in the last 60, and you only press "Next 20". *Small.*

## 1. The judgments

Nothing is removed: two get clearer words, one is new. No judgment means fine.

| Button | The card | The word | The next batch |
|---|---|---|---|
| ***Claude fixes it and sends it again*** | | | |
| Bad cut | cut again | stays | clips cut the same way too |
| Makes no sense alone | longer clip or context line | stays | unclear clips get a better context line |
| Wrong meaning | looked up, corrected | corrected | other cards with this word are checked |
| Transcription error (note asks "What do they say?") | corrected or dropped | replaced | the transcriber gets the word |
| ***No more of this card*** | | | |
| **Too fast** (was Bury) | gone | waits for a slower clip | after two, clips as fast as the slower one wait |
| Too hard (tap the words) | gone | waits for those words | every card with those words waits |
| **Knew it already** (was Too easy) | gone | known | – |
| Boring | gone | one level lower | twice on one topic: less of it |
| **Just skip it** (new) | gone | rests until another episode has it | no conclusions |

- **Why rename:** Anki's own "Bury" means "hide until tomorrow"; "Too easy" could mean "learned by now". Unsent cards keep the old words.
- **It won't stick?** Too hard, without tapping a word: Claude looks for another clip.
- **A speed limit is affordable:** 7.3 syllables a second (*padre*) would hold back 10 of the 55 ready cards.

## 2. Ways to say it

- **Main:** the numbered list.
- **Also:** the number typed into the search box, or a link on the Anki card's back (links to one card already work). Try the link on the iPhone first: Anki may open it inside itself, and ask you to sign in.
- **Maybe later:** one dictated box. Simple code got 11 of 15 fresh sentences right and 4 wrong without a warning (rules and tests: `one_box.js`). "Tell Claude" already takes a dictated message for Claude to read at Done.
- **Forgot which ones?** Search Anki for `tag:audioPrime is:suspended`. Deleted cards can't be looked up.

## 3. Three states

```
 READY                      IN ANKI                         DONE
+-------------------------+-------------------------------+------------------------------+
| Next 20 are ready       | Cards 1 to 20                 | Cards 1 to 20                |
| No Hay Tos: 20          | In Anki since Tuesday         | 2 bad, 1 not for you         |
| (5) (10) [20]           | Next 20 now >                 | Claude read it at 14:03      |
|                         |  3 el vato                 |> | What changed:                |
| [ Get 20 for Anki ]     |  4 padre                   |> |  4 waits for a slower clip   |
|                         |    Claude fixes it and        |  9 was cut again: now 21     |
| 20 new this week        |    sends it again:            | 16 is on your known list     |
| About 4 batches left    |    (Bad cut) (Makes no        |                              |
|                         |    sense alone) ...           | [ Get the next 20 ]          |
|                         |    No more of this card:      |                              |
|                         |    [Too fast] (Too hard) ...  |                              |
|                         |    Add a note (optional)      |                              |
|                         |  5 y ya                    |> |                              |
|                         | [Done: 3 judged, 17 fine]     |                              |
+-------------------------+-------------------------------+------------------------------+
```
Pictures: `batch-list-phone.png`, `batch-list-phone-top.png`.

| If… | Then |
|---|---|
| only half is studied | judgments save as you tap; Done can wait |
| they forget | the page they need for the next 20 opens on the unfinished list |
| three days pass | same list and numbers, with a play button on each row |
| they want the next 20 first | always allowed; one Done covers both |
| they report one at a time | same list, all week |
| they change their mind | pick another, or "It's fine after all", even after Done |
| a card was fixed | it's first in the next file: "21 replaces 9" |
| a file is opened twice | nothing doubles; repeat files leave out what you judged away |
| there are two devices | import on one, then sync Anki. The page must update live; today it reads judgments only when opened |

## 4. Claude's side

Done saves first, then wakes Claude (permission is asked once). If Claude can't be reached: "Saved. In Claude Code, say: do my card feedback."

1. Show "Claude is reading it"; save a copy.
2. Update the words.
3. Re-check the finished cards, swap what's hit, say the next 20 are ready.
4. Fix cards; a second Claude checks them blind.
5. Log it. A complaint heard twice becomes a rule, tried first on cards you kept.
6. Answer on the page in four lines at most, naming cards, with one question at most. One line in the chat.
7. If fewer than 28 are left (20 and 8 spare), write more.

**If they don't wait for Claude,** the page should already hold back cards with a word they marked unknown, and clips as fast as the ones they couldn't catch (to build; it doesn't today). Claude's own fixes then arrive one batch later.

**Never without asking:** spend credits, mark a word known, overrule your level, add a show, delete anything, or let in a second new thing to reach 20. Too few good cards: send fewer, and say so.

**Supply and timing.** Beyond those 60, about 50 words have a clip with nothing else new; about 30 look strong. So **around five batches in all.** Write no more until the first Done, so new cards learn from it. By step 7, writing starts again at the second.

## 5. Is it getting better?

```
Cards 1–20    3 bad   1 not for you
Cards 21–40   2 bad   2 not for you
Bad in the last 60: 5.  At 4 or fewer, just press Next 20.
```
- **Bad:** the four fixes, Too fast, Too hard. **Not for you:** the other three. Only finished batches count.
- **One batch proves little:** 4 bad in 20 fits a true rate of 8% to 42%. From one batch to the next, 7 to 1 means something; 6 to 1 doesn't. Three batches against three catch a fall from 30% to 10% about 3 times in 4. So no "better" before six batches, more than this episode has.
- **Finish line** (batch 3 at the earliest): 4 or fewer in 60, none of them Wrong meaning. With 1 card in 5 bad, luck passes that less than 1 time in 200; with 1 in 20, it passes 4 times in 5. After four bad in one batch, or with a new show, the page asks again.
- **Expect more Boring later:** over half the words left are less common ones (*copal*, *xoloitzcuintle*).

## 6. Week three

| What breaks | Cheapest protection |
|---|---|
| Cards run out: at 20 every three days, in about two weeks | show batches left; start *Loco México Mágico* (already transcribed) when cards 21–40 go out |
| Reviews pile up: 10 new a day means 21–36 minutes a day by month four (December simulation) | "20 new this week" beside 5/10/20; a daily limit on this deck |
| Nobody answers Done: Claude's working files exist only in today's cloud session | save first; make the steps a skill; keep files and audio where any session can reach them |
| Judging feels pointless | the answer always names your cards |
| Rules pile up: "one new thing" stopped 15 of the first 39 cards | each rule shows its price: "would have stopped 3 you kept" |
| Whatever ended the older card app | never answered; ask once, now (plan, question 17) |

## For the builder (`app.js`)

- `send()` freezes `kept`/`other`; History and the file button should read each card's current judgment.
- `held()`: release an `after` card only on keep or easy; hold every card whose `assume` has a word marked `want`, and, after two `fast`, every clip whose `spd` reaches the slower one's.
- New values: `fast`, `skip`. Add `no` per card; `doneAt`, `readAt`, `changed` per batch.
- Replace the one-time `get()` with `onSnapshot`. When a row opens, scroll it clear of the Done bar (the judgments take 342 of 844 pixels).

**Not checked:** a real iPhone, Anki itself, the wake-up message, the learner's Anki settings (default: file order, 20 new a day). Counts are from 15:02, Dec 24; the tests ran before 33 cards were added.

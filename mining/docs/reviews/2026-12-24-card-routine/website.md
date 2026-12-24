# A. The website: today's page, my version, and what to fix in it

My version: (a working file), unchanged since 15:02:34. Pictures: (a working file) (`now-…` is today's page, `new-…` is mine).

## 1. What's slow on today's page (measured)

A script did what the learner would do, by the shortest way: get 20 cards, report numbers 7, 12 and 15, finish. Same 43 cards on both pages. The platform's own "save this file?" question comes on top, once per file, on both.

| Step | Today | Mine |
|---|---|---|
| 20 cards and the file, 5 at a time | 25 taps, 24 page changes. Swipes: 12 computer, 20 phone, 29 at Safari's height (664 px) | **1 tap**, no swipes |
| The same, after finding the setting and typing 20 | 24 taps. Swipes: 21, 24, 45 | the same 1 tap |
| Report 3 cards | by search: 10 taps, 31 keystrokes, 7 page changes. Through History: 9 taps, 5 swipes, rows counted by eye | **6 taps** |
| One card with a note, judgment first | 7 taps | **3 taps** |
| Finish | no button, and no page says what to do | **1 tap** |
| **Whole round** | **about 35 taps** | **8 taps** |

Once only, from where the learner is now: Resume, then 20 (2 taps).

**Time** is the page's, not a person's: the file takes 1.0 s at 10 Mbit/s on both, and a tapped number shows its card in 14 ms. Hearing the first 20 clips takes 85 s, and today every Keep starts the next one.

## 2. What's confusing on today's page

1. **After you take a file, home moves on** to judging the next cards. The batch you're studying isn't mentioned.
2. **No card has a number,** in Anki or in History. You have to remember the word.
3. **A judgment closes the card,** so a note has to come first, although its box is below the buttons. On a phone "Bad cut" is 1,059 px down an 844 px screen.
4. **History ignores later judgments.** With 3 of 20 rejected it said "0% rejected", and "Get this Anki file again" gave all 20 back.
5. **"Send 5 to Anki" sends nothing.** Another button makes the file.
6. **The import instructions vanish** as soon as saving is done: after 0.3 s in my test.
7. **Too few cards isn't explained.** After the first 20 it offered 7 (old data), without a word.
8. **Paused, as now:** the loudest button is "Get Anki file", for one card. The list beside it says "No Hay Tos 0", not "paused". Pausing says only "Saved".
9. **What Bury and the reasons mean** is only in hover texts, which phones don't show.

## 3. What my version changes, strongest first

| | Change | Why | Work |
|---|---|---|---|
| 1 | **Get 20 cards for Anki:** one tap, nothing judged first. "Hear them one by one first" opens today's view | 25 taps become 1 | medium |
| 2 | **While a batch is out, home shows its cards:** numbers with the word underneath. Tap one: the same card, judgment buttons right under the line | the word helps when the card is already deleted in Anki; numbers and buttons each fit one screen, even at Safari's height | medium |
| 3 | **One number** in Anki, on the page and in the link | nothing to remember or search | small |
| 4 | **"The other 17 were fine. Finish"**, with Undo | closes the batch, then offers the next | small |
| 5 | **Shows flow into the batch** as a picture, 5 / 10 / 20 beside it. A pause is named first, with Resume | when a pause is why there are few cards, the page must say so | small |

Also: each open card starts with its show (color and name), episode and time. History and "file again" follow your current judgment. Instructions stay on the page. A card with an unanswered "What do you hear?" isn't sent.

**Nothing the plan promises is gone.** Moved: Skip, Back and "next clip plays by itself" (only in "Hear them first" now), and "cards at a time" (out of Settings). Merged: the "ready for Anki" banner into the Get button, the show bars into the picture. Shrunk: the weekly bar to one line.

## 4. Bugs in my version

I changed no code after 15:02, so **all of these are still in it.** I reproduced each one. Lines are in `site-new/app.js`.

| Line | Bug | Fix |
|---|---|---|
| **249** | **Type a note, then tap a judgment: the judgment is lost** (saved as Keep). Saving the note redraws the page under the finger | only save there, no `home()` |
| **106** | Get tapped twice quickly: two files, two batches | lock until the file is done |
| 17 | *no hay de otra* is offered although *efectivo* was judged Too hard. Today's page has the same rule | release only if the other card was fine or known |
| 104, 123 | "This week" says 21 after 20 cards: *y cacho* counts twice. Today's page counts the same way | count numbered cards by file date |
| 209 | `#cards-c33`, the link your `anki.js` wrote when I looked, opens the Cards tab: "Bad cut" 1,037 px down, note box gone after a judgment. `#card-7` opens nothing. `#107` works, but no tab is highlighted | accept your format; open a card of the current batch inside the batch |
| 158 | the link's address is a placeholder (`EXAMPLE`) | the real one, kept out of the public code |

**To match your decisions:** numbers come from line 107, the text from line 93, and line 209 accepts only 3 or 4 digits. The tab says "Batch" in `index.html` line 83. I added a small explanation under Bury (line 51). Sending to Claude is on lines 113–117, 231 and 270, its text on line 89.

## 5. Tested, and not

**Tested** in Chromium with stand-in saved data: the whole round at 1200×860, 390×844 and 390×664, without script errors. At the first two sizes also notes in both orders, a note alone, Too hard with words, Undo, Claude not reachable, links, search by number, hear-first, everything paused, and a made-up mix of three shows in light and dark.

**Not tested**
- **Safari itself** (only its size), a real iPhone, the live page.
- **Anki:** I never opened a file in it.
- The repo's own checks: they expected the old page.
- Keys while judging, two devices at once, the new cards, and the page's real font (blocked in my tests, so lines may break differently).

## 6. What I'm unsure about

- **Notes on an iPhone** are saved online when you leave the box. If you switch to Anki while still in it, the note may stay in that browser only.
- **The Cards search box** is rebuilt at every letter, as today. That may disturb dictation or accents.
- **My iPhone line, "open it from Files", is probably wrong:** tapping a .zip there unpacks it. Use reviewer B's steps.
- **Long expressions** are cut to two lines under a number. With several shows, the color stripe touches the second line.
- **"Keep" looks pressed** on every card you open. I meant "kept so far", but nobody has tried it.

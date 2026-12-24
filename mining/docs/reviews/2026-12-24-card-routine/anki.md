# B. The Anki side: the ID, the way in, the way back

**How sure:** what Anki does is read from Anki's own program code and manual (same in versions 23.10 and 25.09). **Nobody has opened one of our files in a real Anki yet.** iPhone facts come from release notes and forum posts. Page tests used my own copy.

**Where it stands (Dec 24, 15:05):** the file builder in the repo already has the fields, the number, the link, the order, the tag and the double file. **Still missing: number 3.** A fixed card keeps its old hidden ID and sound file name. The page doesn't pass the number and batch to the builder yet either; a file made that way says "undefined" where the number should be.

## The five, strongest first

1. **Add the ID to the card before the first file goes into Anki.** *Why:* once a card type gains a field, Anki stops updating the cards it already has (manual, "Updating"). Nothing is imported yet, so today it's free. *Work: small* (12 changed lines, tried in `proto/anki.diff`).
2. **The ID is one running number, #23, and also the card's place in the queue.** *Why:* today every file counts from 1, so leftovers from batch 1 get mixed into batch 2. I also found a real order mistake: *echarle huevos*, which must come after *la ofrenda*, came out first. *Work: small.*
3. **A fixed card comes back as a new card with a new number.** *Why:* today it keeps its hidden ID, so if you **suspended** the old one, the fix lands inside a card that stays suspended, and you never see it. *Work: small.*
4. **Put the real Anki file inside the .zip as well.** *Why:* Safari unpacks a .zip by itself and bins the .zip. What's left is a folder of numbered files that Anki can't open. *Work: small* (one line; 20 cards become 2.3 MB, not 1.1).
5. **Suspend, don't delete, and give each batch a tag.** *Why:* Anki then keeps the list for you: one click shows the batch, suspended cards in yellow. A deleted card leaves no trace. *Work: small.*

## The ID

| | Say it | Type it on a phone | Find it in a list |
|---|---|---|---|
| **#23** | "twenty-three" | number pad, 2 taps | the batch is #21 to #40, in study order |
| 2-03 | needs "dash" or "hyphen" | full keyboard | good, but a fixed card changes its ID |
| A word | English dictation garbles Spanish | slow | gives the answer away on the front |

- **Given out when a card goes into a file,** so a batch has no gaps. The page's own codes (c25) stay hidden, or "25" could mean two cards.
- Dictation can mix up 15 and 50, so the page should show the word next to the number before saving.
- **On the back only.** A number on the front is one more thing to recognise the card by instead of listening. If you suspend from the front, Anki's list still has the number.
- **In Anki's list** a card is called "023 ya se chingó". Searching `id:23` finds exactly that card. A plain 25 matched all 43 cards, because the waveform drawing is full of numbers.

## The link

Tapping `#23 ↗` opens the page at that card. That works on today's page, even with the episode paused. **One fix needed:** on a phone the judgment buttons are 1,060 pixels down on a 670-pixel screen, so coming from Anki the page should jump to them.

| Where | What happens |
|---|---|
| Mac | Opens in your browser. Sign in to Claude there once |
| iPhone | Since version 25.02 Anki uses a small browser of its own, without Safari's sign-in. Switch on "open links externally" at the bottom of its review preferences |
| iPhone, Claude app | Unknown whether it takes over the link and keeps the card. Two-minute test |
| Offline | Nothing opens. The number still works |

So the number is the main road and the link a shortcut.

## Getting the file into Anki

**Mac**
1. On the page: **Get 20**, confirm.
2. In Anki, on the **Decks** screen (only there): drag the .zip onto the window. Or File > Import.
3. Click **Import**, options untouched. It should say "20 new notes imported".

*A folder instead of a .zip?* Open it and double-click **OPEN THIS IN ANKI**.

**iPhone** (Anki 24.07 or later)
1. In the Claude app: **Get 20**, confirm. The share sheet opens.
2. Choose Anki, then **Import**.

*Anki isn't listed?* Save to Files, tap the .zip, open the folder, tap **OPEN THIS IN ANKI**.

Import on one device only, then sync both. **A file from Claude in the chat** opens with a double-click, but you wait for it and it uses your plan. Keep it as the spare.

| If this happens | Say this |
|---|---|
| "Not a valid .apkg file" | Tell Claude "make my Anki file" |
| "Already present in your collection" | You imported it before. Nothing is doubled |
| Fewer than 20 to study | The daily limit, see below |
| A second "1.2 Audio Sentence Mining" | 1.2 sits inside another deck. Tell Claude its full name, delete the stray one |

The file's name must never contain `#`; some Anki versions can't open it.

## Order and daily limit

Anki's standard is lowest number first. Two things can spoil it:

- **The daily limit.** A new deck gets your "Default" settings, 20 new cards a day unless you changed it. **Once, after the first import:** gear next to *Podcast cards* > Options > New cards/day > **This deck** > 40 > Save. (iPhone: open the deck, gear, Study Options.)
- **Studying from 1.2.** Then 1.2's limit and order count. For a new batch, click *Podcast cards* itself.

If cards don't come as #21, #22, #23: same screen, Display Order. "New card gather order" should be **Deck**, "New card sort order" **Card type, then order gathered**.

**Finished the batch?** Anki says "You have finished this deck for now". If it adds "There are more new cards available, but the daily limit has been reached", you haven't.

## The way back

Mac: press **B**, click the tag **batch-02**. Yellow rows are suspended; a missing number is one you deleted. iPhone: search `tag:audioPrime::batch-02 is:suspended`; the page can offer that text to copy.

| You did this in Anki | Next file, same hidden ID (today) | Next file, new hidden ID |
|---|---|---|
| Suspended it | Fixed, but stays suspended | **Arrives as a new card** |
| Deleted it | Comes back as a new card | **The same** |
| Still studying it | **Fixed in place, progress kept** | You'd have two |
| Never touched it | Nothing doubled | You'd have two |

**Rule:** a card you reported returns with a new number and the line "Fixed version of #23". It's fixed in place only if you say you're still studying it.

**One deck, one tag per batch, no subdecks.** Each new subdeck would start with the Default limit again, and the list would keep growing.

**Two small bugs:** "Get this Anki file again" also brings back cards you've since rejected, and it overwrites your own corrections in Anki, because every card gets today's date.

## The card

The card is good: on the back the answer comes first. Only the ID and a way back were missing. The front stays; the back changes in one row, and the glaring line in the dark theme is toned down.

```
FRONT (same)                   BACK
        ( ▶ )                          ( ▶ )
   ▁▃▅▂▁▁ ▅▇▅▃▁                   ▁▃▅▂▁▁ ▅▇▅▃▁
                              ------------------------
                               ¿ahora qué va a hacer?
                                [Ya se chingó], ¿no?
                              ya se chingó: he's screwed now
                              Now what's he going to do? ...
                              The friend who keeps his money...
                              Vulgar. You have: chingarse
                              ( #23 ↗ )  No Hay Tos
                                         ¿Un México Cashless?, 24:15
```

| Part | Exactly |
|---|---|
| **Fields** | `Label` (023 ya se chingó; first, for lists), `ID` (23), `Key` (c25), then the nine there were, then an empty spare, `More` |
| **Source** | show in bold, line break, episode and time |
| **Link** | in the card design, not on every card: page address + `#cards-` + Key. If the page moves, the next file corrects old cards too. Keep the address out of the public code |
| **Queue place** | the ID, in the page's order |
| **Tag, deck** | `audioPrime::batch-02`; the deck from the page's settings |
| **Hidden ID** | as now; a returning fixed card gets `-2` at the end, and so does its sound file |
| **Card's date** | when Claude last changed the card, not when the file was made |
| **Search** | waveform left out of plain searches |

Pictures, now and proposed: `shots/sheet-now-phone.png`, `shots/sheet-new.png`, `shots/sheet-new-mac.png`.

**iPhone, once:** on mute, Anki plays nothing and these cards look empty; switch on "ignore mute" in the review preferences. A swipe can be set to Suspend Card.

**Test first with two cards:** suspend one, delete the other, then import a file with both fixed.

## Sources

- Anki manual (its text on GitHub): [importing and updating](https://github.com/ankitects/anki-manual/blob/main/src/importing/packaged-decks.md), [changed card types](https://docs.ankiweb.net/faqs/some-updates-were-ignored-because-the-note-type-has-changed), [daily limits and order](https://github.com/ankitects/anki-manual/blob/main/src/deck-options.md), [the card list](https://github.com/ankitects/anki-manual/blob/main/src/browsing.md)
- Anki's code: [what an import does to cards](https://github.com/ankitects/anki/blob/main/rslib/src/import_export/package/apkg/import/cards.rs) and [to their text](https://github.com/ankitects/anki/blob/main/rslib/src/import_export/package/apkg/import/notes.rs), [.zip accepted](https://docs.ankiweb.net/releases/betas/anki2.1.52), [dragging, Decks screen only](https://github.com/ankitects/anki/blob/main/qt/aqt/main.py)
- Safari: [unpacks and bins the .zip](https://www.webnots.com/how-to-stop-safari-from-extracting-zip-files-after-download-on-mac/), [Apple's setting](https://support.apple.com/en-hk/guide/safari/ibrw1072/mac). iPhone: [tapping a .zip unpacks it](https://support.apple.com/en-us/102532). Share sheet in the Claude app: the platform's own notes on saving files
- iPhone Anki: [version notes](https://apps.apple.com/us/app/ankimobile-flashcards/id373493387) (.zip files, links, list titles), [links setting](https://forums.ankiweb.net/t/open-links-in-in-app-browser/54484), [importing](https://forums.ankiweb.net/t/importing-a-deck-from-outside-of-anki/45767), [Study Options](https://forums.ankiweb.net/t/how-to-increase-the-card-limit-on-ankimobile/26656), [mute](https://forums.ankiweb.net/t/automatic-audio-doesnt-play-on-random-decks-on-iphone/28200), [suspend by swipe](https://docs.ankimobile.net/study-tools.html)
- [`#` in a file name](https://forums.ankiweb.net/t/no-such-file-or-directory-os-error-2/49751), [cues that let you skip thinking](https://notes.andymatuschak.org/z6S3cEUXNktEEZEzRqUXh5ivRNMWjJ2nq72Ys), [spoken "hyphen"](https://support.apple.com/guide/mac-help/commands-for-dictating-text-on-mac-mh40695/mac)

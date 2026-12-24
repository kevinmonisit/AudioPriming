# Grading a card from inside Anki: is it possible?

**Short answer: yes, mostly.** The card can show grade buttons and get the grade to the website, probably on both devices. It can't suspend itself: on the iPhone not at all officially, on the Mac only with an add-on. You'd press Anki's own Suspend after grading.

**The best way I found isn't on your list of four.** The card **remembers** each grade, and one link at the end opens the website with all of them filled in. No online mailbox, no keys, and it fits "I say next batch and it submits".

**How sure:** I couldn't run Anki here, on a Mac or a phone. Mac answers come from Anki's own code and manual, iPhone answers from its manual and forum posts. My test imitates Anki in a browser (Chromium). It isn't Anki, and it isn't the iPhone's browser engine.

## 1. Can a card send something to a web address?

| | Answer | How sure |
|---|---|---|
| **Mac** | Yes. A card is a small web page inside Anki, at `http://127.0.0.1` plus a number | Fairly. Read in the code, tried in my imitation |
| **iPhone** | Probably. One shared card design that needs the internet says it works there | Not confirmed |
| **Android** | Probably, same reason | Not confirmed |

- **Cross-site rules don't stop it.** A plain message got through every time in my test, even from a page with no address of its own. The card then can't see the answer, unless the mailbox is ours and allows it.
- **Offline** the message fails, so the card would have to keep it.
- **The real wall is on the other side.** Pages on claude.ai may not fetch anything from other sites. So the website can't look into an online mailbox. Claude would have to carry the grades over, and you wouldn't see them there until it had.
- Anki gives scripts on cards "without any support or warranty". It also closed several security holes around shared decks this autumn (26.09.4, 26.09.5), so what scripts may do can change. Keep Anki up to date.

## 2. Can a card suspend, flag, tag or delete itself?

- **Mac: not by itself.** Anki's review screen takes five kinds of command from a card: show the answer, answer it, edit, open the More menu, play sound. No suspend. With the add-on **AnkiConnect** it could: suspend, flag, tag and delete all exist, and by default it trusts requests from your own computer. I found nobody describing this from a card, so it needs a try.
- **iPhone: no.** There are no add-ons. An unofficial trick lets a card fake a tap on a part of the screen, and that part can be set to Suspend. People use it to flip cards. It relies on hidden parts of the app that "may change". I wouldn't build on it.
- **Android: yes, officially,** including suspend and flags.
- **Leave deleting out.** One wrong tap and the card is gone. Suspending does the job.

## 3. The closest on the iPhone

Two taps for the grade, then one swipe set to **Suspend Card** (Preferences > Review > Swipes). **Three moves per bad card.** Flags don't replace the grade: the iPhone manual lists four flags, and you have seven reasons.

## 4. Can the card keep unsent grades?

| | From card to card | After closing Anki |
|---|---|---|
| **Mac** | Yes | No, it's wiped |
| **iPhone** | **Probably.** Two people report it working, one couldn't get it to work | Probably not; one post says it isn't supported |
| **Android** | Yes | Only with a setting switched on |

## 5. What it would look like

Back only, last thing on the card, one quiet "Not good?". Tapping it opens the seven reasons. An accidental tap only opens the list, and there's an Undo. Picture: `shots/sheet-api.png`.

```
 ( #21 ↗ )  No Hay Tos              ( #21 ↗ )  No Hay Tos
            ¿Un México...                      ¿Un México...
        Not good?             ->    Bad cut, noted. Suspend it now. [Undo]
 [Bad cut]       [No sense alone]
 [Wrong meaning] [Transcription ]       [ Send 3 grades to the website ↗ ]
 [Too easy]      [Too hard      ]
 [Boring]
```

## 6. The ways compared

| | Moves per bad card | Per batch | Set up once | What can go wrong |
|---|---|---|---|---|
| **a. Silent, to an online mailbox** | 3 | none | a small program online, plus access for Claude | One more thing to keep running. Grades reach the website only through Claude. Offline ones are lost unless the card keeps them |
| **b. Each button opens the website** | 4 to 5, and a page load each time | none | sign in | Throws you out of studying at every bad card. Nothing offline |
| **c. Flags and suspend, Claude reads Anki** | Mac 2 keys (⌘1 to 7, then @); iPhone 2 swipes at best | sync, then Claude on your Mac, or export the deck and upload it | learn seven colours; perhaps an add-on | Four flags on the iPhone. No notes. Nothing on the website until Claude carries it over |
| **d. Remember the ID, judge on the website** | about 5: suspend, then find, open, choose | none | nothing | You have to remember what was wrong |
| **e. The card remembers, one link at the end** | 3 | 1 link, 1 confirm | sign in | Mac: lost if Anki closes before you send. iPhone: the memory isn't confirmed. Two devices mean two links |

**How sure they'd work:** d certain. c fairly. a and b fairly on the Mac, not confirmed on the iPhone. e worked in my imitation, and is likely but not confirmed on the iPhone.

**With e, on the website:** the link opens a list, "3 grades from Anki", with a place for a note next to each and one button, "Save and get the next 20". They're saved like today's judgments, so Claude uses them the same way.

## 7. What I tested

| Kind of message | Ordinary server | A mailbox that allows it |
|---|---|---|
| Structured (JSON) | blocked | arrives, card sees the reply |
| Plain text | arrives, card sees an error | arrives, card sees the reply |
| Plain text, "no-cors" | arrives, card sees nothing | arrives, card sees nothing |
| Beacon, picture address, hidden form | arrives, card sees nothing | arrives, card sees nothing |

The same from a page at `127.0.0.1`, from a local file and from a page with no address.

**Way e, start to finish:** three bad cards took six taps, and my copy of the website saved all three. Twenty bad cards make an address of 241 characters. I couldn't check that claude.ai passes on an address that long. A page with no address of its own couldn't store anything. If cards on the iPhone are like that, only the short memory of an open page is left.

## What I'd do

1. **Now: the ID and the link** (way d). It always works.
2. **A two-minute test on both devices.** `apitest/device/` holds a deck with three throwaway cards that show on screen what they can do. If line 1 or 2 counts 1, 2, 3 on the iPhone, way e works there. If line 3 goes on counting after closing Anki, even better. It also shows whether our files open in Anki at all, in the right order and with sound. Before use, rebuild it with the website's address (`LINK=… node make.js`). Line 4 asks an Apple test page whether there's internet. The deck has its own card type, so it doesn't touch the real one; delete both afterwards.
3. **If it passes, build e.** Nothing has to be decided before the first import: buttons are part of the card's design, and a later file can add them to cards already in Anki.

## Sources

- Mac: [the review screen's commands](https://github.com/ankitects/anki/blob/main/qt/aqt/reviewer.py), [the manual on scripts](https://docs.ankiweb.net/templates/styling), [memory wiped on restart](https://forums.ankiweb.net/t/localstorage-is-apparently-not-working-anymore-on-ankidesktop/46160), [security update 26.09.4](https://forums.ankiweb.net/t/anki-26-09-4-released-critical-security-update/74222) and [26.09.5](https://github.com/ankitects/anki/releases/tag/26.09.5), [flags](https://docs.ankiweb.net/editing.html)
- AnkiConnect: [manual](https://git.foosoft.net/alex/anki-connect), [add-on page](https://ankiweb.net/shared/info/2055492159)
- iPhone: [actions and swipes](https://docs.ankiweb.net/ankimobile/study-tools), [taps on buttons](https://docs.ankimobile.net/more.html), [a design that uses the internet](https://forums.ankiweb.net/t/guide-card-template-free-tts-edge-offline-piper-with-play-pause-stop-no-add-on-install/70747), [the faked tap](https://forums.ankiweb.net/t/trigger-show-answer-fliptoback-in-javascript/36643), memory: ["not supported"](https://forums.ankiweb.net/t/can-anki-provide-cross-platform-local-persistent-storage-functionality/44743) and ["works"](https://forums.ankiweb.net/t/does-sessionstorage-work-on-ios/66401)
- Android: [its commands for cards](https://github-wiki-see.page/m/ankidroid/Anki-Android/wiki/AnkiDroid-Javascript-API)
- Website: the platform's own rules for pages (no fetching from other sites; only letters, digits and hyphens after `#`)

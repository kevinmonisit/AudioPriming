# The speed slider, seen as the learner and as a listening teacher

**Short answer:** don't build it yet. Your list already puts the slower clip first when two words are equally useful. If you still want it after 20 cards: a slider with three stops, in the middle at the start, and no card waits more than two batches.

## Fix this first: "today" in the plan is an old order
- The site's files (built 15:15) already sort by level, then slowest first (`ep/sitedata.py`, line 102). I can't see whether the published page has this order yet.
- The plan's "Any speed (today)" row matches the order before that: expressions first, then short clips. I rebuilt it and got the same 6.3 average and 10.2 fastest.
- Real "today", first 20 cards: average **5.6**, fastest **8.1**, **3** clips over 7. *La banda* and *loco* are already in. An animation from the plan's table would show changes that don't happen.
- With the plan's own rule on today's list (54 ready cards by my count, the plan says 52):

| Slider | First 5 | First 10 | First 20 |
|---|---|---|---|
| Up to 7.5 | no change | no change | no change |
| Up to 6.5 | 1 card swaps | 1 swaps | 1 swaps (*efectivo* out, *y cacho* in) |
| Up to 5 | 1 swaps | 4 swap | 4 swap (2 Core and 2 Common words out, 4 Occasional ones in) |

## 1. The control
- **A slider that snaps to three stops.** You asked to push it left or right, so not buttons. Not a smooth dial either: most places in between change nothing, and "6.5" means nothing to an ear.
- Title: **Speaker speed**. Stops: **Slow first · Slow + medium first · Any speed**. Start in the **middle**, so it can go both ways.
- One line under it says what waits: "Only fast cards wait: *padre*. Take it anyway?" On "Any speed": "Most useful first. If equal, the slower one first."
- Each stop plays one real clip: *según yo* (4.0), *la pareja* (6.0), *efectivo* (8.1). Each card says slow, medium or fast. No decimals.
- **Change the rule.** The plan says a Core word can wait behind a Common one. It gets worse: at "up to 5", *efectivo* (Core, 8.1) lands behind *la marina* (Rare, 5.0). Even at "up to 6.5", *ahora sí que* (Common, 10.2) goes from place 33 to 54, the very last. Better: **a card is held back for two batches at most, then it comes.**

## 2. When your ear gets better
- **Is slow-only a risk?** Yes, if fast cards never come. One episode gives 31 cards up to 6.5. If you take about 15 a week (not decided yet), new slow and medium ones arrive faster than you use them, so fast ones could wait forever. The two-batch limit fixes that.
- The slider never moves by itself. After 10 fast cards studied with at most 1 buried, ask: "Fast ones are going well. One step right?" (10 and 1 are my guess.)
- What research says (I could read only search extracts, not the full papers):
  - Beginners learning Spanish words did no better with slowed speech than with normal speech. Knowing the other words first made fast speech less harmful, and your one-new-thing rule does just that. [Three speeds study](https://escholarship.org/content/qt0dw025d5/qt0dw025d5.pdf?t=recj72)
  - Fast speech can hurt, but slower doesn't always help, and listeners may blame speed for other problems. [Review of listening research, 2010](https://apps.dtic.mil/sti/pdfs/ADA550176.pdf)
  - Longer pauses helped lower-intermediate listeners; slower talking didn't reliably. The plan's speed leaves pauses out, so it may measure the less helpful part. [Sugai and others, 2016](https://www.jstage.jst.go.jp/article/arele/27/0/27_97/_article/-char/en)
  - Several days of practice with sped-up speech taught more than a short try, and that gain stayed closer to what was practised. My reading: the ear does need some fast speech. [Banai and Lavner, 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3467231)

## 3. With the rest of the site
- **5, 10 or 20:** in the middle, one card swaps at any size. At 20 the slider hardly matters, because you take most of them anyway.
- **Several shows:** can't be tested yet. All 71 cards come from one No Hay Tos episode. Mextalki's 6.2 was measured another way, so don't put it in one line with card speeds. Later: at most 3 of 5 cards from one show, or slow Mextalki fills the front.
- **Bury:** it says "for now" but not until when. Let buried cards come back when you move one step right. Bury was already meant to lead to slower clips, so say which one leads: the slider is your wish, Bury is how it went.
- **Bury should ask why, in one tap:** Too fast · Too much at once · Mumbled.
- **Judging after studying:** then you take cards unheard, and the slider is the only filter. But a verdict after a few reviews is worth more than a first listen. Count only those for the "one step right" question.

## 4. The animation: 10 seconds, no reading needed
Ten cards in one column, a box around the top five. Each card has its word, 1 to 4 bars for usefulness (4 = Core), and a strip showing **one second of speech, one dot per syllable**: *la banda* has 4 dots far apart, *efectivo* 8 packed tight. Fast strips are orange and tight, slow ones blue and wide.
1. **0–2 s, slider right.** In the box: *una madre* 5.1, *puro* 5.3, *el vato* 5.6, *padre* 7.3, *y ya* 5.9. Below: *ya se chingó* 6.5, *efectivo* 8.1, *¿qué pedo?* 7.2, *la banda* 3.7, *ser un pedo* 3.1.
2. **2–4 s, a finger pushes it to the middle.** *Padre* glows and slides out, but stays in the column. *Ya se chingó* slides in.
3. **4–6 s, all the way left.** *Ya se chingó* (4 bars) slides out, *la banda* (3 bars) slides in. You see the price: slower, but less useful.
4. **6–8 s, back to the right.** Everything returns to its place. Nothing was lost.
5. **8–10 s.** The five drop into the Anki box and the next five move up. Then it stops in the middle, and you can push it yourself. Tap a card to hear it.

## 5. The strongest reason not to build it
- **The free part is already done.** Among equally useful words, the slower clip comes first today. The slider adds only the part that costs you something: a slow, less useful word passing a fast, more useful one.
- **Speed isn't shown to be the problem.** You marked two cards too hard. *Una madre* was because of *abogado del diablo*, an unknown phrase. That leaves *meter en pedos*: 21 words, more than 96% of the cards, but faster than only 63%. **Too long** fits better than too fast. (I matched this card by its speed, 6.9, and because it's one of the four already judged. Please check it's the right one.) At "up to 6.5" the slider would even move it one place *earlier*.
- **Instead:** take the first 20 cards as they are and let Bury ask why. If 3 or more are "too fast", build the slider. If they're "too much at once", put shorter clips first.

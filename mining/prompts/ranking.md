# How important is this word? (the ranking criteria)

Claude is the judge. Use this page every time, for every new word or expression, and don't rate from memory of an earlier session. The idea comes from CEFR: some things should be learned before others. The scale here covers slang and standard words together, because CEFR lists leave slang out and *güey* matters more than most B2 words.

## The question

> **If this learner spent time with Mexican friends and listened to casual Mexican podcasts, how often would they hear this, in this meaning?**

| Level | Name | How often | Anchors |
|---|---|---|---|
| **1** | Core | Every day. You can't follow a casual conversation without it. | *güey*, *no mames*, *o sea*, *está padre*, *¿qué pedo?*, *una madre* (a thing), *efectivo* |
| **2** | Common | Most weeks. | *no hay de otra*, *aventarse algo*, *pasarse de lanza*, *la banda* (people), *cobrar* (collect), *quitarse* (move aside) |
| **3** | Occasional | Every month or two. You'd be glad to know it, but you'd manage. | *de cajón*, *clavarse* (pocket money), *estar mal visto*, *si te contara* |
| **4** | Rare | A few times a year, or only when one topic comes up. | *un fajo*, *el cempasúchil*, *caerse con* (cough up money) |

Compare with the anchors, not only with the descriptions. Ask: is it heard more or less than *pasarse de lanza*? Than *de cajón*?

## Rules for the judge

1. **Rate the meaning, not the word.** *Banda* = people is 2. *Banda* = stripe is 4.
2. **Rate the learner's world:** casual spoken Mexican Spanish. Not writing, not Spain, not Spanish in general.
3. **Standard and slang on the same scale.** Slang gets no bonus and no penalty. Neither does swearing: a vulgar word or expression is never skipped, delayed, spaced out, softened or rated lower for being vulgar (D58).
4. **Don't let the episode decide.** A word said seven times in one Day of the Dead episode can still be 4.
5. **Don't rate difficulty, or how fun it is.** Only how often it's heard.
6. **One level, one short reason.** If torn between two levels, choose the rarer one and add `?`. Evidence can move it up later.
7. **Rate before looking** at how the learner graded the card.
8. **The learner overrules.** If they say a level is wrong, change it, note it here as an anchor if it helps, and re-check similar items.

## What moves a level

| Evidence | Change |
|---|---|
| Same meaning turns up in episodes from **two different shows** | up 1, once. Two episodes of one show can just be how that host talks |
| The learner says they missed it while listening | up 1 |
| Graded **Boring** | the card is dropped; the word goes back in the list 1 level lower |
| Graded **Too easy** | known, so it leaves the list |
| Graded **Bury** | no change: the word still matters, only the audio was too hard |
| Graded **Too hard** | the word goes back in the list, below the others at its level, until there is a simpler clip |

Once about 10 episodes are in, real counts take over: the share of episodes a meaning appears in replaces the guess, and the level is only used for new words.

## From level to order

The website's "i" popup explains this to the learner. If a rule here changes, change the popup in `mining/site/index.html` too (D59).

1. **Level,** 1 first. Useful always beats slow.
2. **Expressions before single words** within a level, then the easier clip: one speaker, 6 seconds or less, no broken-off words. How fast someone talks is measured (`tools/episode/speed.py`) but not used yet; the learner is deciding on a speed slider.
3. **Variety:** no three in a row on one topic or from one show, if the level has another. Vulgarity never counts (D58).

If you study about 15 new cards a week (suggested, not decided yet), this order decides what gets learned at all. So **every new item gets a level first**, and cards are written from the top of the list.

## Ratings so far (No Hay Tos, "¿Un México Cashless?", 2026-12-24)

Claude's judgment, not counts. Least sure between 2 and 3.

**First set**
- **1:** padre · ¿qué pedo? · ya se chingó · el vato `?` · una madre · efectivo · y ya
- **2:** no hay de otra · la banda · pasarse de lanza · aventarse algo · echarle huevos · quitarse · cobrar · caer (fall for it) · chingarse algo (eat up) · meter en pedos a alguien · de morro · y cacho · el estacionamiento · el poli · tener saldo · loco (man)
- **3:** ¿qué dice la vida? · de cajón · clavarse · estar mal visto · de pura cagada · meter al bote · aprovecharse · pendejez · la ofrenda · si te contara · el viene viene · al pedo `?` · estar en la pendeja `?` · darle en la madre `?`
- **4:** un fajo · el cempasúchil · caerse con · el castre `?` · írsele

**Second set** (more; levels and reasons in `episodes/cashless/cards2.py`)
- **1:** puro (+ noun)
- **2:** igual · ser un pedo · tener pedos con algo · ándale · seguramente · la pareja · el cuñado · la tortillería · se vale · ya ahorita · según yo · no, claro · no me quejo · robarse · a finales de · el boleto
- **3:** con la edad, con los años · sospechoso · castigar · el pozole · la catrina · el zócalo · sacar una cuenta · agarrarle hate a algo · quitarle seriedad a algo
- **4:** la marina

A quick look at the four transcripts on file helps a little: *una madre* (thing) is in three of them, from two shows. *Vato* comes up 15 times, but always in No Hay Tos, and by the rule above one show can just be how that host talks. So it stays at 1 with a `?`. Most of the others appear in only one episode, so four episodes can't confirm them yet.

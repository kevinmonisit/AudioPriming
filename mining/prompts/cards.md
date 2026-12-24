# Card rules

What Claude follows when it writes a card. A rule names where it came from.

**From the December 2 model test**
1. Never mention other clips or options on the card.
2. Mark a vulgar word as vulgar, even when everyone uses it.
3. Say when a word means something else in another country (*al pedo*: perfectly in Mexico, for nothing in Argentina).
4. Change the draft English only when it gets the word wrong.
5. Choose a clip only for what can be heard inside it.

**From the first 42 cards**
6. A similar form is its own card: *y cacho* and *y cachito* stay separate. The card just notes "you have: y cachito" ([F1](../FEEDBACK.md), D44).
7. Every card has a line on what they're talking about, unless the clip explains itself.
8. **i+1: one new thing per clip, counting single words and multi-word expressions alike** ([F3](../FEEDBACK.md), D45). Run `tools/episode/iplus1.py` before writing. Every other word and expression has to be on one of your cards, in that meaning. "Easy to guess" doesn't count. If one isn't: cut the clip shorter, find another line, let its own card come first, or put this card on hold. Basic words without a card are listed on the card as assumptions, never hidden.
9. If a word may be misheard, the card asks what you hear before anything else.
10. If Claude isn't sure of a slang meaning, it looks it up, or says it isn't sure.

**Length:** meaning in a few words; English for the whole clip; one short note only if it helps.

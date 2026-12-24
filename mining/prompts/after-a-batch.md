# When the learner finishes a batch

They study a batch in Anki, come back to the card website, judge the cards they didn't like, and press **Next batch**. That sends Claude a message with the judgments. Do this, in this order. If the message didn't arrive, they say "do my card feedback" in the chat, and the steps are the same.

1. **Read everything first.** The website's saved data: `cards`, `batches`, `words`, `feedback`, `settings`. No judgment on a card in a finished batch means it was fine. Save a private copy of the decisions.
2. **Words.** "Knew it already" goes on the known list, in that meaning. Words they marked as unknown go back to new, and **every** finished card whose clip has one of them goes on hold.
3. **Re-check the cards that are ready but not sent,** before anything else. They were made before this feedback. Take out what the feedback hits: same way of cutting, same missing context, too fast, same topic they find boring. Only then is the next batch ready.
4. **Fix the cards that can be fixed,** and have a fresh Opus check them blind.

| They said | The card | The word |
|---|---|---|
| Bad cut | cut again, or another line | stays |
| Makes no sense alone | longer clip, or a better context line | stays |
| Wrong meaning | looked up and corrected; other cards with the word checked | corrected |
| Transcription error | corrected if the audio is clear, else dropped | the real word replaces it |
| Too fast or unclear | gone | waits for a slower or clearer clip |
| Too hard | gone | waits until the words they tapped have had their own card |
| Knew it already | gone | known |
| Boring | gone | one level lower; twice on one topic, less of that topic |
| Just skip it | gone | rests until another episode has it; draw no conclusions |

5. **A fixed card is a new card with a new number,** first in the next batch. The old one stays as they left it in Anki: an update can't bring back a card they suspended.
6. **Log it** in [FEEDBACK.md](../FEEDBACK.md). One complaint fixes one card. The same one again becomes a rule in [cards.md](cards.md), tried first on cards they kept, with its price ("would have stopped 3 you kept").
7. **Answer on the website,** in at most four lines that name the cards, with at most one question. Mark the batch as read, with what changed, so the page can say the next batch is ready.
8. **Then make more cards,** until 20 plus a few spares are ready again.

**Never without asking:** spend transcription credits, mark a word as known that they didn't, change a level they set, add a show, let a second new thing through to reach 20, or delete anything. With fewer than 20 good cards, send fewer and say so.

**Is it getting better?** Count bad cards (the four fixes, too fast, too hard) apart from "not for you" (knew it, boring, skip). One batch of 20 proves little: 4 bad could just as well be 2 or 8. Compare three batches with three. When 4 or fewer of the last 60 were bad, and none had a wrong meaning, "just send 20" is safe.

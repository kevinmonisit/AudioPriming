# Cards from the website into Anki

website, open in the Claude app on the Mac → `audioprime-anki` ([server.py](server.py), a local MCP server) → AnkiConnect → Anki

- **It only adds the website's own cards.** It can't delete. Anything else in the file it gets is refused.
- **A card counts as added when it's found in Anki afterwards,** with its sound. The same card twice stays one card, and keeps its review dates and its deck.
- **Install:** `python3 server.py --install`, then restart the Claude app. It changes the app's settings, so ask the learner first. Run it again after changing `server.py`, because the app uses a copy.
- **Needs** the AnkiConnect add-on (2055492159), and Anki open.
- The two tools and their answers are described at the top of `server.py` and in its `TOOLS`. The website depends on them: change both together.

## Tests

```bash
python3 -m unittest discover -s mining/tools/anki/tests
```

`AUDIOPRIME_TEST_ANKI=http://127.0.0.1:8799` adds a test against a real Anki. **Never the learner's:** start a second one with its own empty folder (`Anki -b <folder>`), AnkiConnect copied into it on another port, and `ANKI_SINGLE_INSTANCE_KEY` and `LOGNAME` set to something else. `QT_QPA_PLATFORM=offscreen` keeps it off the screen.

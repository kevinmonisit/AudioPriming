---
name: manage-library
description: Rename, delete or list primed episodes in the audioPrime feed. Use when the user names an episode loosely (a word, part of a title, a show) and wants it renamed or deleted, or asks what's in their feed.
---

# Rename, delete or list primed episodes

The user names a primed episode loosely ("the Lecumberri one", "the spider story"). You find it, confirm it, then act. Run everything from the project root with `.venv/bin/python`.

## 1. Find it

```
.venv/bin/python priming/tools/library.py find <the user's words>
```

This prints the best matches, best first: score, slug, show, title and date added. To see everything instead, run `priming/tools/library.py list`.

## 2. Confirm which one

Pick the best match yourself, using the score plus what the user said (date, show, clip times). Then ask one yes/no question naming it in full:

> Delete **#192 – La Prisión Lecumberri (fragmento 8:00–8:30)**, added Nov 26?

If two matches are close, list them as numbered options instead and ask which. If nothing scores above about 0.4, say so and show `list`.

**Never rename or delete before the user says yes.** For a delete, also say it can't be undone from the feed. The work folder stays in `work/`, so the episode can be re-made without paying for the voice again.

## 3. Act, then publish

Rename (the user's new title, exactly as they gave it):
```
.venv/bin/python priming/tools/library.py rename <slug> <new title>
.venv/bin/python priming/tools/library.py upload
```

Delete:
```
.venv/bin/python priming/tools/library.py delete <slug>
.venv/bin/python priming/tools/library.py upload
```

`upload` publishes the new feed and removes a deleted episode's files from R2.

## 4. Report

One line each:
- what changed
- that Apple Podcasts picks it up on its next refresh (pull down in the show; it can take a little while)

For a delete, add that a copy already downloaded on the phone stays until they remove it in Podcasts.

## Notes

- A renamed episode keeps its new title even if it's re-made later.
- The audio file's built-in title isn't changed. Apple Podcasts shows the feed's title.
- Several at once ("delete all the test clips"): find each one, confirm them together as one list, then run `delete` for each and `upload` once.
- Never print the feed URL or the library token.

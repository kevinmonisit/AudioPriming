# audioPrime

Understand real Mexican Spanish, using the podcasts and videos you already like.

You give Claude a link. It can make two things from it:

```mermaid
flowchart TD
    link(["Podcast or video link"]) --> text["Transcript"]
    text --> prime["<b>Priming</b><br/>an episode you can follow"]
    text --> mine["<b>Mining</b><br/>cards for what's new to you"]
    prime --> pod(["Apple Podcasts"])
    mine --> anki(["Anki"])
```

## Priming

You hear a short English line, then the same thing in Spanish in the speaker's real voice, all the way through the episode.

```mermaid
flowchart LR
    en["<b>English voice</b><br/>And everything<br/>was really dark."] --> es["<b>Real speaker</b><br/>y todo estaba<br/>muy oscuro."]
    classDef en fill:#dbeafe,stroke:#2563eb,color:#111
    classDef es fill:#dcfce7,stroke:#16a34a,color:#111
    class en en
    class es es
```

[Listen to this example](priming/examples/example-01/example-01-prime-first.mp3) · [How priming works](priming/README.md)

## Mining

Each card plays a clip of the real audio with **one new word or expression** in it.

```mermaid
flowchart TD
    a["List every word<br/>and expression"] --> b["Set aside<br/>what you know"]
    b --> c["Rank the rest,<br/>most common first"]
    c --> d["Cut a clip and<br/>write the card"]
    d --> e["Take a batch from<br/>your private website"]
    e --> f(["Study it in Anki"])
    f -. "your feedback" .-> e
```

[How an episode becomes cards](mining/tools/episode/README.md) · [The card website](mining/site/README.md)

## What to say

Open this folder in Claude Code and ask:

| Say | You get |
|---|---|
| "Prime this" and a link | A primed episode in your feed |
| "What's in my feed?" | Your episodes, to rename or delete |
| "Make cards from this" and a link | New cards on your website |
| "Do my card feedback" | Bad cards fixed |

Transcribing is the only step here that costs credits. Claude always asks first.

## Setup

On a Mac:

```bash
brew install ffmpeg
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp secrets.example.env secrets.env   # then add your ELEVENLABS_API_KEY
```

Never commit `secrets.env`. Priming also needs [a voice and a place to upload](priming/README.md#setup).

## Find your way around

| Folder | What's in it |
|---|---|
| [`shared/`](shared) | Link to transcript |
| [`priming/`](priming) | Primed episodes |
| [`mining/`](mining) | Anki cards and the website |
| [`work/`](work) | Transcripts, one folder per source |

More: [the whole plan](PLAN.md) · [decisions and why](docs/decisions.md) · [glossary](GLOSSARY.md) · [notes for AI agents, with the tests](CLAUDE.md)

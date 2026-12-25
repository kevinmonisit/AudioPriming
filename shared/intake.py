"""Intake: turn a pasted link into a work folder with the audio, its details and a cost estimate.

Usage:
  .venv/bin/python shared/intake.py <link> [--clip 8:00-13:00] [--level intermediate] [--voice kokoro|elevenlabs]

Links:
  YouTube                       downloaded directly (yt-dlp)
  Spotify episode               title from Spotify's public oEmbed, then the same episode found in
                                Apple's podcast directory, which gives its public feed and audio
  Apple Podcasts episode        looked up in Apple's directory
If a podcast episode has no public audio, the same episode is searched on YouTube.

Writes work/<slug>/: source.json, source.mp3 (clipped if --clip), episode.json (to be filled in
by the prime writer). Nothing paid happens here; the cost estimate is printed at the end.
Podcast hosts insert ads per download. If the file is more than 5 s longer than the feed says, an `ads:` line
says how much, and the cost is for the ad-free length; shared/deads.py then removes them using a second copy (D17).
The default voice (Kokoro) is free, so the estimate covers transcription only; --voice elevenlabs adds the voice.
"""
import argparse
import difflib
import hashlib
import html
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger  # noqa: E402
from common import ROOT, decoded_seconds, ffmpeg_path, reencode_mp3, ytdlp_path  # noqa: E402

WORK = ROOT / "work"
CHARS_PER_MINUTE = 800   # English prime characters per minute of Spanish (measured on Examples 01/02)
UA = {"User-Agent": "audioPrime-natural/1.0"}


def get_json(url: str) -> dict:
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())


def norm(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t.lower())).strip()


def similarity(a: str, b: str) -> float:
    a, b = norm(a), norm(b)
    return 1.0 if a and (a in b or b in a) else difflib.SequenceMatcher(None, a, b).ratio()


def slugify(t: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", norm(t))).strip("-")[:40] or "show"


def strip_html(t: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "\n", t or "")).strip()


# ---- resolvers: each returns source details plus where to get the audio ------------------
def from_youtube(url: str) -> dict:
    v = json.loads(subprocess.run([ytdlp_path(), "-J", "--skip-download", url],
                                  capture_output=True, text=True, check=True).stdout)
    ch = json.loads(subprocess.run([ytdlp_path(), "-J", "--flat-playlist", "--playlist-items", "0", v["channel_url"]],
                                   capture_output=True, text=True, check=True).stdout)
    avatar = next((t["url"] for t in ch.get("thumbnails", []) if t.get("id") == "avatar_uncropped"), None)
    return {"kind": "youtube", "url": f"https://www.youtube.com/watch?v={v['id']}", "id": v["id"],
            "title": v["title"], "channel": v["channel"], "channel_id": v["channel_id"],
            "channel_url": v["channel_url"], "handle": v.get("uploader_id"),
            "description": v.get("description") or "", "duration": v.get("duration"),
            "thumbnail": f"https://i.ytimg.com/vi/{v['id']}/maxresdefault.jpg", "avatar": avatar,
            "audio": {"youtube": v["id"]}}


def from_apple_result(r: dict, pasted: str) -> dict:
    feed = r.get("feedUrl") or ""
    art = r.get("artworkUrl600") or r.get("artworkUrl160")
    return {"kind": "podcast", "url": pasted, "id": "pod-" + hashlib.sha1(str(r["trackId"]).encode()).hexdigest()[:10],
            "title": r["trackName"], "channel": r["collectionName"],
            "channel_id": "feed-" + hashlib.sha1(feed.encode()).hexdigest()[:10],
            "channel_url": r.get("collectionViewUrl") or feed, "handle": slugify(r["collectionName"]),
            "description": strip_html(r.get("description") or r.get("shortDescription") or ""),
            "duration": (r.get("trackTimeMillis") or 0) / 1000 or None,
            "thumbnail": art, "avatar": art, "feed": feed, "apple_track_id": r["trackId"],
            "audio": {"url": r.get("episodeUrl")}}


def apple_search_episode(title: str) -> tuple[dict | None, float]:
    q = urllib.parse.urlencode({"media": "podcast", "entity": "podcastEpisode", "limit": 10, "term": title})
    results = get_json(f"https://itunes.apple.com/search?{q}").get("results", [])
    scored = sorted(((similarity(title, r.get("trackName", "")), r) for r in results), key=lambda x: -x[0])
    return (scored[0][1], scored[0][0]) if scored else (None, 0.0)


def from_spotify(url: str) -> dict:
    o = get_json("https://open.spotify.com/oembed?" + urllib.parse.urlencode({"url": url}))
    title = o.get("title") or ""
    r, score = apple_search_episode(title)
    if r and score >= 0.8 and r.get("episodeUrl"):
        d = from_apple_result(r, url)
        d["match"] = {"via": "Apple podcast directory", "spotify_title": title, "score": round(score, 2)}
        return d
    return from_youtube_search(title, url, reason="no public feed found for this Spotify episode")


def from_apple(url: str) -> dict:
    track = urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("i", [None])[0]
    coll = re.search(r"/id(\d+)", url)
    if not (track and coll):
        raise SystemExit("Apple Podcasts link must point to an episode (…/id<show>?i=<episode>)")
    res = get_json(f"https://itunes.apple.com/lookup?id={coll.group(1)}&entity=podcastEpisode&limit=300")
    r = next((x for x in res.get("results", []) if str(x.get("trackId")) == track), None)
    if not r:
        raise SystemExit("That episode isn't in Apple's directory listing (it may be too old); try its YouTube link")
    return from_apple_result(r, url)


def from_youtube_search(title: str, pasted: str, reason: str) -> dict:
    out = subprocess.run([ytdlp_path(), "-J", "--flat-playlist", f"ytsearch5:{title}"],
                         capture_output=True, text=True, check=True).stdout
    entries = json.loads(out).get("entries", [])
    best = max(entries, key=lambda e: similarity(title, e.get("title", "")), default=None)
    if not best or similarity(title, best.get("title", "")) < 0.6:
        raise SystemExit(f"Can't make this one: {reason}, and no matching YouTube video was found.")
    d = from_youtube(f"https://www.youtube.com/watch?v={best['id']}")
    d["match"] = {"via": "YouTube search", "reason": reason, "looked_for": title,
                  "score": round(similarity(title, best.get("title", "")), 2)}
    d["pasted"] = pasted
    return d


def resolve(link: str) -> dict:
    host = urllib.parse.urlparse(link).netloc.lower()
    if "youtube.com" in host or "youtu.be" in host:
        return from_youtube(link)
    if "spotify.com" in host:
        if "/episode/" not in link:
            raise SystemExit("Paste a Spotify *episode* link (open.spotify.com/episode/…), not a show.")
        return from_spotify(link)
    if "podcasts.apple.com" in host:
        return from_apple(link)
    raise SystemExit("Supported links: YouTube, Spotify episodes, Apple Podcasts episodes.")


# ---- download and clip ------------------------------------------------------------------
def parse_time(t: str) -> float:
    parts = [float(x) for x in t.split(":")]
    return sum(v * 60 ** (len(parts) - 1 - k) for k, v in enumerate(parts))


def fetch_audio(src: dict, folder: Path) -> Path:
    """Downloads once; a podcast's raw size and SHA-256 are kept in src['audio'] (deads.py compares a second copy to them)."""
    full = folder / "full.mp3"
    if full.exists():
        return full
    if "youtube" in src["audio"]:
        subprocess.run([ytdlp_path(), "-x", "--audio-format", "mp3", "--audio-quality", "2", "-o",
                        str(folder / "full.%(ext)s"), f"https://www.youtube.com/watch?v={src['audio']['youtube']}"],
                       check=True, capture_output=True)
    else:
        tmp = folder / "full.download"
        req = urllib.request.Request(src["audio"]["url"], headers=UA)
        h = hashlib.sha256()
        with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
                h.update(chunk)
        src["audio"]["download_bytes"], src["audio"]["download_sha256"] = tmp.stat().st_size, h.hexdigest()
        reencode_mp3(tmp, full)
        tmp.unlink()
    return full


def ads_report(src: dict, folder: Path, full: Path) -> tuple[str, float | None]:
    """The `ads:` line, and the length (seconds) the cost should be based on when ads are expected (else None)."""
    if src["kind"] != "podcast":
        return "", None
    done = folder / "ads.json"
    if done.exists() and json.loads(done.read_text()).get("status") == "ok":
        r = json.loads(done.read_text())
        return f"ads:     already removed ({len(r['cuts'])}, {mmss(r['removed_seconds'])}); source.mp3 is the ad-free file", None
    feed = src.get("duration")
    if not feed:
        return "ads:     can't be checked (the feed gives no episode length); no ads will be removed unless you say otherwise", None
    real = decoded_seconds(full)
    gap = real - feed
    if gap <= 5:
        return f"ads:     none expected (file {mmss(real)}, feed {mmss(feed)})", None
    size = src["audio"].get("download_bytes") or full.stat().st_size
    return (f"ads:     ~{mmss(gap)} inserted (file {mmss(real)}, feed {mmss(feed)}); "
            f"removing them needs a second copy ({size / 1e6:.0f} MB)"), feed


def mmss(s: float) -> str:
    return f"{int(round(s)) // 60}:{int(round(s)) % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("link")
    ap.add_argument("--clip", help="only this part of the source, e.g. 8:00-13:00")
    ap.add_argument("--level", default="intermediate", choices=["beginner", "intermediate", "advanced"])
    ap.add_argument("--voice", default="kokoro", choices=["kokoro", "elevenlabs"],
                    help="English voice for the cost estimate (kokoro is free)")
    a = ap.parse_args()

    src = resolve(a.link)
    slug = src["id"] + (f"-{a.clip.replace(':', '').replace('-', '_')}" if a.clip else "")
    folder = WORK / slug
    folder.mkdir(parents=True, exist_ok=True)
    old = folder / "source.json"
    if old.exists():   # a re-run keeps what an earlier run learned (the download's size and hash, an ad-free clip)
        prev = json.loads(old.read_text())
        src["audio"].update({k: v for k, v in prev.get("audio", {}).items() if k.startswith("download_")})
        if "clip_timeline" in prev:
            src["clip_timeline"] = prev["clip_timeline"]
    full = fetch_audio(src, folder)
    clean = folder / "clean.mp3"
    source = folder / "source.mp3"
    if a.clip:   # clip times refer to the ad-free timeline once ads are removed
        start, end = (parse_time(x) for x in a.clip.split("-"))
        subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
                        "-i", str(clean if clean.exists() else full), "-c:a", "libmp3lame", "-q:a", "2", str(source)], check=True)
    elif not source.exists():
        source.symlink_to(full.name)
    dur = float(subprocess.run([ffmpeg_path().replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(source)],
                               capture_output=True, text=True, check=True).stdout)
    (folder / "source.json").write_text(json.dumps(src, ensure_ascii=False, indent=1))
    ep = folder / "episode.json"
    if not ep.exists():
        clip = a.clip.replace("-", "–") if a.clip else None
        ep.write_text(json.dumps({"source_url": src["url"], "level": a.level, "clip": clip,
                                  "prime_writer": "Claude Opus 5.6 (Claude Code)", "summary_en": None,
                                  "chapters": []}, ensure_ascii=False, indent=1))

    ads_line, feed_len = ads_report(src, folder, full)
    # ads expected: the cost is for the ad-free length (a clip is cut from the ad-free file, so it keeps its own length)
    minutes = (feed_len if feed_len and not a.clip else dur) / 60
    print(f"folder:  {folder.relative_to(ROOT)}")
    print(f"title:   {src['title']}")
    print(f"show:    {src['channel']}")
    if "match" in src:
        m = src["match"]
        print(f"matched: via {m['via']} (similarity {m['score']})" + (f" — {m['reason']}" if "reason" in m else ""))
    print(f"length:  {mmss(minutes * 60)}" + (f" (clip {a.clip})" if a.clip else "") + (f" after removing ads (file {mmss(dur)})" if feed_len and not a.clip else ""))
    if ads_line:
        print(ads_line)
    print(f"cost:    {ledger.estimate(int(minutes * CHARS_PER_MINUTE), minutes, voice=a.voice == "elevenlabs")}")


if __name__ == "__main__":
    main()

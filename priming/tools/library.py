"""The local library: primed episodes, the feed and episode pages.

One feed holds every primed episode. Shows (one per YouTube channel or podcast) are only
labels on each episode (shown as its author in the feed).
The library folder mirrors the R2 bucket exactly, so publishing is just an upload:

  library/<token>/feed.xml          the podcast feed you follow
                  cover.jpg         the feed's cover
                  logos/<show>.jpg  each show's square logo (for the site)
                  episodes/<ep>/    audio-vN.m4a, art.jpg, chapters.json,
                                    index.html (full text), episode.json

Usage:
  .venv/bin/python priming/tools/library.py add <example dir> [chunks file]   package a primed episode
  .venv/bin/python priming/tools/library.py render                            rebuild the feed and every page
  .venv/bin/python priming/tools/library.py upload                            send new or changed files to R2
  .venv/bin/python priming/tools/library.py list                              every primed episode with its slug
  .venv/bin/python priming/tools/library.py find <words>                      best matches for a title, show or word
  .venv/bin/python priming/tools/library.py rename <slug> <new title>         rename (kept even if it's re-made)
  .venv/bin/python priming/tools/library.py delete <slug>                     remove it from the library and the feed
Rename and delete change the local library; `upload` then publishes the change to R2.

<example dir> needs: <output>.mp3 + .timing.json (from build_example.py), the chunks
file, scribe.json, and episode.json (source_url, level, summary_en, chapters, ...).
"""
import html
import json
import secrets as pysecrets
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))  # common, ledger
from common import ROOT, SECRETS_FILE, ffmpeg_path, secret, ytdlp_path  # noqa: E402

FF = ffmpeg_path()
LIB = ROOT / "library"
CACHE = LIB / "_cache"
ART_SIZE = 1400
LEVELS = {"beginner": ("principiante", "6–14"), "intermediate": ("intermedio", "8–22"),
          "advanced": ("avanzado", "10–32")}
MODE_NAMES = {"P": "inglés primero", "S": "español, inglés, español", "N": "solo español"}


# ---- settings ---------------------------------------------------------------
def token() -> str:
    """The random folder everything lives under (the unguessable part of every address)."""
    try:
        return secret("LIBRARY_TOKEN")
    except SystemExit:
        t = pysecrets.token_hex(16)
        with SECRETS_FILE.open("a") as f:
            f.write(f"LIBRARY_TOKEN={t}\n")
        return t


def base_url() -> str:
    try:
        return secret("PUBLIC_BASE_URL").rstrip("/")
    except SystemExit:
        return "https://PUBLIC-BASE-URL-NOT-SET.r2.dev"


def root() -> Path:
    return LIB / token()


def url(path: Path) -> str:
    return f"{base_url()}/{path.relative_to(LIB).as_posix()}"


# ---- helpers ----------------------------------------------------------------
def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def fetch(u: str, dest: Path) -> Path:
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        dest.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return dest


def square_art(src: Path, dest: Path):
    """Square image: the picture centred on a blurred, zoomed copy of itself."""
    s = ART_SIZE
    run([FF, "-v", "error", "-y", "-i", str(src), "-filter_complex",
         f"[0]scale={s}:{s}:force_original_aspect_ratio=increase,crop={s}:{s},boxblur=40:2,eq=brightness=-0.08[bg];"
         f"[0]scale={s}:{s}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2",
         "-frames:v", "1", "-q:v", "3", str(dest)])


def duration(path: Path) -> float:
    p = subprocess.run([FF.replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(p.stdout.strip())


def hms(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


def source_info(source_url: str, folder: Path | None = None) -> dict:
    """Title, channel, description and art for a source (cached; no audio download).
    A work folder made by intake.py already has these in source.json (YouTube or podcast)."""
    if folder and (folder / "source.json").exists():
        return json.loads((folder / "source.json").read_text())
    for f in (CACHE / "sources").glob("*.json"):
        d = json.loads(f.read_text())
        if d["url"] == source_url:
            return d
    v = json.loads(subprocess.run([ytdlp_path(), "-J", "--skip-download", source_url],
                                  capture_output=True, text=True, check=True).stdout)
    ch = json.loads(subprocess.run([ytdlp_path(), "-J", "--flat-playlist", "--playlist-items", "0", v["channel_url"]],
                                   capture_output=True, text=True, check=True).stdout)
    avatar = next((t["url"] for t in ch.get("thumbnails", []) if t.get("id") == "avatar_uncropped"), None)
    d = {"url": source_url, "id": v["id"], "title": v["title"], "channel": v["channel"],
         "channel_id": v["channel_id"], "channel_url": v["channel_url"], "handle": v.get("uploader_id"),
         "description": v.get("description") or "", "duration": v.get("duration"),
         "upload_date": v.get("upload_date"),
         "thumbnail": f"https://i.ytimg.com/vi/{v['id']}/maxresdefault.jpg", "avatar": avatar}
    cached = CACHE / "sources" / f"{v['id']}.json"
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    return d


def chunk_texts(ex: Path, spec: dict) -> list[str]:
    """Spanish text of each chunk: item indices (i0/i1) if given, else build_example.py's first/last-word matching."""
    items = [w for w in json.loads((ex / "scribe.json").read_text())["words"] if w["type"] != "spacing"]
    out, cur = [], 0
    for c in spec["chunks"]:
        if "i0" in c:
            out.append(" ".join(items[k]["text"] for k in range(c["i0"], c["i1"] + 1) if items[k]["type"] == "word"))
            cur = c["i1"] + 1
            continue
        a = next(k for k in range(cur, len(items)) if items[k]["type"] == "word" and items[k]["text"] == c["first"])
        b = next(k for k in range(a, len(items)) if items[k]["type"] == "word" and items[k]["text"] == c["last"])
        out.append(" ".join(items[k]["text"] for k in range(a, b + 1) if items[k]["type"] == "word"))
        cur = b + 1
    return out


# ---- add a primed episode -----------------------------------------------------
FEED_TITLE = "audioPrime"


def make_cover(dest: Path):
    """A simple cover: the feed name on a warm background."""
    from PIL import Image, ImageDraw, ImageFont
    s = ART_SIZE
    bold = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    img = Image.new("RGB", (s, s), "#b4532a")
    d = ImageDraw.Draw(img)
    d.text((s / 2, s * 0.44), FEED_TITLE, font=ImageFont.truetype(bold, 230), fill="#fbfaf7", anchor="mm")
    d.text((s / 2, s * 0.62), "EN  →  ES", font=ImageFont.truetype(bold, 110), fill="#f3d2bf", anchor="mm")
    img.save(dest, quality=90)


def voice_name(ex: Path, name: str) -> str:
    """The English voice build_example.py wrote beside the mix. Builds from before D16 have no file and were all George."""
    f = ex / f"{name}.voice.json"
    return json.loads(f.read_text())["voice"] if f.exists() else "George (ElevenLabs Flash v2.5)"


def add(ex: Path, spec_file: str = "chunks.json"):
    ex = ex.resolve()
    spec = json.loads((ex / spec_file).read_text())
    meta = json.loads((ex / "episode.json").read_text())
    name = spec.get("output", "example")
    mix, timing = ex / f"{name}.mp3", json.loads((ex / f"{name}.timing.json").read_text())
    src = source_info(meta["source_url"], ex)
    level = meta.get("level", "intermediate")
    r = root()
    (r / "episodes").mkdir(parents=True, exist_ok=True)
    if not (r / "cover.jpg").exists():
        make_cover(r / "cover.jpg")

    # show: a label per YouTube channel, with its logo for the site
    show = {"slug": (src.get("handle") or src["channel_id"]).lstrip("@").lower(),
            "name": src["channel"], "url": src["channel_url"]}
    logo = r / "logos" / f"{show['slug']}.jpg"
    if not logo.exists():
        logo.parent.mkdir(exist_ok=True)
        square_art(fetch(src["avatar"] or src["thumbnail"], CACHE / "art" / f"{src['channel_id']}.img"), logo)

    # episode: one per source and level; a re-make at the same level replaces it
    ep_slug = src["id"] + ("" if level == "intermediate" else f"-{level}") + (
        f"-{meta['clip']}".replace("–", "-").replace(":", "") if meta.get("clip") else "")
    edir = r / "episodes" / ep_slug
    old = json.loads((edir / "episode.json").read_text()) if (edir / "episode.json").exists() else None
    version = (old["version"] + 1) if old else 1
    if edir.exists():
        for f in edir.glob("audio-v*.m4a"):
            f.unlink()
    edir.mkdir(parents=True, exist_ok=True)

    title = src["title"]
    if meta.get("clip"):
        title += f" (fragmento {meta['clip']})"
    if level != "intermediate":
        title += f" ({LEVELS[level][0]})"
    title_custom = bool(old and old.get("title_custom"))
    if title_custom:   # you renamed it: a re-make keeps your title
        title = old["title"]

    # chapters: each starts where its first chunk's first piece starts
    first_piece = {}
    for p in timing:
        first_piece.setdefault(p["chunk"], p["start"])
    total = duration(mix)
    starts = [0.0 if i == 0 else max(0.0, first_piece[c["chunk"]] - 0.3) for i, c in enumerate(meta["chapters"])]
    chapters = [{"start": round(s, 2), "title": c["title"], "chunk": c["chunk"]}
                for s, c in zip(starts, meta["chapters"])]

    # audio: AAC in M4A with embedded chapters
    def esc(t):
        return "".join("\\" + ch if ch in "=;#\\\n" else ch for ch in t)
    ffmeta = [";FFMETADATA1", f"title={esc(title)}", f"artist={esc(src['channel'])}",
              f"album={FEED_TITLE}", "genre=Podcast"]
    for i, c in enumerate(chapters):
        end = chapters[i + 1]["start"] if i + 1 < len(chapters) else total
        ffmeta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(c['start'] * 1000)}", f"END={int(end * 1000)}",
                   f"title={esc(c['title'])}"]
    mf = edir / ".ffmeta.txt"
    mf.write_text("\n".join(ffmeta) + "\n")
    audio = edir / f"audio-v{version}.m4a"
    run([FF, "-v", "error", "-y", "-i", str(mix), "-i", str(mf), "-map", "0:a", "-map_metadata", "1",
         "-map_chapters", "1", "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-movflags", "+faststart", str(audio)])
    mf.unlink()
    (edir / "chapters.json").write_text(json.dumps(
        {"version": "1.2.0", "chapters": [{"startTime": c["start"], "title": c["title"]} for c in chapters]},
        ensure_ascii=False, indent=1))
    square_art(fetch(src["thumbnail"], CACHE / "art" / f"{src['id']}.jpg"), edir / "art.jpg")

    # recipe: everything that shaped this primed episode
    modes = [m for m in MODE_NAMES if any(c["mode"] == m for c in spec["chunks"])]
    texts = chunk_texts(ex, spec)
    recipe = {
        "Fuente": src["title"], "Canal": src["channel"], "Enlace": src["url"],
        "Fragmento": meta.get("clip"),
        "Nivel": f"{LEVELS[level][0]} ({LEVELS[level][1]} sílabas por chunk)",
        "Modo": ", ".join(MODE_NAMES[m] for m in modes),
        "Voz en inglés": voice_name(ex, name),
        "Primes escritos por": meta.get("prime_writer", "Claude (Claude Code)"),
        "Transcripción": "ElevenLabs Scribe v2",
        "Chunks": f"{len(spec['chunks'])} ({sum(1 for c in spec['chunks'] if c.get('prime'))} con prime)",
        "Duración del episodio": hms(total),
        "Hecho": datetime.now().strftime("%Y-%m-%d"),
    }
    recipe = {k: v for k, v in recipe.items() if v}
    rows = [{"n": k + 1, "mode": c["mode"], "es": texts[k], "en": c.get("prime"),
             "t": first_piece.get(k + 1)} for k, c in enumerate(spec["chunks"])]
    (edir / "episode.json").write_text(json.dumps({
        "slug": ep_slug, "version": version, "title": title, "title_custom": title_custom, "summary_en": meta["summary_en"],
        "level": level, "show": show, "source": src, "recipe": recipe, "chapters": chapters, "rows": rows,
        "audio": audio.name, "bytes": audio.stat().st_size, "duration": total,
        "added": (old or {}).get("added", datetime.now(timezone.utc).isoformat()),
        "updated": datetime.now(timezone.utc).isoformat()}, ensure_ascii=False, indent=1))
    render_all()
    print(f"{'replaced' if old else 'added'}: {title} -> {edir.relative_to(LIB)}")
    print(f"feed: {url(r / 'feed.xml')}")


# ---- rendering ----------------------------------------------------------------
def episodes() -> list[dict]:
    eps = [json.loads(f.read_text()) for f in (root() / "episodes").glob("*/episode.json")]
    return sorted(eps, key=lambda e: e["added"], reverse=True)


def show_notes(ep: dict, page: str) -> str:
    e = html.escape
    chap = "".join(f"<li>{hms(c['start'])} {e(c['title'])}</li>" for c in ep["chapters"])
    rec = "".join(f"<li>{e(k)}: {e(str(v))}</li>" for k, v in ep["recipe"].items())
    return (f"<p>{e(ep['summary_en'])}</p>"
            f"<p><a href=\"{e(page)}\">Texto completo (español / inglés)</a> · "
            f"<a href=\"{e(ep['source']['url'])}\">Original</a></p>"
            f"<p><b>Capítulos</b></p><ul>{chap}</ul><p><b>Receta</b></p><ul>{rec}</ul>")


def render_all():
    """Rebuild every episode page and the one feed."""
    r = root()
    e = html.escape
    items = []
    for ep in episodes():
        edir = r / "episodes" / ep["slug"]
        page = url(edir / "index.html")
        (edir / "index.html").write_text(episode_page(ep), encoding="utf-8")
        items.append(f"""  <item>
    <title>{e(ep['title'])}</title>
    <itunes:author>{e(ep['show']['name'])}</itunes:author>
    <guid isPermaLink="false">{e(ep['slug'])}</guid>
    <pubDate>{format_datetime(datetime.fromisoformat(ep['added']))}</pubDate>
    <enclosure url="{e(url(edir / ep['audio']))}" length="{ep['bytes']}" type="audio/x-m4a"/>
    <itunes:duration>{int(ep['duration'])}</itunes:duration>
    <itunes:image href="{e(url(edir / 'art.jpg'))}?v={ep['version']}"/>
    <podcast:chapters url="{e(url(edir / 'chapters.json'))}" type="application/json+chapters"/>
    <link>{e(page)}</link>
    <description><![CDATA[{show_notes(ep, page)}]]></description>
  </item>""")
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:podcast="https://podcastindex.org/namespace/1.0">
<channel>
  <title>{FEED_TITLE}</title>
  <link>{e(url(r / 'feed.xml'))}</link>
  <language>es</language>
  <description>Your primed episodes: natural English before each piece of Spanish.</description>
  <itunes:author>audioPrime Natural</itunes:author>
  <itunes:image href="{e(url(r / 'cover.jpg'))}"/>
  <itunes:category text="Education"><itunes:category text="Language Learning"/></itunes:category>
  <itunes:explicit>false</itunes:explicit>
  <itunes:block>Yes</itunes:block>
  <itunes:type>episodic</itunes:type>
{chr(10).join(items)}
</channel>
</rss>
"""
    (r / "feed.xml").write_text(feed, encoding="utf-8")
    print(f"rendered feed: {len(items)} episode(s)")


def episode_page(ep: dict) -> str:
    e = html.escape
    chap_at = {c["chunk"]: c["title"] for c in ep["chapters"]}
    rows = []
    for r in ep["rows"]:
        if r["n"] in chap_at:
            rows.append(f'<tr class="chap"><td colspan="3">{e(chap_at[r["n"]])}</td></tr>')
        en = e(r["en"]) if r["en"] else '<span class="muted">(solo español)</span>'
        t = hms(r["t"]) if r["t"] is not None else ""
        rows.append(f'<tr><td class="t">{t}</td><td lang="es">{e(r["es"])}</td><td lang="en">{en}</td></tr>')
    rec = "".join(f"<tr><th>{e(k)}</th><td>{e(str(v))}</td></tr>" for k, v in ep["recipe"].items())
    desc = e(ep["source"]["description"]).replace("\n", "<br>")
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(ep['title'])}</title>
<style>
:root{{--bg:#fbfaf7;--fg:#1d1c1a;--muted:#6b6861;--line:#e4e1da;--accent:#b4532a;--chap:#f2eee6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161514;--fg:#ecebe8;--muted:#9a968f;--line:#2e2c29;--accent:#e08a5e;--chap:#211f1d}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 -apple-system,system-ui,sans-serif}}
main{{max-width:860px;margin:0 auto;padding:24px 16px 64px}}
header{{display:flex;gap:16px;align-items:center}} header img{{width:96px;height:96px;border-radius:12px}}
h1{{font-size:1.35rem;margin:0 0 4px}} .muted{{color:var(--muted)}} a{{color:var(--accent)}}
table{{width:100%;border-collapse:collapse}} td,th{{padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}}
td.t{{color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap;width:3.5em}}
tr.chap td{{background:var(--chap);font-weight:600;padding-top:14px}}
.recipe th{{font-weight:500;color:var(--muted);width:40%}}
@media (max-width:600px){{.chunks td[lang=en]{{display:block;padding-top:0;color:var(--muted)}} .chunks td[lang=es]{{display:block;border:0}} .chunks td.t{{display:none}}}}
</style></head><body><main>
<header><img src="art.jpg" alt=""><div><h1>{e(ep['title'])}</h1>
<div class="muted">{e(ep['show']['name'])} · <a href="{e(ep['source']['url'])}">original</a></div></div></header>
<p>{e(ep['summary_en'])}</p>
<h2>Texto completo</h2>
<table class="chunks">{''.join(rows)}</table>
<h2>Receta</h2><table class="recipe">{rec}</table>
<h2>Del original</h2><p class="muted">{desc}</p>
</main></body></html>
"""


CONTENT_TYPES = {".xml": "application/rss+xml; charset=utf-8", ".m4a": "audio/mp4", ".jpg": "image/jpeg",
                 ".json": "application/json; charset=utf-8", ".html": "text/html; charset=utf-8"}


def upload():
    """Send new or changed library files to the R2 bucket (via wrangler; you must be logged in)."""
    import hashlib
    bucket = secret("R2_BUCKET")
    state_file = LIB / ".uploaded.json"
    done = json.loads(state_file.read_text()) if state_file.exists() else {}
    files = [f for f in sorted(root().rglob("*")) if f.is_file() and f.suffix in CONTENT_TYPES]
    sent = 0
    for f in files:
        key = f.relative_to(LIB).as_posix()
        digest = hashlib.sha256(f.read_bytes()).hexdigest()
        if done.get(key) == digest:
            continue
        cache = "no-cache" if f.suffix in (".xml", ".html", ".json") else "public, max-age=31536000"
        subprocess.run(["npx", "--yes", "wrangler", "r2", "object", "put", f"{bucket}/{key}", "--remote",
                        "--file", str(f), "--content-type", CONTENT_TYPES[f.suffix], "--cache-control", cache],
                       check=True, capture_output=True)
        done[key] = digest
        state_file.write_text(json.dumps(done, indent=1))
        sent += 1
        print(f"uploaded {key.split('/', 1)[1]}")
    # the bucket mirrors the library: anything uploaded before but gone locally is deleted
    current = {f.relative_to(LIB).as_posix() for f in files}
    removed = [k for k in done if k not in current]
    for key in removed:
        subprocess.run(["npx", "--yes", "wrangler", "r2", "object", "delete", f"{bucket}/{key}", "--remote"],
                       check=True, capture_output=True)
        del done[key]
        state_file.write_text(json.dumps(done, indent=1))
        print(f"deleted {key.split('/', 1)[1]}")
    print(f"{sent} uploaded, {len(removed)} deleted, {len(files) - sent} unchanged")


# ---- managing primed episodes ------------------------------------------------
def list_all():
    eps = episodes()
    total = sum(e["bytes"] for e in eps)
    print(f"{len(eps)} primed episode(s), {total / 1e6:.1f} MB")
    for ep in eps:
        print(f"  {ep['slug']:<28} [{ep['show']['name']}] {ep['title']} "
              f"({hms(ep['duration'])}, {LEVELS[ep['level']][0]}, added {ep['added'][:10]})")


def norm(t: str) -> str:
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", t)).strip()


def find(query: str, limit: int = 5):
    """Rank primed episodes by how well their title, show and slug match the words given."""
    import difflib
    q = norm(query)
    words = q.split()
    scored = []
    for ep in episodes():
        hay = norm(f"{ep['title']} {ep['show']['name']} {ep['slug']} {ep.get('recipe', {}).get('Fragmento', '')}")
        hits = sum(1 for w in words if w in hay) / max(len(words), 1)
        ratio = difflib.SequenceMatcher(None, q, norm(ep["title"])).ratio()
        scored.append((round(0.7 * hits + 0.3 * ratio, 2), ep))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        print("The library is empty.")
    for score, ep in scored[:limit]:
        print(f"  {score:.2f}  {ep['slug']:<28} [{ep['show']['name']}] {ep['title']} (added {ep['added'][:10]})")


def episode_dir(slug: str) -> Path:
    import re
    if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
        raise SystemExit(f"not a slug: {slug!r}")
    edir = root() / "episodes" / slug
    if not (edir / "episode.json").exists():
        raise SystemExit(f"no primed episode {slug!r}; run `library.py list`")
    return edir


def rename(slug: str, title: str):
    title = " ".join(title.split())
    if not title or len(title) > 200:
        raise SystemExit("the new title must be 1–200 characters")
    edir = episode_dir(slug)
    ep = json.loads((edir / "episode.json").read_text())
    old = ep["title"]
    ep.update(title=title, title_custom=True, updated=datetime.now(timezone.utc).isoformat())
    (edir / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1))
    render_all()
    print(f"renamed: {old}  ->  {title}  (run `library.py upload` to publish)")


def delete(slug: str):
    import shutil
    edir = episode_dir(slug)
    title = json.loads((edir / "episode.json").read_text())["title"]
    shutil.rmtree(edir)
    render_all()
    print(f"deleted: {title}  (run `library.py upload` to remove it from R2 and the feed)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add(Path(sys.argv[2]), *(sys.argv[3:4]))
    elif cmd == "render":
        render_all()
    elif cmd == "upload":
        upload()
    elif cmd == "find":
        find(" ".join(sys.argv[2:]))
    elif cmd == "rename":
        rename(sys.argv[2], " ".join(sys.argv[3:]))
    elif cmd == "delete":
        delete(sys.argv[2])
    else:
        list_all()

"""The credit ledger: your ElevenLabs balance, monthly reset, and what each primed episode used.

Kept in ledger.json (git-ignored; on this Mac only). Your stated balance always wins.

Usage:
  .venv/bin/python shared/ledger.py                       show balance and recent use
  .venv/bin/python shared/ledger.py set --plan Creator --monthly 100000 --reset-day 14 --balance 87000
  .venv/bin/python shared/ledger.py estimate --chars 42000          cost check for an ElevenLabs voice run
  .venv/bin/python shared/ledger.py estimate --stt-minutes 30 --no-voice   transcription only (Kokoro voice)
  .venv/bin/python shared/ledger.py record "label" --chars 42000 [--stt-minutes 60]

Rates are assumptions until checked against your ElevenLabs usage page.
"""
import argparse
import json
from datetime import date, datetime
from pathlib import Path

from common import ROOT

FILE = ROOT / "ledger.json"
TTS_CREDITS_PER_CHAR = 0.5   # ElevenLabs Flash v2.5, only for build_example.py --voice elevenlabs (the default Kokoro voice is free, D16); assumed, confirm on the usage page
STT_CREDITS_PER_MINUTE = None  # Scribe: unknown how your plan counts it; tracked in minutes until confirmed


def load() -> dict:
    if FILE.exists():
        return json.loads(FILE.read_text())
    return {"plan": None, "monthly": None, "reset_day": None, "balance": None, "as_of": None, "entries": []}


def save(d: dict):
    FILE.write_text(json.dumps(d, indent=1))


def last_reset(reset_day: int, today: date) -> date:
    if today.day >= reset_day:
        return today.replace(day=min(reset_day, 28))
    prev = today.replace(day=1)
    prev = prev.replace(year=prev.year - 1, month=12) if prev.month == 1 else prev.replace(month=prev.month - 1)
    return prev.replace(day=min(reset_day, 28))


def current(d: dict) -> dict:
    """Apply a monthly reset if one has passed since the balance was last set or reset."""
    if d["balance"] is None or not d["reset_day"] or not d["monthly"]:
        return d
    r = last_reset(d["reset_day"], date.today())
    if date.fromisoformat(d["as_of"]) < r:
        d["balance"], d["as_of"] = d["monthly"], r.isoformat()
        d["entries"].append({"when": r.isoformat(), "label": "monthly reset", "credits": 0, "balance": d["balance"]})
        save(d)
    return d


def cost(chars: int, stt_minutes: float = 0) -> float:
    c = chars * TTS_CREDITS_PER_CHAR
    if STT_CREDITS_PER_MINUTE:
        c += stt_minutes * STT_CREDITS_PER_MINUTE
    return c


def estimate(chars: int, stt_minutes: float = 0, voice: bool = True) -> str:
    """voice=False: the English voice is free (Kokoro), so only transcription is counted."""
    d = current(load())
    c = cost(chars if voice else 0, stt_minutes)
    line = f"about {c:,.0f} credits for the English voice" if voice else "no credits for the English voice (Kokoro, free)"
    if stt_minutes and not STT_CREDITS_PER_MINUTE:
        line += f"{', plus' if voice else ';'} {stt_minutes:.0f} min of transcription (rate unconfirmed)"
    if d["balance"] is None:
        return line + "; balance unknown (run: ledger.py set ...)"
    left = d["balance"] - c
    return line + (f"; you'd have ~{left:,.0f} left" if left >= 0 else f"; NOT ENOUGH: you have ~{d['balance']:,.0f}")


def record(label: str, chars: int, stt_minutes: float = 0):
    d = current(load())
    c = cost(chars, stt_minutes)
    if d["balance"] is not None:
        d["balance"] -= c
    d["entries"].append({"when": datetime.now().isoformat(timespec="minutes"), "label": label, "chars": chars,
                         "stt_minutes": stt_minutes, "credits": c, "balance": d["balance"]})
    save(d)


def show():
    d = current(load())
    if d["balance"] is None:
        print("No balance set yet. Tell Claude your plan, balance and reset day.")
    else:
        print(f"{d['plan'] or 'plan ?'}: ~{d['balance']:,.0f} of {d['monthly']:,} credits left "
              f"(as of {d['as_of']}, resets on day {d['reset_day']})")
    for e in d["entries"][-10:]:
        print(f"  {e['when']}  {e['label']}: {e.get('credits', 0):,.0f} credits")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="show", choices=["show", "set", "estimate", "record"])
    ap.add_argument("label", nargs="?")
    ap.add_argument("--plan"); ap.add_argument("--monthly", type=int); ap.add_argument("--reset-day", type=int)
    ap.add_argument("--balance", type=float); ap.add_argument("--chars", type=int, default=0)
    ap.add_argument("--stt-minutes", type=float, default=0)
    ap.add_argument("--no-voice", action="store_true", help="estimate transcription only (Kokoro voice is free)")
    a = ap.parse_args()
    if a.cmd == "set":
        d = load()
        for k in ("plan", "monthly", "reset_day", "balance"):
            if getattr(a, k) is not None:
                d[k] = getattr(a, k)
        if a.balance is not None:
            d["as_of"] = date.today().isoformat()
            d["entries"].append({"when": d["as_of"], "label": "balance set by you", "credits": 0, "balance": a.balance})
        save(d)
        show()
    elif a.cmd == "estimate":
        print(estimate(a.chars, a.stt_minutes, voice=not a.no_voice))
    elif a.cmd == "record":
        record(a.label or "unlabelled", a.chars, a.stt_minutes)
        show()
    else:
        show()

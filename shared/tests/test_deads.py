"""Tests for shared/deads.py on synthetic audio: no fixtures, everything is generated and encoded through ffmpeg.

Run:  .venv/bin/python -m unittest discover -s shared/tests -t shared
"""
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import deads  # noqa: E402
from common import ffmpeg_path  # noqa: E402

SYN = 22050


def speechlike(seed: int, secs: float) -> np.ndarray:
    """Varied, non-repeating voice-like audio: short syllables with random pitch and formants."""
    rng = np.random.default_rng(seed)
    out, n = [], 0
    while n < secs * SYN:
        m = int(rng.uniform(0.15, 0.5) * SYN)
        t = np.arange(m) / SYN
        f0 = rng.uniform(90, 320) * (1 + rng.uniform(-0.15, 0.15) * t / t[-1])
        ph = 2 * np.pi * np.cumsum(f0) / SYN
        c1, c2 = rng.uniform(300, 900), rng.uniform(900, 2800)
        sig = np.zeros(m)
        for h in range(1, 40):
            fh = h * f0
            sig += (np.exp(-((fh - c1) / 150) ** 2) + 0.6 * np.exp(-((fh - c2) / 250) ** 2) + 0.02) * np.sin(h * ph + h)
        sig = sig / np.abs(sig).max() * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.5 + rng.normal(0, 0.03, m)
        out += [sig * 0.4, rng.normal(0, 0.02, int(0.02 * SYN))]
        n += m + int(0.02 * SYN)
    return np.concatenate(out)[:int(secs * SYN)].astype(np.float32)


def theme(secs: float = 12.0) -> np.ndarray:
    """A repeated jingle: the same notes every time it is used."""
    rng = np.random.default_rng(7)
    notes = [220, 247, 294, 330, 392, 440, 494, 587]
    out = []
    for _ in range(int(secs / 0.25)):
        t = np.arange(int(0.25 * SYN)) / SYN
        f = notes[rng.integers(len(notes))]
        out.append(0.3 * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t)) * np.exp(-3 * t))
    return np.concatenate(out).astype(np.float32)


def pause(secs: float) -> np.ndarray:
    return np.random.default_rng(3).normal(0, 0.0005, int(secs * SYN)).astype(np.float32)


def episode():
    """theme 12 s | speech 40 s | near-silent pause 6 s | speech 40 s | theme 12 s = 110 s; returns audio and the pause start."""
    parts = [theme(), speechlike(1, 40), pause(6), speechlike(2, 40), theme()]
    return np.concatenate(parts), 12 + 40


def encode(x: np.ndarray, path: Path, rate: int, bitrate: str):
    wav = path.with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SYN)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-i", str(wav), "-ar", str(rate), "-b:a", bitrate, str(path)], check=True)
    wav.unlink()


def make_copy(ep, ads, path, rate, bitrate, slot_at=30.0):
    """ads = (pre-roll, mid-roll at slot_at seconds into the episode, post-roll); returns the true cut times."""
    k = int(slot_at * SYN)
    x = np.concatenate([ads[0], ep[:k], ads[1], ep[k:], ads[2]])
    encode(x, path, rate, bitrate)
    l0, l1, l2 = (len(a) / SYN for a in ads)
    return [(0, l0), (l0 + slot_at, l0 + slot_at + l1), (l0 + l1 + len(ep) / SYN, l0 + l1 + l2 + len(ep) / SYN)]


class DeadsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.ep, cls.pause_at = episode()
        a_ads = [speechlike(11, 18.3), speechlike(12, 25.7), speechlike(13, 12.1)]
        b_ads = [speechlike(21, 9.4), speechlike(22, 31.2), speechlike(23, 20.6)]
        cls.a, cls.b = cls.dir / "a.mp3", cls.dir / "b.mp3"
        cls.truth = make_copy(cls.ep, a_ads, cls.a, 44100, "192k")
        cls.truth_b = make_copy(cls.ep, b_ads, cls.b, 22050, "64k")
        cls.a_ads, cls.b_ads = a_ads, b_ads

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def folder(self, name, a=None, duration=110.0, clip=None):
        f = self.dir / name
        f.mkdir()
        (f / "full.mp3").write_bytes((a or self.a).read_bytes())
        (f / "source.mp3").symlink_to("full.mp3")
        src = {"kind": "podcast", "audio": {"url": "https://example.invalid/x.mp3"}}
        if duration:
            src["duration"] = duration
        (f / "source.json").write_text(json.dumps(src))
        (f / "episode.json").write_text(json.dumps({"clip": clip}))
        return f

    def test_removes_different_ads_keeps_pause_and_theme(self):
        f = self.folder("basic")
        self.assertEqual(deads.run(f, copy2=self.b), 0)
        rep = json.loads((f / "ads.json").read_text())
        self.assertEqual(rep["status"], "ok")
        self.assertEqual(len(rep["cuts"]), 3)
        errs = [max(abs(c["start"] - t0), abs(c["end"] - t1)) for c, (t0, t1) in zip(rep["cuts"], self.truth)]
        print("\ncut errors (ms):", [round(e * 1000) for e in errs])
        self.assertTrue(all(e < 0.1 for e in errs), errs)
        kept = len(deads.decode(f / "clean.mp3")) / deads.SR
        print("kept length", round(kept, 3), "truth 110.0")
        self.assertAlmostEqual(kept, 110.0, delta=0.2)
        # the 6 s pause is not cut and the alignment follows the true offsets (theme did not pull it elsewhere)
        pa = self.truth[0][1] + (self.truth[1][1] - self.truth[1][0]) + self.pause_at
        self.assertFalse(any(c["start"] < pa + 6 and c["end"] > pa for c in rep["cuts"]))
        la, lb = [len(x) / SYN for x in self.a_ads], [len(x) / SYN for x in self.b_ads]
        offsets = [lb[0] - la[0], lb[0] + lb[1] - la[0] - la[1]]
        for s in rep["shared"]:
            self.assertTrue(any(abs(s["offset_in_copy2"] - o) < 0.005 for o in offsets), (s, offsets))
        self.assertEqual((f / "source.mp3").resolve(), (f / "clean.mp3").resolve())
        self.assertTrue(rep["checks"]["length"]["ok"] and rep["checks"]["match_density_per_kept_minute"]["ok"])
        self.assertTrue((f / "full.mp3").read_bytes() == self.a.read_bytes())

    def test_clip_is_recut_from_clean(self):
        f = self.folder("clip", clip="0:20–0:50")
        self.assertEqual(deads.run(f, copy2=self.b), 0)
        self.assertFalse((f / "source.mp3").is_symlink())
        self.assertAlmostEqual(len(deads.decode(f / "source.mp3")) / deads.SR, 30.0, delta=0.2)
        self.assertEqual(json.loads((f / "source.json").read_text())["clip_timeline"], "ad-free")

    def test_identical_copies_stop_early(self):
        f = self.folder("same")
        self.assertEqual(deads.run(f, copy2=self.a), deads.IDENTICAL_EXIT)
        self.assertFalse((f / "clean.mp3").exists())
        self.assertEqual(json.loads((f / "ads.json").read_text())["status"], "identical")

    def test_same_ad_in_same_slot_is_reported_not_kept_silently(self):
        shared = self.a_ads[0]
        b = self.dir / "b_same.mp3"
        make_copy(self.ep, [shared, *self.b_ads[1:]], b, 22050, "64k")
        f = self.folder("sameslot")
        self.assertEqual(deads.run(f, copy2=b), deads.CHECK_EXIT)
        self.assertFalse((f / "clean.mp3").exists())
        rep = json.loads((f / "ads.json").read_text())
        self.assertEqual(rep["status"], "needs_decision")
        end = len(shared) / SYN
        hit = [c for c in rep["candidates"] if c["kind"] == "shared_stretch" and c["fits_surplus"]
               and abs(c["start"]) < 0.5 and abs(c["end"] - end) < 0.5]
        self.assertTrue(hit, rep["candidates"])
        # the user decides to cut it: then the checks pass
        self.assertEqual(deads.run(f, copy2=b, also_cut=[f"0-{end:.2f}"]), 0)

    def test_silence_matching_nowhere_is_unknown_not_ad(self):
        # copy 1 has 8 s of near-silence where copy 2 has a real ad: not cut, so the length check fails
        silent = pause(8.0)
        a = self.dir / "a_silent.mp3"
        make_copy(self.ep, [self.a_ads[0], silent, self.a_ads[2]], a, 44100, "192k")
        f = self.folder("silent", a=a)
        self.assertEqual(deads.run(f, copy2=self.b), deads.CHECK_EXIT)
        rep = json.loads((f / "ads.json").read_text())
        self.assertEqual(len(rep["cuts"]), 2)                       # the pre-roll and post-roll only
        self.assertTrue(any(u["end"] - u["start"] > 7 for u in rep["unknown_silent"]))

    def test_missing_feed_duration_is_unchecked(self):
        f = self.folder("nodur", duration=None)
        self.assertEqual(deads.run(f, copy2=self.b), deads.UNCHECKED_EXIT)
        self.assertEqual(json.loads((f / "ads.json").read_text())["status"], "unchecked")
        self.assertFalse((f / "clean.mp3").exists())


if __name__ == "__main__":
    unittest.main()

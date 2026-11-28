"""Run: python3 -m unittest discover -s priming/natural_interleave/tests -t priming  (from the project root)."""
import json
import unittest
from pathlib import Path

from natural_interleave import LEVELS, segment, syllables
from natural_interleave.cues import mwe_inside_cuts, quote_spans

ROOT = Path(__file__).resolve().parents[2]


def items(example: str) -> list[dict]:
    words = json.loads((ROOT / "examples" / example / "scribe.json").read_text())["words"]
    return [w for w in words if w["type"] != "spacing"]


def find(its, text, start=0):
    return next(k for k in range(start, len(its)) if its[k]["type"] == "word" and its[k]["text"] == text)


def cut_between(chunks, its, left: str, right: str) -> bool:
    """True if some chunk ends on `left` and the next starts on `right`."""
    for a, b in zip(chunks, chunks[1:]):
        if its[b.i0]["text"] == right and left in [its[k]["text"] for k in range(a.i0, a.i1 + 1)][-2:]:
            return True
    return False


class Syllables(unittest.TestCase):
    def test_known_words(self):
        cases = {"araña": 3, "oscuro": 3, "inmóvil": 3, "paralizado": 5, "oficialmente": 5, "ahí": 2,
                 "país": 2, "huevo": 2, "que": 1, "guerra": 2, "pingüino": 3, "hoy": 1, "muy": 1, "y": 1,
                 "creo": 2, "leer": 2, "documento": 4, "Dile:": 2, "acercando,": 4, "güey": 1, "oye": 2}
        for word, n in cases.items():
            self.assertEqual(syllables(word), n, word)


class Cues(unittest.TestCase):
    def test_repetition_and_idioms_are_not_split(self):
        words = ["se", "fue", "acercando,", "acercando", "de", "repente,", "la", "neta"]
        inside = mwe_inside_cuts(words)
        self.assertIn(2, inside)        # acercando, | acercando
        self.assertIn(4, inside)        # de | repente, (the comma after the idiom doesn't matter)
        self.assertNotIn(5, inside)     # cutting after "repente," is fine
        self.assertIn(6, inside)        # la | neta

    def test_quote_spans(self):
        words = ["me", "dijo:", '"La', "neta,", "yo", "creo", 'dinero."', "Bueno"]
        self.assertEqual(quote_spans(words), [(2, 6)])


class Example01(unittest.TestCase):
    def setUp(self):
        self.its = items("example-01")
        self.chunks = segment(self.its, "intermediate")

    def test_known_bad_cut_is_avoided(self):
        self.assertFalse(cut_between(self.chunks, self.its, "árbol", "colgando"))

    def test_repetition_kept_together(self):
        self.assertFalse(cut_between(self.chunks, self.its, "acercando,", "acercando"))

    def test_chunks_cover_every_word_in_order(self):
        words = [k for k, w in enumerate(self.its) if w["type"] == "word"]
        covered = [k for c in self.chunks for k in range(c.i0, c.i1 + 1) if self.its[k]["type"] == "word"]
        self.assertEqual(covered, words)

    def test_lengths_respect_band_or_are_flagged(self):
        lo, _, hi = LEVELS["intermediate"]
        for c in self.chunks:
            self.assertEqual(c.fallback, c.mode == "P" and not lo <= c.syllables <= hi, c.text)


class Example02(unittest.TestCase):
    def setUp(self):
        self.its = items("example-02")
        lo = find(self.its, "Pero")
        self.chunks = segment(self.its, "intermediate", lo, find(self.its, "dinero.", lo))

    def test_backchannel_is_spanish_only(self):
        modes = {c.text: c.mode for c in self.chunks}
        self.assertEqual(modes.get("Ajá. Sí, sí, va, no sé."), "N")
        self.assertTrue(all(m == "P" for t, m in modes.items() if not t.startswith("Ajá")))

    def test_punchline_quote_kept_whole(self):
        self.assertFalse(cut_between(self.chunks, self.its, '"La', "neta,"))
        self.assertFalse(cut_between(self.chunks, self.its, "neta,", "yo"))

    def test_false_start_and_verb_phrase_not_split(self):
        self.assertFalse(cut_between(self.chunks, self.its, "le,", "le"))
        self.assertFalse(cut_between(self.chunks, self.its, "traducir", "oficialmente"))

    def test_extra_cut_cost_moves_a_cut(self):
        """Joint loop: penalizing a chosen cut makes the segmenter pick another."""
        first = self.chunks[0]
        units_before = sum(1 for k in range(first.i0, first.i1 + 1) if self.its[k]["type"] == "word")
        lo = find(self.its, "Pero")
        again = segment(self.its, "intermediate", lo, find(self.its, "dinero.", lo),
                        marks={"extra_cut_cost": {units_before - 1: 50.0}})
        self.assertNotEqual(again[0].i1, first.i1)


if __name__ == "__main__":
    unittest.main()

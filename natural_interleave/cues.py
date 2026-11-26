"""Language cues for boundary scoring: punctuation, unfinished phrases, discourse markers, idioms.

These are the v1 rule-based cues. An LLM annotation pass can add clause ends and idiom spans
on top (see segment(..., marks=...)).
"""
import re

# Cutting right AFTER one of these leaves the phrase hanging ("de | la casa", "lo | encontré").
INCOMPLETE_AFTER = set("""
el la los las un una unos unas al del lo
a ante bajo con contra de desde en entre hacia hasta para por según sin sobre tras
y e o u ni pero que porque si cuando como donde mientras aunque sino
me te se nos os le les
mi mis tu tus su sus nuestro nuestra nuestros nuestras
muy más tan no ya
yo tú él ella nosotros nosotras ellos ellas usted ustedes
""".split())

# Starting a chunk with one of these is natural ("… | pero …", "… | total, …").
GOOD_START = set("""
y e pero total bueno pues entonces porque aunque sino mientras luego después además así
""".split())

# Idioms and fixed phrases that must not be split. Matched on lowercased, punctuation-free words.
MWES = [
    ("de", "repente"), ("la", "neta"), ("o", "sea"), ("a", "cambio"), ("sin", "embargo"),
    ("a", "lo", "mejor"), ("por", "favor"), ("de", "regreso"), ("a", "sí", "misma"), ("a", "sí", "mismo"),
    ("si", "total"), ("ya", "que"), ("por", "eso"), ("de", "hecho"), ("a", "veces"), ("o", "sea", "que"),
    ("qué", "onda"), ("no", "manches"), ("ni", "modo"), ("a", "poco"), ("al", "chile"),
]


def bare(text: str) -> str:
    return re.sub(r"[^\wáéíóúüñ]", "", text.lower())


def punctuation(text: str) -> float:
    """Strength of the punctuation that ends this token: sentence end 1.0, comma/colon 0.5, none 0."""
    t = text.rstrip("\"'»”’)]")
    if re.search(r"[.?!…]$", t):
        return 1.0
    if re.search(r"[,;:]$", t):
        return 0.5
    return 0.0


OPEN_QUOTES, CLOSE_QUOTES = "\"«“", "\"»”"

# Words that open a new clause; "para" only when an infinitive follows ("para traducir": purpose).
CLAUSE_OPENERS = set("porque cuando aunque mientras donde".split())
INFINITIVE_OPENERS = {"para"}


def opens_clause(next_words: list[str]) -> bool:
    """True if a new clause starts at next_words[0]."""
    if not next_words:
        return False
    w = bare(next_words[0])
    if w in CLAUSE_OPENERS:
        return True
    if w in INFINITIVE_OPENERS and len(next_words) > 1:
        return bool(re.search(r"(ar|er|ir|ír)(se|lo|la|le|los|las|les)?$", bare(next_words[1])))
    return False


def quote_spans(words: list[str]) -> list[tuple[int, int]]:
    """(first, last) word indices of quoted speech, e.g. «La neta, yo creo que quiere dinero»."""
    spans, start = [], None
    for i, w in enumerate(words):
        if start is None and w[:1] in OPEN_QUOTES:
            start = i
            if len(w) > 1 and w.rstrip(".,;:!?…")[-1:] in CLOSE_QUOTES:
                spans.append((i, i)); start = None
        elif start is not None and w.rstrip(".,;:!?…")[-1:] in CLOSE_QUOTES:
            spans.append((start, i)); start = None
    if start is not None:  # an unclosed quote runs to the next sentence end
        end = next((k for k in range(start, len(words)) if punctuation(words[k]) == 1.0), len(words) - 1)
        spans.append((start, end))
    return spans


def mwe_inside_cuts(words: list[str]) -> set[int]:
    """Indices i such that cutting after word i would split a fixed phrase or an immediate
    repetition ("acercando, acercando", "sí, sí")."""
    low = [bare(w) for w in words]
    inside = {i for i in range(len(low) - 1) if low[i] and low[i] == low[i + 1]}
    for phrase in MWES:
        n = len(phrase)
        for s in range(len(low) - n + 1):
            if tuple(low[s:s + n]) == phrase and all(punctuation(words[s + m]) == 0 for m in range(n - 1)):
                inside.update(range(s, s + n - 1))
    return inside

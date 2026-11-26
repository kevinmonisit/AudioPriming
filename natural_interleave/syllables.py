"""Spanish syllable counting (orthographic, good enough for chunk-length bands)."""
import re

STRONG = set("aeoáéóíú")      # accented í/ú break a diphthong, so they count as strong
WEAK = set("iuü")
VOWELS = STRONG | WEAK
DIGIT_SYLLABLES = 2           # rough: "dos mil cinco" etc.; numbers are rare in speech transcripts


def syllables(word: str) -> int:
    """Count syllables in one Spanish word. Punctuation is ignored; digits are approximated."""
    w = word.lower()
    digits = sum(ch.isdigit() for ch in w)
    w = re.sub(r"[^a-záéíóúüñ]", "", w)
    if not w:
        return digits * DIGIT_SYLLABLES
    # silent u in que/qui/gue/gui (but not güe/güi)
    w = re.sub(r"(?<=[qg])u(?=[eiéí])", "", w)
    # y is a vowel when it ends the word or precedes a consonant (hoy, muy, y)
    chars = [("i" if ch == "y" and (k == len(w) - 1 or w[k + 1] not in VOWELS) else ch) for k, ch in enumerate(w)]
    count, k = 0, 0
    while k < len(chars):
        if chars[k] in VOWELS:
            group = []
            while k < len(chars) and chars[k] in VOWELS:
                group.append(chars[k])
                k += 1
            count += 1 + sum(1 for a, b in zip(group, group[1:]) if a in STRONG and b in STRONG)
        else:
            k += 1
    return max(count, 1) + digits * DIGIT_SYLLABLES

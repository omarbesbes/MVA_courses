"""
The voice-over script: one entry per beat, grouped by scene, in film order. THIS FILE IS THE FILM.

A beat is one idea: one or two short spoken sentences plus the picture that goes with them. The scenes call
self.say(key); make_voice.py speaks every line; make_srt.py turns the same lines into subtitles.
Write each line as it should read in the subtitles (digits and symbols are fine). tts_text() rewrites it
for the speech engine: TTS_FIX respellings first, then numbers into words.
"""

import re

SCENES = [
    ("S00_Intro", {
        "intro_hello": "This short film tests the pipeline. Every idea gets a picture before it is used.",
        "intro_plan": "We will average two points, a and b, and see where the result can land.",
    }),
    ("S01_Average", {
        "avg_points": "Take two points in the plane: a, on the left, and b, on the right.",
        "avg_formula": "A weighted average gives weight w to b, and the rest, 1 minus w, to a. "
                       "Both weights are at least 0, and they add up to 1.",
        "avg_slide": "As w grows from 0 to 1, the average slides from a to b, along the segment between them.",
        "avg_data": "In our data file, 73% of the averages land in the middle half of the segment.",
    }),
]

NARRATION = {k: v for _, beats in SCENES for k, v in beats.items()}
assert len(NARRATION) == sum(len(b) for _, b in SCENES), "two beats share a key"
SCENE_ORDER = [name for name, _ in SCENES]

# Respellings for the speech engine only (the subtitles keep the original). Longest keys are applied first.
# Add one every time the speech check (tools/asr_check.py) or your own listening finds a wrong reading:
# names, acronyms, single letters used as symbols, years.
TTS_FIX = {
    "points, a and b": "points, eh and bee",
    "a, on the left, and b,": "eh, on the left, and bee,",
    "to b, and": "to bee, and",
    "to a.": "to eh.",
    "from a to b": "from eh to bee",
    "weight w": "weight double-you",
    "minus w": "minus double-you",
    "As w grows": "As double-you grows",
    # examples from earlier films: "DINOv2": "dee-no vee two", "PCA": "P C A", "k-means": "kay-means",
    # "ICLR 2026": "I C L R, twenty twenty-six" (a year must not be read "two thousand twenty-six")
}

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
         "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def int_words(n: int) -> str:
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        rest = n % 100
        return _ONES[n // 100] + " hundred" + ("" if rest == 0 else " " + int_words(rest))
    if n < 1_000_000:
        rest = n % 1000
        return int_words(n // 1000) + " thousand" + ("" if rest == 0 else " " + int_words(rest))
    rest = n % 1_000_000
    return int_words(n // 1_000_000) + " million" + ("" if rest == 0 else " " + int_words(rest))


def number_words(tok: str) -> str:
    tok = tok.replace(",", "")
    if "." in tok:
        whole, frac = tok.split(".")
        return int_words(int(whole or 0)) + " point " + " ".join(_ONES[int(c)] for c in frac)
    return int_words(int(tok))


def tts_text(text: str) -> str:
    for k in sorted(TTS_FIX, key=len, reverse=True):
        text = text.replace(k, TTS_FIX[k])
    text = text.replace("%", " percent")
    # 256,000 / 0.45 / 97.4 / 768 (write "minus" in words: a "-" sign is not read)
    text = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\d+", lambda m: number_words(m.group(0)), text)
    return text


if __name__ == "__main__":
    import sys
    words = sum(len(v.split()) for v in NARRATION.values())
    print(f"{len(SCENES)} scenes, {len(NARRATION)} beats, {words} words (~{words / 150:.0f} min at 150 words/min)")
    for k, v in NARRATION.items():
        if len(sys.argv) > 1 and sys.argv[1] in k:
            print(k, "->", tts_text(v))

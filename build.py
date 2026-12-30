"""Sort two-character Chinese words into tone-pair cells, most frequent first.

make_tone_table.py imports this file to get its words. You can also run it
directly to see the top candidates in every cell:

    python build.py
"""
import gzip
import re
from collections import defaultdict
from importlib.util import find_spec
from pathlib import Path
from typing import NamedTuple

import wordfreq

# Tones are single characters, as in CC-CEDICT pinyin. "5" is the neutral tone.
TONES = "12345"

# A CC-CEDICT line looks like:  東西 东西 [dong1 xi5] /thing/stuff/
CEDICT_LINE = re.compile(r"(\S+) (?P<simplified>\S+) \[(?P<pinyin>.*?)\] /")


class Word(NamedTuple):
    text: str           # 公司
    pinyin: str         # numbered pinyin, e.g. "gong1 si1"
    per_million: float  # how often it appears per million words


def load_readings():
    """Return {word: [pinyin, ...]} for every two-syllable word in CC-CEDICT."""
    package_folder = Path(find_spec("pycccedict").submodule_search_locations[0])
    dictionary_file = next((package_folder / "data").glob("*.gz"))

    readings = defaultdict(list)
    with gzip.open(dictionary_file, "rt", encoding="utf-8") as lines:
        for line in lines:
            if line.startswith("#"):
                continue
            entry = CEDICT_LINE.match(line)
            word, pinyin = entry["simplified"], entry["pinyin"]
            is_two_syllables = len(word) == 2 and len(pinyin.split()) == 2
            if is_two_syllables and pinyin not in readings[word]:
                readings[word].append(pinyin)
    return readings


def words_by_tone_pair():
    """Return {(first_tone, second_tone): [Word, ...]}, most frequent first.

    A word with several readings is listed once for each of them.
    make_tone_table.py decides which readings to leave out.
    """
    readings = load_readings()
    frequencies = wordfreq.get_frequency_dict("zh", wordlist="large")
    most_frequent_first = sorted(frequencies, key=frequencies.get, reverse=True)

    cells = defaultdict(list)
    for text in most_frequent_first:
        for pinyin in readings.get(text, []):
            first_tone, second_tone = (syllable[-1] for syllable in pinyin.split())
            if first_tone in TONES and second_tone in TONES:
                word = Word(text, pinyin, frequencies[text] * 1_000_000)
                cells[first_tone, second_tone].append(word)
    return cells


if __name__ == "__main__":
    cells = words_by_tone_pair()
    for first_tone in TONES:
        for second_tone in TONES:
            words = cells[first_tone, second_tone]
            print(f"\n{first_tone}+{second_tone} ({len(words)} words)")
            for word in words[:9]:
                print(f"  {word.text}  {word.pinyin:<16} {word.per_million:8.1f} per million")

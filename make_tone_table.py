"""Make the Mandarin tone-pair table.

Writes index.html (the web page) and tone_pairs.csv next to this script,
replacing any that are already there.

Setup:  pip install -r requirements.txt
Run:    python make_tone_table.py
"""
import csv
import math
from pathlib import Path
from string import Template

from build import words_by_tone_pair

OUTPUT_FOLDER = Path(__file__).resolve().parent
WORDS_PER_CELL = 3

# Words are shaded from white (step 0) to green (the last step) by frequency.
# The colors for each step are in the page's CSS, as .frequency-0 and so on.
FREQUENCY_STEPS = 4

# "5" is the neutral tone. Words don't normally start with it, so it has no row.
FIRST_TONES = "1234"
SECOND_TONES = "12345"


# ---------------------------------------------------------------------------
# Choices made by hand
# ---------------------------------------------------------------------------

# Words to leave out of a cell, as (word, first tone, second tone).
EXCLUDED = {
    # These have two readings. Each is kept only under its everyday one.
    ("地方", "4", "1"),  # kept as dìfang, "place"
    ("结果", "1", "3"),  # kept as jiéguǒ, "result"
    ("东西", "1", "1"),  # kept as dōngxi, "thing"
    # Left out of the table altogether.
    ("不是", "4", "4"),
    ("不是", "2", "5"),  # rare reading meaning "fault"
}

# English meanings. Any new word that reaches the table needs one here.
MEANINGS = {
    # 1 + 1
    "公司": "company",
    "应该": "should",
    "发生": "to happen",
    # 1 + 2
    "中国": "China",
    "生活": "life; to live",
    "要求": "to request",
    # 1 + 3
    "发展": "to develop",
    "开始": "to start",
    "香港": "Hong Kong",
    # 1 + 4
    "因为": "because",
    "工作": "work; job",
    "知道": "to know",
    # 1 + neutral
    "他们": "they",
    "真的": "really",
    "关系": "relationship",
    # 2 + 1
    "国家": "country",
    "时间": "time",
    "其他": "other",
    # 2 + 2
    "成为": "to become",
    "人民": "the people",
    "同时": "at the same time",
    # 2 + 3
    "没有": "not have",
    "如果": "if",
    "还有": "also; still have",
    # 2 + 4
    "国际": "international",
    "活动": "activity",
    "情况": "situation",
    # 2 + neutral
    "什么": "what",
    "时候": "time; moment",
    "还是": "still; or",
    # 3 + 1
    "已经": "already",
    "组织": "organization",
    "北京": "Beijing",
    # 3 + 2
    "美国": "United States",
    "可能": "maybe; possible",
    "以及": "as well as",
    # 3 + 3
    "可以": "can; may",
    "所以": "so; therefore",
    "所有": "all",
    # 3 + 4
    "使用": "to use",
    "主要": "main",
    "网站": "website",
    # 3 + neutral
    "我们": "we; us",
    "怎么": "how",
    "你们": "you (plural)",
    # 4 + 1
    "这些": "these",
    "地区": "region",
    "必须": "must",
    # 4 + 2
    "问题": "question; problem",
    "进行": "to carry out",
    "不能": "cannot",
    # 4 + 3
    "自己": "oneself",
    "政府": "government",
    "日本": "Japan",
    # 4 + 4
    "现在": "now",
    "就是": "exactly; just is",
    "这样": "like this; so",
    # 4 + neutral
    "这个": "this",
    "地方": "place",
    "为了": "in order to",
}


# ---------------------------------------------------------------------------
# Tones
# ---------------------------------------------------------------------------

TONE_NAMES = {
    "1": ("Tone 1", "high, level"),
    "2": ("Tone 2", "rising"),
    "3": ("Tone 3", "low, dipping"),
    "4": ("Tone 4", "falling"),
    "5": ("Neutral", "light, short"),
}

# Each vowel with the marks for tones 1 to 4, in order.
TONE_MARKS = {
    "a": "āáǎà",
    "e": "ēéěè",
    "i": "īíǐì",
    "o": "ōóǒò",
    "u": "ūúǔù",
    "ü": "ǖǘǚǜ",
}

# SVG line for each tone's pitch contour. The neutral tone is drawn as a dot.
CONTOUR_PATHS = {
    "1": "M2 4H22",
    "2": "M2 14L22 4",
    "3": "M2 14L9 22L22 9",
    "4": "M2 4L22 22",
}


def mark_position(syllable):
    """Return the index of the letter that carries the tone mark."""
    lowercase = syllable.lower()
    # The mark goes on a or e if there is one, and on the o of "ou".
    for target in ("a", "e", "ou"):
        if target in lowercase:
            return lowercase.index(target)
    # Otherwise it goes on the last vowel.
    return max(i for i, letter in enumerate(syllable) if letter in TONE_MARKS)


def add_tone_mark(numbered_syllable):
    """Turn "gong1" into "gōng"."""
    syllable = numbered_syllable[:-1].replace("u:", "ü")
    tone = numbered_syllable[-1]
    if tone == "5":
        return syllable
    i = mark_position(syllable)
    marked_vowel = TONE_MARKS[syllable[i]][int(tone) - 1]
    return syllable[:i] + marked_vowel + syllable[i + 1:]


def format_pinyin(numbered_pinyin):
    """Turn "gong1 si1" into "gōngsī"."""
    first, second = numbered_pinyin.split()
    # An apostrophe separates a second syllable that starts with a, e or o.
    separator = "'" if second[0].lower() in "aeo" else ""
    return add_tone_mark(first) + separator + add_tone_mark(second)


# ---------------------------------------------------------------------------
# Choosing the words
# ---------------------------------------------------------------------------

def choose_words():
    """Return {(first_tone, second_tone): [Word, ...]} with the top words."""
    candidates = words_by_tone_pair()
    chosen = {}
    for first_tone in FIRST_TONES:
        for second_tone in SECOND_TONES:
            words = []
            for word in candidates[first_tone, second_tone]:
                is_excluded = (word.text, first_tone, second_tone) in EXCLUDED
                is_repeat = word.text in [other.text for other in words]
                if not is_excluded and not is_repeat:
                    words.append(word)
                if len(words) == WORDS_PER_CELL:
                    break
            chosen[first_tone, second_tone] = words
    return chosen


def frequency_step(word, chosen):
    """Return the word's shade, from 0 to FREQUENCY_STEPS - 1.

    The steps are equal on a log scale that runs from the least to the most
    frequent word in the table, as in the "Main Character Energy" table.
    """
    logs = [math.log(w.per_million) for words in chosen.values() for w in words]
    lowest, highest = min(logs), max(logs)
    position = (math.log(word.per_million) - lowest) / (highest - lowest)
    return min(FREQUENCY_STEPS - 1, int(position * FREQUENCY_STEPS))


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

def draw_contour(tone, syllable, x=0):
    """Return the SVG shape for one tone. syllable is "first" or "second"."""
    if tone == "5":
        return f'<circle class="{syllable}" cx="{x + 12}" cy="13" r="3"/>'
    path = CONTOUR_PATHS[tone]
    return f'<path class="{syllable}" transform="translate({x})" d="{path}"/>'


def svg(width, shapes):
    return (
        f'<svg viewBox="0 0 {width} 26" width="{width}" height="26" '
        f'aria-hidden="true">{shapes}</svg>'
    )


def header_cell(tone, syllable):
    """Return a row header ("first") or column header ("second")."""
    name, description = TONE_NAMES[tone]
    scope = "row" if syllable == "first" else "col"
    contour = svg(24, draw_contour(tone, syllable))
    return (
        f'<th scope="{scope}">{contour}'
        f"<b>{name}</b><small>{description}</small></th>\n"
    )


def word_item(word, step):
    return (
        f'<li class="frequency-{step}" data-frequency="{word.per_million:,.0f} per million words">'
        f'<span class="hanzi" lang="zh-Hans">{word.text}</span> '
        f'<span class="pinyin">{format_pinyin(word.pinyin)}</span>'
        f'<span class="meaning">{MEANINGS[word.text]}</span></li>\n'
    )


def word_cell(first_tone, second_tone, chosen):
    contours = svg(
        54,
        draw_contour(first_tone, "first") + draw_contour(second_tone, "second", x=30),
    )
    # The asterisk points to the note about 3rd tone sandhi below the table.
    asterisk = "<span>*</span>" if first_tone == second_tone == "3" else ""
    items = "".join(
        word_item(word, frequency_step(word, chosen))
        for word in chosen[first_tone, second_tone]
    )
    return f'<td><div class="contours">{contours}{asterisk}</div><ol>\n{items}</ol></td>\n'


def build_page(chosen):
    column_headers = "".join(header_cell(tone, "second") for tone in SECOND_TONES)
    table_rows = ""
    for first_tone in FIRST_TONES:
        word_cells = "".join(
            word_cell(first_tone, second_tone, chosen)
            for second_tone in SECOND_TONES
        )
        table_rows += f"<tr>\n{header_cell(first_tone, 'first')}{word_cells}</tr>\n"
    return PAGE.substitute(column_headers=column_headers, table_rows=table_rows)


# $column_headers and $table_rows are filled in by build_page().
PAGE = Template("""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Mandarin tone pairs</title>
<meta name="description" content="A table of Mandarin Chinese tone pairs. Rows are the first syllable's tone (1 to 4), columns the second's (1 to 4 and neutral). Each cell shows the three most common two-syllable words with pinyin and English meaning, plus a small drawing of the pitch contour. Words are shaded from white to green by how frequent they are.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
/* Colors are light-dark(light theme, dark theme) */
:root {
  color-scheme: light dark;
  --background: light-dark(#fff, #191919);
  --text: light-dark(#191919, #efefef);
  --muted-text: light-dark(#666, #9c9c9c);
  --grid-line: light-dark(#dedede, #3a3a3a);
  --link: light-dark(#1a62b5, #6fb0f5);
  --first-syllable: light-dark(#257de0, #338ced);
  --second-syllable: light-dark(#f47230, #e76624);
  --row-header-width: 104px;
  --word-column-width: 132px;
  --table-width: calc(var(--row-header-width) + 5 * var(--word-column-width));
}
:root[data-theme=light] { color-scheme: light; }
:root[data-theme=dark] { color-scheme: dark; }

/* Page */
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--background);
  color: var(--text);
  font: 16px/1.45 "Noto Sans", "Segoe UI", system-ui, -apple-system, "PingFang SC",
    "Microsoft YaHei", "Noto Sans SC", "Noto Sans CJK SC", sans-serif;
}
main { max-width: calc(var(--table-width) + 32px); margin: auto; padding: 28px 16px 36px; }
h1 { font-size: 34px; line-height: 1.1; margin: 0 0 8px; text-wrap: balance; }

/* Table. On narrow screens it scrolls sideways and the row headers stay put. */
.scroll { overflow-x: auto; margin: 20px 0; }
table {
  border-collapse: separate;
  border-spacing: 0;
  width: var(--table-width);
  table-layout: fixed;
}
th, td {
  text-align: left;
  vertical-align: top;
  border-top: 1px solid var(--grid-line);
  padding: 12px 7px;
}
tr > * + * { border-left: 1px solid var(--grid-line); }
thead th, thead td { border-top: 0; }
thead td { width: var(--row-header-width); }
thead th { text-align: center; }
thead svg { margin-inline: auto; }
tr > :first-child { position: sticky; left: 0; background: var(--background); z-index: 1; }
th b, th small { display: block; }
th small { font-weight: 400; font-size: 13px; color: var(--muted-text); }

/* Tone contours */
svg { display: block; margin-bottom: 6px; }
.contours { display: flex; gap: 4px; }
.contours span { font-size: 20px; line-height: 1.3; }
path { fill: none; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
path.first { stroke: var(--first-syllable); }
path.second { stroke: var(--second-syllable); }
circle.first { fill: var(--first-syllable); }
circle.second { fill: var(--second-syllable); }

/* Words */
ol { list-style: none; margin: 0; padding: 0; }
li { padding: 4px 5px; margin: 0 -5px 3px; }
.hanzi { font-size: 20px; line-height: 1.25; }
.pinyin { font-size: 13px; white-space: nowrap; }
.meaning { display: block; font-size: 13px; }

/* Shading by frequency, least to most: light-dark(light theme, dark theme) */
.frequency-0 { background: light-dark(#ffffff, #191919); color: light-dark(#666666, #a8a8a8); }
.frequency-1 { background: light-dark(#b9edc5, #1c4626); color: light-dark(#444444, #d5d5d5); }
.frequency-2 { background: light-dark(#73da8a, #1e6e32); color: light-dark(#222222, #ffffff); }
.frequency-3 { background: #2dc850; color: #000000; }

/* Notes and tooltip */
.notes p { font-size: 14px; color: var(--muted-text); margin: 12px 0 0; }
.notes a { color: var(--link); }
#tooltip {
  position: fixed;
  pointer-events: none;
  background: var(--text);
  color: var(--background);
  font-size: 13px;
  padding: 4px 8px;
  border-radius: 4px;
  z-index: 9;
}
</style>
</head>
<body>
<main>
<h1>Most Common Two-Syllable Words for Each Tone Pair in Mandarin</h1>

<div class="scroll" tabindex="0">
<table>
<thead>
<tr>
<td></td>
$column_headers</tr>
</thead>
<tbody>
$table_rows</tbody>
</table>
</div>

<div class="notes">
<p>* Don't forget 3rd tone sandhi though.</p>
<p>Also check out <a href="https://yoyochinese.com/chinese-learning-tools/tone-pairs">Yoyo Chinese</a> for a similar table!</p>
<p><b>Sources</b><br>
Frequencies: wordfreq 3.1.1 (Chinese; mixed sources including web, news, Wikipedia and subtitles).<br>
Pinyin: CC-CEDICT, November 2023, mainland standard.</p>
</div>
</main>

<div id="tooltip" hidden></div>
<script>
// Show a word's frequency next to the pointer.
const tooltip = document.getElementById("tooltip");

document.addEventListener("pointermove", (event) => {
  const word = event.target.closest("li");
  tooltip.hidden = !word;
  if (!word) return;
  tooltip.textContent = word.dataset.frequency;
  const furthestLeft = innerWidth - tooltip.offsetWidth - 8;
  tooltip.style.left = Math.min(event.clientX + 12, furthestLeft) + "px";
  tooltip.style.top = event.clientY + 16 + "px";
});
document.addEventListener("pointerleave", () => { tooltip.hidden = true; });
</script>
</body>
</html>
""")


# ---------------------------------------------------------------------------
# Writing the files
# ---------------------------------------------------------------------------

def write_csv(chosen, path):
    # "utf-8-sig" lets Excel recognize the Chinese characters.
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "first_tone", "second_tone", "rank", "word",
            "pinyin", "meaning", "per_million_words",
        ])
        for (first_tone, second_tone), words in chosen.items():
            for rank, word in enumerate(words, start=1):
                writer.writerow([
                    first_tone,
                    "neutral" if second_tone == "5" else second_tone,
                    rank,
                    word.text,
                    format_pinyin(word.pinyin),
                    MEANINGS[word.text],
                    round(word.per_million, 1),
                ])


def main():
    chosen = choose_words()
    page = build_page(chosen)
    (OUTPUT_FOLDER / "index.html").write_text(page, encoding="utf-8", newline="\n")
    write_csv(chosen, OUTPUT_FOLDER / "tone_pairs.csv")
    print(f"Wrote {sum(map(len, chosen.values()))} words to {OUTPUT_FOLDER}")


if __name__ == "__main__":
    main()

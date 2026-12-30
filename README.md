# Most Common Two-Syllable Words for Each Tone Pair in Mandarin

A table of the three most common two-syllable words for each combination of tones in Mandarin Chinese. Rows are the first syllable's tone and columns are the second's. Greener words are more frequent.

Live site: https://stevenrkeyes.github.io/mandarin-tone-pairs/

## Data

Word frequencies come from [wordfreq](https://github.com/rspeer/wordfreq) 3.1.1. Pinyin comes from [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict), through the [pycccedict](https://github.com/patrickpei/pycccedict) package. The short English meanings are original to this repository.

- Only words with their own CC-CEDICT entry are counted, so phrases like 一个 are left out.
- Words are placed by their dictionary tones, before tone changes in speech.
- A few words are excluded by hand, including 不是. See `EXCLUDED` in [`make_tone_table.py`](make_tone_table.py).

The table is also available as a spreadsheet file, [`tone_pairs.csv`](tone_pairs.csv).

## Rebuilding the page

```bash
pip install -r requirements.txt
python make_tone_table.py
```

This rewrites `index.html` and `tone_pairs.csv`. To preview the page, open `index.html` in a browser.

## License

This is a multi-license project:

- Software code is available under the [MIT License](LICENSE).
- Original website content, visual design, documentation, and English meanings are available under [CC BY-SA 4.0](LICENSE-CONTENT.md).
- The word frequencies (wordfreq) and pinyin (CC-CEDICT) are third-party data, available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

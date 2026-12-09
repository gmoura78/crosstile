# Crosstile
Arrow-crossword tile game: a fully packed grid of clue squares and letters, a 5-letter rack, daily challenge, themed puzzles, turn-based vs AI. Installable single-page web app.

- `src.html` – game source; `python3 build.py` embeds `data/vocab.txt` and writes `index.html`.
- `data/vocab.txt` – ~5.4k answers with short/long clues derived from WordNet 3.0 (`tools_make_vocab.py`, needs `pip install wordfreq` and the WordNet data from `pip download wn==0.0.23`). `data/dict_words.txt` is the common-word whitelist.
- Puzzles are generated in the browser (seeded for the daily): a layout search, then a backtracking fill.

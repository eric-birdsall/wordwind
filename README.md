# Wordwind

A swipe-to-spell crossword game for phones and desktop browsers. Drag across the letter wheel to spell words that fill the grid. Other real words count as bonus words and earn coins.

**Play:** https://eric-birdsall.github.io/wordwind/

- 500 levels in 50 chapters of 10, from 4-letter wheels up to 7, with ten sky themes that rotate
- Hints: reveal a letter, or pick any square to reveal
- Progress is saved in your browser
- Add it to your home screen to play full screen

## Files

- `index.html`: the whole game (no build step)
- `levels.js`: generated levels
- `tools/make_levels.py`: regenerates `levels.js` from `tools/common_words.txt` (grid answers) and `/usr/share/dict/words` (bonus words)

```bash
python3 tools/make_levels.py
```

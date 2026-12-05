# Homage fonts

Thirteen bitmap fonts, each an homage to one of the fonts Apple shipped with the Macintosh in
1984. Every glyph was drawn by hand, a pixel at a time. No font data was copied from Apple's
files. All of it is dedicated to the public domain (CC0 1.0); see [LICENSE.md](LICENSE.md),
which also says how many characters in each font have the same shape as the original.

| Font | Follows | Rows |
| --- | --- | --- |
| Windy | Chicago | 13 |
| Leman 12, Leman | Geneva 12, Geneva | 13, 27 |
| Riviera | Monaco | 13 |
| Hudson 12, Hudson | New York 12, New York | 14, 25 |
| Attica | Athens | 21 |
| Lagoon | Venice | 17 |
| Thames | London | 20 |
| Ransom | San Francisco | 20 |
| Sunset | Los Angeles | 27 |
| Nile (pictures) | Cairo | 24 |
| Bayou (pictures) | Mobile | 28 |

## Layout

- `src/<font>.glyphs`: the hand-drawn source, one glyph after another as rows of `#` and `.`.
  The top of each file explains the format.
- `fonts/<font>.json`: the built font. A list holding one font: `name`, `height`, `ascent`,
  `space`, and `glyphs`, a map from each character to its rows.
- `build.py`: builds every source into `fonts/` and checks it (94 glyphs, none empty, no two
  alike).

## Build

```bash
python3 build.py
```

To compare with the originals, which are not kept here, pass a JSON file of them in the same
form and a folder for the side-by-side pictures:

```bash
python3 build.py --compare path/to/apple.json path/to/pictures
```

The comparison fails if the characters that match an original differ from the `same` list in
that font's source.

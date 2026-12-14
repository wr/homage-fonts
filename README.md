# Homage fonts

Thirteen bitmap fonts, each an homage to one of the fonts Apple shipped with the original
Macintosh in 1984. Every glyph was drawn by hand, a pixel at a time. No font data was copied
from Apple's files. Everything here is free to use for anything, under CC0 (public domain).

<img src="specimen.png" alt="A line of text in each letter font, and the first thirteen pictures of Bayou and Nile" width="740">

| Font | Follows | Style | Rows |
| --- | --- | --- | --- |
| Windy | Chicago | bold sans, the system font | 13 |
| Leman 12, Leman | Geneva 12, Geneva | sans | 13, 27 |
| Riviera | Monaco | fixed-width | 13 |
| Hudson 12, Hudson | New York 12, New York | serif | 14, 25 |
| Attica | Athens | slab serif | 21 |
| Lagoon | Venice | script | 17 |
| Thames | London | blackletter | 20 |
| Ransom | San Francisco | ransom note | 20 |
| Sunset | Los Angeles | thin handwriting | 27 |
| Nile | Cairo | pictures | 24 |
| Bayou | Mobile | pictures | 28 |

Each font covers the 94 printable ASCII characters, `!` to `~`, plus a space.

## Using the fonts

The fonts are JSON files in [`fonts/`](fonts), not installable TTF or OTF files. Each file is a
list holding one font:

| Field | Meaning |
| --- | --- |
| `name` | The font's name |
| `height` | Rows in every glyph |
| `ascent` | Rows above the baseline |
| `space` | Width of a space, in pixels |
| `fixed` | Always `true` |
| `glyphs` | A map from each character to its rows, top to bottom, `#` for ink and `.` for paper |

Glyphs vary in width (except in Riviera) and already include the gap to the next letter, so to
set a line of text, put the glyphs side by side:

```python
import json

font = json.load(open("fonts/windy.json"))[0]

def draw(text):
    blank = ["." * font["space"]] * font["height"]
    glyphs = [font["glyphs"].get(ch, blank) for ch in text]
    for row in zip(*glyphs):
        print("".join(row).replace(".", " "))

draw("Hello")
```

## How it's made

- `src/<font>.glyphs` is the hand-drawn source: one glyph after another, as rows of `#` and
  `.`. The top of each file explains the format, and the picture fonts list their subjects.
- `build.py` builds each source into `fonts/`, checks it (94 glyphs, none empty, no two alike)
  and draws `specimen.png`. It needs only Python 3, nothing else.

```bash
python3 build.py
```

To compare the fonts with Apple's, pass a JSON file of the originals in the same form, and a
folder for side-by-side pictures. The originals are not kept here.

```bash
python3 build.py --compare path/to/apple.json path/to/pictures
```

Some plain characters (a bar, a dot, a straight `H`) can only be drawn one way at a given size,
so they come out the same as Apple's. Each source lists those on its `same` line, and the
comparison fails if any other character matches. [LICENSE.md](LICENSE.md) gives the count for
each font.

## License

[CC0 1.0](LICENSE.md): dedicated to the public domain. Copy, change and use them, commercially
too, without asking. No warranty.

Apple and Macintosh are trademarks of Apple Inc. This project is not made or endorsed by Apple,
and claims nothing over the designs these fonts follow.

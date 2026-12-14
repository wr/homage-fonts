#!/usr/bin/env python3
"""Builds a font in fonts/ from each source in src/*.glyphs, and checks it.

    python3 build.py                            build and check every font, and draw
                                                specimen.png, a line of each, and
                                                social-preview.png, the picture GitHub
                                                shows when the repository is shared
    python3 build.py --compare <file> <dir>     also compare each with the Apple font it is an
                                                homage to, read from <file> (the originals are
                                                not kept in this repository), and draw the two
                                                side by side in <dir>/<font>.png

<file> is a JSON list of fonts in the same form as the files in fonts/.

A source starts with a header, one setting a line:

    font <name>        the font's name
    homage <name>      the Apple font it follows
    height <rows>      rows in every glyph
    ascent <rows>      rows above the baseline
    space <columns>    width of a space
    same <glyphs>      glyphs, with spaces between, that can only be drawn one way in this
                       style and so have the same shape as Apple's; any other match fails
                       the comparison
"""
import glob, json, os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
WANTED = [chr(c) for c in range(0x21, 0x7F)]


def read_source(path):
    head, glyphs, name, width, rows = {"same": ""}, {}, None, 0, None
    for n, line in enumerate(open(path), 1):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        word, _, rest = line.partition(" ")
        if word in ("font", "homage", "height", "ascent", "space", "same"):
            head[word] = rest.replace(" ", "") if word == "same" else rest
            continue
        if word == "glyph":
            name, width = rest.split(" ")
            width = int(width)
            assert name not in glyphs, f"line {n}: {name} is drawn twice"
            rows = glyphs[name] = ["." * width] * int(head["height"])
            continue
        first, _, last = word.partition("-")
        assert len(rest) == width, f"line {n}: {name} row is {len(rest)} wide, not {width}"
        assert set(rest) <= {"#", "."}, f"line {n}: {name} has a stray character"
        for r in range(int(first), int(last or first) + 1):
            rows[r] = rest
    return head, glyphs


def check(glyphs, height):
    missing = [c for c in WANTED if c not in glyphs]
    assert not missing, f"missing: {''.join(missing)}"
    seen = {}
    for c, rows in glyphs.items():
        assert len(rows) == height, c
        assert any("#" in r for r in rows), f"{c} is empty"
        key = tuple(rows)
        assert key not in seen, f"{c} is the same as {seen[key]}"
        seen[key] = c


def shape(rows):
    """The glyph's ink with the blank rows and columns around it taken off, so that moving a
    glyph or widening its margin does not count as a difference."""
    cols = [x for x in range(len(rows[0])) if any(r[x] == "#" for r in rows)]
    return [r[cols[0]:cols[-1] + 1] for r in rows if "#" in r]


def likeness(a, b):
    """The share of inked pixels the two glyphs have in common, at the best sideways shift."""
    def ink(rows, dx=0):
        return {(x + dx, y) for y, r in enumerate(rows) for x, p in enumerate(r) if p == "#"}
    ia = ink(a)
    best = 0.0
    for dx in range(-3, 4):
        ib = ink(b, dx)
        if ia | ib:
            best = max(best, len(ia & ib) / len(ia | ib))
    return best


def line(glyphs, text, height, space):
    """A line of text as rows of 0 and 1."""
    rows = [[] for _ in range(height)]
    for ch in text:
        g = glyphs.get(ch)
        if g is None or not g[0]:
            g = ["." * space] * height
        for y in range(height):
            rows[y] += [1 if p == "#" else 0 for p in g[y]]
    return rows


def write_png(path, canvas):
    """Writes rows of 0 and 1 as a black-on-white PNG, one pixel each."""
    raw = b"".join(b"\x00" + bytes(0 if p else 255 for p in row) for row in canvas)
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    head = struct.pack(">IIBBBBB", len(canvas[0]), len(canvas), 8, 0, 0, 0, 0)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def png(path, lines, scale=4, gap=6):
    """Draws lines of text one under another, each pixel scale times over."""
    width = max(len(l[0]) for l in lines) + 8
    canvas = []
    for l in lines:
        for row in l:
            canvas.append([0] * 4 + row + [0] * (width - 4 - len(row)))
        canvas += [[0] * width] * gap
    write_png(path, [[p for p in row for _ in range(scale)] for row in canvas for _ in range(scale)])


TEXTS = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789 !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~",
         "Happy New Year", "The quick brown fox jumps over the lazy dog", "Happy Birthday, Grandma! 1984"]


PICTURES = {"Nile", "Bayou"}


def specimen(fonts):
    """Draws specimen.png: a line of text in each letter font, then each picture font's name in
    Windy above its first thirteen pictures."""
    label = fonts["Windy"]
    lines = []
    for name in sorted(fonts, key=lambda n: (n in PICTURES, n)):
        f = fonts[name]
        if name in PICTURES:
            lines.append(line(label["glyphs"], name, label["height"], label["space"]))
            text = "abcdefghijklm"
        else:
            text = name + ": The quick brown fox"
        lines.append(line(f["glyphs"], text, f["height"], f["space"]))
    png(os.path.join(HERE, "specimen.png"), lines)


def social(fonts):
    """Draws social-preview.png, the 1280 by 640 picture GitHub shows when the repository is
    shared: the title in Windy, each other font's name in itself, and some pictures."""
    page = [[0] * 1280 for _ in range(640)]
    def row(items, baseline, gap):
        """Centres a row of (font, text, scale) across the page, all on one baseline."""
        drawn = [(line(fonts[f]["glyphs"], t, fonts[f]["height"], fonts[f]["space"]), fonts[f]["ascent"], k)
                 for f, t, k in items]
        x = (1280 - sum(len(r[0]) * k for r, _, k in drawn) - gap * (len(items) - 1)) // 2
        for rows, ascent, k in drawn:
            for y, r in enumerate(rows):
                for dy in range(k):
                    out = page[baseline - ascent * k + y * k + dy]
                    for dx, p in enumerate(r):
                        if p:
                            out[x + dx * k:x + dx * k + k] = [1] * k
            x += len(rows[0]) * k + gap
    row([("Windy", "Retro Mac pixel fonts", 7)], 140, 0)
    row([("Leman 12", "Thirteen bitmap fonts in homage to the 1984 Macintosh.", 3)], 220, 0)
    row([("Leman", "Leman", 3), ("Riviera", "Riviera", 5), ("Hudson", "Hudson", 3), ("Sunset", "Sunset", 3)], 350, 36)
    row([("Attica", "Attica", 4), ("Lagoon", "Lagoon", 4), ("Thames", "Thames", 4), ("Ransom", "Ransom", 4)], 465, 36)
    row([("Nile", "abcdefg", 3), ("Bayou", "abcdefg", 3)], 575, 48)
    write_png(os.path.join(HERE, "social-preview.png"), page)


def build(source, apple_file, compare_dir):
    head, glyphs = read_source(source)
    height, space = int(head["height"]), int(head["space"])
    check(glyphs, height)
    font = {"name": head["font"], "height": height, "ascent": int(head["ascent"]), "space": space, "fixed": True,
            "glyphs": {c: glyphs[c] for c in WANTED}}
    out = os.path.join(HERE, "fonts", head["font"].lower().replace(" ", "-") + ".json")
    json.dump([font], open(out, "w"))
    print(f"wrote {out}: {len(glyphs)} glyphs, all {height} rows high")
    if compare_dir is None:
        return font

    apple = next(f for f in json.load(open(apple_file)) if f["name"] == head["homage"])["glyphs"]
    scores = sorted(((likeness(glyphs[c], apple[c]), c) for c in WANTED if c in apple and apple[c][0]), reverse=True)
    same = "".join(c for c in WANTED if apple.get(c) and apple[c][0] and shape(glyphs[c]) == shape(apple[c]))
    print(f"  pixel-identical to Apple's {head['homage']}: {len(same)} {same or 'none'}")
    print("  mean likeness: %.0f%%" % (100 * sum(s for s, _ in scores) / len(scores)))
    print("  furthest:", "  ".join("%s %.0f%%" % (c, 100 * s) for s, c in scores[-8:]))
    assert set(same) == set(head["same"]), f"expected only these to match: {head['same'] or 'none'}"
    target = os.path.join(compare_dir, head["font"].lower().replace(" ", "-") + ".png")
    png(target, [l for t in TEXTS for l in (line(apple, t, height, space), line(glyphs, t, height, space))])
    print("  drew", target, "(Apple's line above the homage's, for each text)")
    return font


def main():
    apple_file = compare_dir = None
    if "--compare" in sys.argv:
        apple_file, compare_dir = sys.argv[sys.argv.index("--compare") + 1:][:2]
    fonts = {}
    for source in sorted(glob.glob(os.path.join(HERE, "src", "*.glyphs"))):
        font = build(source, apple_file, compare_dir)
        fonts[font["name"]] = font
    specimen(fonts)
    social(fonts)
    print("drew", os.path.join(HERE, "specimen.png"), "and", os.path.join(HERE, "social-preview.png"))


main()

#!/usr/bin/env python3
"""warp11.net brand: writes the README badges and the 88x31 web buttons as SVG.

The look follows guide.md: black Antonio Bold capitals on colour blocks, a narrow
black gap between blocks, and round ends only at the outer ends of a row. All text
is converted to path outlines, so the SVGs look the same with no fonts installed.

Run `python3 tools/badges.py`, then `node tools/render_badges.js` for the PNGs and
the animated GIF. Read docs/badges.md for the full procedure.
"""
import base64
import json
import os
import urllib.parse

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts")
OUT = os.path.join(ROOT, "badges")

# ---- palette (see guide.md)
SPACE = "#000000"
TANGERINE = "#ff9c40"
PEACH = "#ffb27a"
SAND = "#ffd7a8"
ORCHID = "#c98fd6"
PERIWINKLE = "#9a9cff"
SKY = "#8ec8ff"
BRICK = "#e0634f"
BAR_COLS = [TANGERINE, PEACH, ORCHID, PERIWINKLE, SKY, SAND, BRICK]

PHONE = "+1-858-3EX-WARP"
RAW = "https://raw.githubusercontent.com/warp11-net/brand/main/badges"


class Outliner:
    """Converts a string to one SVG path from the outlines of a TTF font."""

    def __init__(self, fname):
        """Loads the font file `fname` from the fonts folder."""
        f = TTFont(os.path.join(FONTS, fname))
        self.gs, self.cmap = f.getGlyphSet(), f.getBestCmap()
        self.upm = f["head"].unitsPerEm
        self.cap = f["OS/2"].sCapHeight / self.upm

    def width(self, text, size, ls=0.0):
        """Returns the advance width of `text` at `size` px with letter spacing `ls` (in em)."""
        adv = sum(self.gs[self.cmap[ord(c)]].width for c in text)
        return adv * size / self.upm + ls * size * (len(text) - 1)

    def path(self, text, x, y, size, ls=0.0, anchor="start"):
        """Returns SVG path data for `text` with its baseline at `y`, anchored at `x`."""
        s = size / self.upm
        w = self.width(text, size, ls)
        cx = x - w if anchor == "end" else x - w / 2 if anchor == "middle" else x
        pen = SVGPathPen(self.gs)
        for ch in text:
            g = self.cmap[ord(ch)]
            self.gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
            cx += self.gs[g].width * s + ls * size
        return pen.getCommands()


BOLD = Outliner("Antonio-Bold.ttf")


def text(x, y, cap_px, s, fill, anchor="start", ls=0.04):
    """Returns an outlined text path whose capitals are `cap_px` tall, baseline at `y`."""
    size = cap_px / BOLD.cap
    return f'<path d="{BOLD.path(s, x, y, size, ls, anchor)}" fill="{fill}"/>'


def text_width(s, cap_px, ls=0.04):
    """Returns the width of outlined text whose capitals are `cap_px` tall."""
    return BOLD.width(s, cap_px / BOLD.cap, ls)


def block(x, y, w, h, fill, left=False, right=False):
    """Returns a console block: a rectangle with an optional round left and/or right end."""
    r = h / 2
    d = f"M{x + (r if left else 0):g} {y:g} H{x + w - (r if right else 0):g} "
    d += f"A{r:g} {r:g} 0 0 1 {x + w - r:g} {y + h:g} " if right else f"V{y + h:g} "
    d += f"H{x + (r if left else 0):g} "
    d += f"A{r:g} {r:g} 0 0 1 {x + r:g} {y:g} Z" if left else f"V{y:g} Z"
    return f'<path d="{d}" fill="{fill}"/>'


def svg(w, h, body, bg=SPACE, title=None):
    """Returns a complete SVG document of `w` x `h` px, with an optional background and title."""
    t = f"<title>{title}</title>\n" if title else ""
    fill = f'<rect width="{w}" height="{h}" fill="{bg}"/>\n' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{title or ""}">\n{t}{fill}{body}\n</svg>\n')


def write(rel, s):
    """Writes the string `s` to the path `rel` under the badges folder."""
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(s)


# ---- README badges (shields-style, 20 px tall)

BADGE_H = 20
BADGE_CAP = 10.5   # capital height of the label text, in px
BADGE_GAP = 2      # the black gap between blocks
BADGES = {
    # file name -> segments of (label, block colour). The first two are always WARP and 11.
    "warp11": [(".NET", SKY)],
    "powered-by-dmodem": [("POWERED BY D-MODEM", SKY)],
    "dial-in": [("DIAL " + PHONE, PEACH)],
    "telnet": [("TELNET WARP11.NET", PERIWINKLE)],
    "node-online": [("NODE 01 ONLINE", SKY)],
}


def badge(segments, h=BADGE_H):
    """Returns (svg body, width) for a badge: WARP, 11 and the given segments on a black pill.

    The text is right-aligned and sits a little low in each block, the console way.
    """
    segs = [("WARP", TANGERINE), ("11", ORCHID)] + segments
    cap = BADGE_CAP * h / BADGE_H
    pad_l, pad_r = h * 0.3, h * 0.3
    r = h / 2
    widths = []
    for i, (s, _) in enumerate(segs):
        w = text_width(s, cap) + pad_l + pad_r
        if i == 0:
            w += r * 0.5
        if i == len(segs) - 1:
            w += r * 0.5
        widths.append(round(w))
    total = sum(widths) + BADGE_GAP * (len(segs) - 1)
    o = [block(0, 0, total, h, SPACE, True, True)]  # the black backing makes the gaps black
    x = 0
    base = h - (h - cap) / 2 + h * 0.05
    for i, ((s, col), w) in enumerate(zip(segs, widths)):
        last = i == len(segs) - 1
        o.append(block(x, 0, w, h, col, left=i == 0, right=last))
        tx = x + w - pad_r - (r * 0.5 if last else 0)
        o.append(text(tx, base, cap, s, SPACE, "end"))
        x += w + BADGE_GAP
    return "\n".join(o), total


def badge_title(name):
    """Returns the accessible title of a badge from its segments."""
    return "WARP11 " + " ".join(s for s, _ in BADGES[name])


# ---- 88x31 buttons

BW, BH = 88, 31


def bars(x, y, w, h, cols, fill_to=None):
    """Returns a row of thin console bars across `w` px. Only bars left of `fill_to` are drawn."""
    weights = [1.2, 0.8, 1.4, 0.7, 1.0, 0.9, 1.0]
    gap = 2
    avail = w - gap * (len(cols) - 1)
    o, cx = [], x
    for i, c in enumerate(cols):
        bw = round(avail * weights[i] / sum(weights)) if i < len(cols) - 1 else x + w - cx
        if fill_to is None or cx + bw <= fill_to:
            o.append(block(cx, y, bw, h, c, left=i == 0, right=i == len(cols) - 1))
        elif cx < fill_to:
            o.append(block(cx, y, fill_to - cx, h, c, left=i == 0))
        cx += bw + gap
    return "\n".join(o)


def frame_bars(fill_to=None):
    """Returns the top and bottom bar rows of a button. `fill_to` clips the bottom row."""
    return bars(2, 2, 84, 2, BAR_COLS) + "\n" + bars(2, 27, 84, 2, BAR_COLS[::-1], fill_to)


def button_logo():
    """Returns the body of the main button: the primary logo between two bar rows."""
    y, h = 6, 19
    o = [frame_bars()]
    o.append(block(2, y, 38, h, TANGERINE, left=True))
    o.append(text(37, y + h - 2, 12, "WARP", SPACE, "end"))
    o.append(block(42, y, 19, h, ORCHID))
    o.append(text(58, y + h - 2, 12, "11", SPACE, "end"))
    o.append(block(63, y, 23, 9, SKY, right=True))
    o.append(text(81, y + 7, 6, ".NET", SPACE, "end"))
    o.append(block(63, y + 11, 11, 8, PEACH))
    o.append(block(76, y + 11, 10, 8, BRICK, right=True))
    return "\n".join(o)


def button_dial(line2=PHONE, colour=SAND, fill_to=None):
    """Returns the body of the dial-in button: services on top, the phone line under them."""
    y, h = 6, 9
    o = [frame_bars(fill_to)]
    o.append(block(2, y, 30, h, TANGERINE, left=True))
    o.append(text(29, y + h - 2, 6, "DIAL-UP", SPACE, "end"))
    o.append(block(34, y, 28, h, ORCHID))
    o.append(text(59, y + h - 2, 6, "TELNET", SPACE, "end"))
    o.append(block(64, y, 22, h, SKY, right=True))
    o.append(text(81, y + h - 2, 6, "SSH", SPACE, "end"))
    # whole-pixel capitals on a whole-pixel baseline keep the small text crisp
    ls = 0.08
    while text_width(line2, 8, ls) > 82:
        ls -= 0.01
    o.append(text(44, 24, 8, line2, colour, "middle", ls=ls))
    return "\n".join(o)


# The animated button: (file stem, svg body, delay in ms). render_badges.js makes the GIF.
def gif_frames():
    """Returns the frames of the animated button: logo, dial-in, then a connect handshake."""
    f = [("00-logo", button_logo(), 2600), ("01-dial", button_dial(), 2200)]
    for i in range(8):
        f.append((f"{2 + i:02d}-shake", button_dial("CONNECTING" + "." * (i % 4), PERIWINKLE,
                                                     fill_to=2 + round(84 * (i + 1) / 8)), 140))
    f.append(("10-connect", button_dial("CONNECT 33600", PERIWINKLE, fill_to=86), 1400))
    return f


# ---- shields.io snippet

def shields_logo():
    """Returns the warp gauge (eleven bars) as a small SVG data URI for the shields.io `logo` field."""
    cols = [SKY] * 3 + [PERIWINKLE] * 3 + [ORCHID] * 2 + [PEACH] * 2 + [BRICK]
    rects = "".join(f'<rect x="{1 + i * 2.1:.1f}" y="{22 - (5 + i * 1.6):.1f}" width="1.5" '
                    f'height="{5 + i * 1.6:.1f}" rx=".75" fill="{c}"/>' for i, c in enumerate(cols))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 25 24">{rects}</svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


def shields_url(message, colour, label="WARP11"):
    """Returns a shields.io static badge URL in the brand colours, with the gauge as logo."""
    q = urllib.parse.urlencode({"style": "flat-square", "labelColor": "000000",
                                "logo": shields_logo()}, quote_via=urllib.parse.quote)
    msg = urllib.parse.quote(message.replace("-", "--").replace("_", "__").replace(" ", "_"))
    return f"https://img.shields.io/badge/{label}-{msg}-{colour.lstrip('#')}?{q}"


def snippets():
    """Returns the Markdown and HTML snippets file for README badges and the web buttons."""
    o = ["# warp11.net badge snippets", "",
         "Copy a line into a README or a web page. Generated by `tools/badges.py`.", "",
         "## Brand badges (self-hosted SVG)", ""]
    for name in BADGES:
        o += [f"`{name}`", "", "```markdown",
              f"[![{badge_title(name)}]({RAW}/svg/badge-{name}.svg)](https://warp11.net)", "```", ""]
    o += ["## shields.io badges", "",
          "Use these where only shields.io is allowed. They use the gauge as the logo.", ""]
    for msg, col in [("WARP11.NET", SKY), ("POWERED BY D-MODEM", SKY), ("DIAL " + PHONE, PEACH)]:
        o += ["```markdown", f"[![{msg}]({shields_url(msg, col)})](https://warp11.net)", "```", ""]
    o += ["## 88x31 buttons", "", "```html",
          f'<a href="https://warp11.net"><img src="{RAW}/png/button-88x31.png" width="88" height="31" '
          'alt="warp11.net"></a>',
          f'<a href="https://warp11.net"><img src="{RAW}/gif/button-88x31.gif" width="88" height="31" '
          'alt="warp11.net: dial in"></a>', "```", ""]
    return "\n".join(o)


def main():
    """Writes all badge and button SVGs, the GIF frame list and the snippets file."""
    for name, segs in BADGES.items():
        body, w = badge(segs)
        write(f"svg/badge-{name}.svg", svg(w, BADGE_H, body, bg=None, title=badge_title(name)))
    write("svg/button-88x31.svg", svg(BW, BH, button_logo(), title="warp11.net"))
    write("svg/button-88x31-dial.svg", svg(BW, BH, button_dial(), title="warp11.net: dial " + PHONE))
    frames = []
    for stem, body, ms in gif_frames():
        write(f"frames/{stem}.svg", svg(BW, BH, body))
        frames.append({"svg": f"frames/{stem}.svg", "ms": ms})
    write("frames/frames.json", json.dumps(frames, indent=1) + "\n")
    write("SNIPPETS.md", snippets())


if __name__ == "__main__":
    main()

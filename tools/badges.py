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

PHONE = "+1-858-3EX-WARP"          # the main line, +1-858-339-9277
PHONE_BACKUP = "+1-424-HEY-WARP"   # the backup line, +1-424-439-9277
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
    "dial-in-backup": [("BACKUP " + PHONE_BACKUP, PEACH)],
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


def logo_row(y):
    """Returns the primary logo as a 19 px row with its top at `y`: WARP, 11 and .NET."""
    h = 19
    return "\n".join([
        block(2, y, 38, h, TANGERINE, left=True), text(37, y + h - 2, 12, "WARP", SPACE, "end"),
        block(42, y, 19, h, ORCHID), text(58, y + h - 2, 12, "11", SPACE, "end"),
        block(63, y, 23, 9, SKY, right=True), text(81, y + 7, 6, ".NET", SPACE, "end"),
        block(63, y + 11, 11, 8, PEACH), block(76, y + 11, 10, 8, BRICK, right=True)])


def pills_row(y):
    """Returns the services row (DIAL-UP, TELNET, SSH) as 9 px pills with their top at `y`."""
    h = 9
    return "\n".join([
        block(2, y, 30, h, TANGERINE, left=True), text(29, y + h - 2, 6, "DIAL-UP", SPACE, "end"),
        block(34, y, 28, h, ORCHID), text(59, y + h - 2, 6, "TELNET", SPACE, "end"),
        block(64, y, 22, h, SKY, right=True), text(81, y + h - 2, 6, "SSH", SPACE, "end")])


def line_row(baseline, s, colour, cap=8, max_w=82, layout=None):
    """Returns one centred line of `cap` px capitals on the whole-pixel `baseline`, fitted to `max_w` px.

    `layout` is the text used to fit and centre the line. Give the longest form of a changing
    line (for example "CONNECTING...") so that the line does not move when the dots change.
    """
    layout = layout or s
    # whole-pixel capitals on a whole-pixel baseline keep the small text crisp
    ls = 0.08
    while text_width(layout, cap, ls) > max_w:
        ls -= 0.01
    return text(44 - text_width(layout, cap, ls) / 2, baseline, cap, s, colour, "start", ls=ls)


def button_logo():
    """Returns the body of the main button: the primary logo between two bar rows."""
    return frame_bars() + "\n" + logo_row(6)


def button_dial(line2=PHONE, colour=SAND, fill_to=None):
    """Returns the body of the dial-in button: services on top, the phone line under them."""
    return frame_bars(fill_to) + "\n" + pills_row(6) + "\n" + line_row(24, line2, colour)


# The animated button is a tape that scrolls up in a window between the two bar rows.
# Tape positions are in px at scroll 0. Each stop shows one part of the tape.
WIN_Y, WIN_H = 5, 21          # the window between the bar rows
TAPE_PILLS = 33               # top of the services row
TAPE_PHONE = 60               # baseline of the phone line (its own stop)
TAPE_CONNECT = 78             # baseline of the connect line (its own stop)
TAPE_LOOP = 86                # top of a second logo row; scrolling to it returns to the first frame
LINE_CAP = 10                 # the phone and connect lines are large on their own stops, so they are easy to read
# A 10 px line is centred in the window when its baseline is at y = 21.
STOP_LOGO, STOP_PILLS = 0, TAPE_PILLS - 11
STOP_PHONE, STOP_CONNECT, STOP_LOOP = TAPE_PHONE - 21, TAPE_CONNECT - 21, TAPE_LOOP - 6


def tape_frame(scroll, connect="CONNECTING", fill_to=None, phone=PHONE):
    """Returns the body of one animated frame: the tape scrolled up by `scroll` px, in the window.

    `connect` is the text of the connect line. `fill_to` clips the bottom bar row (the connect progress).
    `phone` is the phone number on the third stop.
    """
    layout = "CONNECTING..." if connect.startswith("CONNECTING") else None
    tape = "\n".join([logo_row(6), pills_row(TAPE_PILLS),
                      line_row(TAPE_PHONE, phone, SAND, LINE_CAP, 84),
                      line_row(TAPE_CONNECT, connect, PERIWINKLE, LINE_CAP, 84, layout),
                      logo_row(TAPE_LOOP)])
    return (f'<defs><clipPath id="win"><rect x="0" y="{WIN_Y}" width="{BW}" height="{WIN_H}"/></clipPath></defs>\n'
            f'{frame_bars(fill_to)}\n<g clip-path="url(#win)"><g transform="translate(0 {-scroll})">\n'
            f'{tape}\n</g></g>')


def scroll_frames(stem, start, end, connect="CONNECTING", phone=PHONE, step=2, ms=40):
    """Returns the frames that scroll the tape from `start` to `end` px, `step` px each."""
    return [(f"{stem}-{i:02d}", tape_frame(min(end, start + step * (i + 1)), connect, phone=phone), ms)
            for i in range((end - start + step - 1) // step)]


# The animated button: (file stem, svg body, delay in ms). render_badges.js makes the GIF.
def gif_frames(phone=PHONE):
    """Returns the frames of the animated button that shows the phone number `phone`.

    Sequence: the logo; scroll up to the DIAL-UP, TELNET and SSH pills; scroll up to the phone
    number; scroll up to the connect line, where the bottom bars fill while it connects; then
    scroll up to the second logo row, which looks the same as the first frame, so the loop is seamless.
    """
    f = [("00-logo", tape_frame(STOP_LOGO, phone=phone), 2400)]
    f += scroll_frames("01-up", STOP_LOGO, STOP_PILLS, phone=phone)
    f.append(("02-pills", tape_frame(STOP_PILLS, phone=phone), 1800))
    f += scroll_frames("03-up", STOP_PILLS, STOP_PHONE, phone=phone)
    f.append(("04-phone", tape_frame(STOP_PHONE, phone=phone), 2200))
    f += scroll_frames("05-up", STOP_PHONE, STOP_CONNECT, phone=phone)
    for i in range(8):
        f.append((f"06-shake-{i}", tape_frame(STOP_CONNECT, "CONNECTING" + "." * (i % 4),
                                              fill_to=2 + round(84 * (i + 1) / 8), phone=phone), 160))
    f.append(("07-connect", tape_frame(STOP_CONNECT, "CONNECT 33600", fill_to=86, phone=phone), 2200))
    # the last scroll stops one step short: the first frame is the end position
    f += scroll_frames("08-loop", STOP_CONNECT, STOP_LOOP, "CONNECT 33600", phone)[:-1]
    return f


# The animated GIFs: file name (in gif/) -> the phone number it shows.
GIFS = {"button-88x31": PHONE, "button-88x31-backup": PHONE_BACKUP}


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
          'alt="warp11.net: dial in"></a>',
          f'<a href="https://warp11.net"><img src="{RAW}/gif/button-88x31-backup.gif" width="88" height="31" '
          'alt="warp11.net: backup line"></a>', "```", ""]
    return "\n".join(o)


def main():
    """Writes all badge and button SVGs, the GIF frame list and the snippets file."""
    for name, segs in BADGES.items():
        body, w = badge(segs)
        write(f"svg/badge-{name}.svg", svg(w, BADGE_H, body, bg=None, title=badge_title(name)))
    write("svg/button-88x31.svg", svg(BW, BH, button_logo(), title="warp11.net"))
    write("svg/button-88x31-dial.svg", svg(BW, BH, button_dial(), title="warp11.net: dial " + PHONE))
    write("svg/button-88x31-dial-backup.svg", svg(BW, BH, button_dial(PHONE_BACKUP),
                                                  title="warp11.net: backup line " + PHONE_BACKUP))
    gifs = {}
    for gif, phone in GIFS.items():
        gifs[gif] = []
        for stem, body, ms in gif_frames(phone):
            write(f"frames/{gif}/{stem}.svg", svg(BW, BH, body))
            gifs[gif].append({"svg": f"frames/{gif}/{stem}.svg", "ms": ms})
    write("frames/frames.json", json.dumps(gifs, indent=1) + "\n")
    write("SNIPPETS.md", snippets())


if __name__ == "__main__":
    main()

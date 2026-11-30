# Badges and 88x31 buttons

This document tells you about the warp11.net README badges and 88x31 web buttons.
It tells you which files to use and how to make them again.

## Files

All output files are in the `badges/` folder.

| File | Use |
| --- | --- |
| `svg/badge-warp11.svg` | The main badge: WARP, 11, .NET. Use it in a README. |
| `svg/badge-powered-by-dmodem.svg` | Use it in a project that runs on the D-Modem stack. |
| `svg/badge-dial-in.svg` | Shows the main phone line, +1-858-3EX-WARP. |
| `svg/badge-telnet.svg` | Shows the telnet address. |
| `svg/badge-node-online.svg` | A status badge for node 01. |
| `png/badge-*.png`, `png/badge-*@2x.png` | The same badges as PNG, for sites that do not show SVG. |
| `svg/button-88x31.svg`, `png/button-88x31.png` | The 88x31 button with the primary logo. |
| `svg/button-88x31-dial.svg`, `png/button-88x31-dial.png` | The 88x31 button with the services and the phone line. |
| `png/button-88x31*@2x.png` | The buttons at 176x62, for high-density screens. Show them at 88x31. |
| `gif/button-88x31.gif` | The animated button. It shows the logo, then the dial-in panel, then a connect sequence. It loops. |
| `frames/` | The source frames of the animated button. Do not use them directly. |
| `SNIPPETS.md` | Markdown and HTML lines to copy. It includes shields.io badges. |

## Which badge to use

1. Use the self-hosted SVG badges from `SNIPPETS.md` when you can. They use the brand font and shapes.
2. Use the shields.io lines when a site permits only shields.io images. These use the shields.io font, a black label and the warp gauge as the logo.
3. Use the 88x31 PNG on a web page. Use the GIF when you want the animation.
4. Always set `width="88" height="31"` on a button. Do not scale it to a different size.

## Design rules

The badges and buttons obey the rules in `guide.md`:

- The text is Antonio Bold, in capitals, in black, on a colour block.
- WARP is always on tangerine and 11 is always on orchid.
- There is a black gap between blocks. Only the outer ends of a row are round.
- The 88x31 buttons have a row of thin palette bars at the top and the bottom.
- The text is converted to path outlines. Thus, the SVG files do not need fonts.
- The small text on the buttons has a height of a whole number of pixels and sits on a whole-pixel baseline. This keeps it sharp at 1x.

The badges use Antonio, not a monospace font, for the "POWERED BY D-MODEM" text. This keeps the badge in one style.

## How to make the files again

You must have Python 3 with `fonttools` and `pillow`, and Node.js with Playwright and Chromium.
The Antonio fonts are in `fonts/`.

1. Install the Python packages:

       pip install fonttools pillow

2. Write the SVG files, the GIF frames and `SNIPPETS.md`:

       python3 tools/badges.py

3. Make the PNG files and the GIF:

       node tools/render_badges.js

## How to add a badge

1. Open `tools/badges.py`.
2. Add a line to the `BADGES` table. Give a file name, the label text and a block colour from the palette.
3. Do steps 2 and 3 of "How to make the files again".

The first two blocks, WARP and 11, are always added. Do not add them again.

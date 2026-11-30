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
| `svg/badge-dial-in-backup.svg` | Shows the backup phone line, +1-424-HEY-WARP. |
| `svg/badge-telnet.svg` | Shows the telnet address. |
| `svg/badge-node-online.svg` | A status badge for node 01. |
| `png/badge-*.png`, `png/badge-*@2x.png` | The same badges as PNG, for sites that do not show SVG. |
| `svg/button-88x31.svg`, `png/button-88x31.png` | The 88x31 button with the primary logo. |
| `svg/button-88x31-dial.svg`, `png/button-88x31-dial.png` | The 88x31 button with the services and the phone line. |
| `svg/button-88x31-dial-backup.svg`, `png/button-88x31-dial-backup.png` | The same, with the backup phone line. |
| `png/button-88x31*@2x.png` | The buttons at 176x62, for high-density screens. Show them at 88x31. |
| `gif/button-88x31.gif` | The animated button. It starts with the logo. The content then moves up to show the DIAL-UP, TELNET and SSH pills. It moves up again to show the phone number. It moves up a third time to show the connect message. The bottom bars fill while it connects. Then the logo moves up into view again, so the loop has no jump. It shows the main line, +1-858-3EX-WARP. |
| `gif/button-88x31-backup.gif` | The same animated button, with the backup line, +1-424-HEY-WARP. |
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

## How the animated button works

The animated button is a tape that moves up in a window between the two bar rows.
The tape has five rows, from top to bottom: the logo, the pills, the phone number, the connect line and a second logo.

The animation has four stops. Each stop shows only one row:

1. The logo. It stays for 2.4 seconds.
2. The pills. The tape moves up 2 px in each frame to this stop. It stays for 1.8 seconds.
3. The phone number, in larger text (10 px capitals). It stays for 2.2 seconds.
4. The connect line, also in 10 px capitals. It shows CONNECTING while the bottom bar row fills. Then it shows CONNECT 33600 for 2.2 seconds.

After the last stop, the tape moves up to the second logo. The second logo is at the same position as the first logo in the first frame. Thus the GIF starts again with no jump.

To change the timing, change `gif_frames()` in `tools/badges.py`.
To add an animated button with a different phone number, add a line to the `GIFS` table.
To change the tape positions, change `TAPE_PILLS`, `TAPE_PHONE`, `TAPE_CONNECT` and `TAPE_LOOP`. Make sure that no part of a different row shows at a stop.

## How to add a badge

1. Open `tools/badges.py`.
2. Add a line to the `BADGES` table. Give a file name, the label text and a block colour from the palette.
3. Do steps 2 and 3 of "How to make the files again".

The first two blocks, WARP and 11, are always added. Do not add them again.

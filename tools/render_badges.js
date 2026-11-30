// warp11.net brand: renders badges/svg/*.svg to badges/png/ (1x and @2x),
// and the frames in badges/frames/ to the animated buttons in badges/gif/.
// Run `python3 tools/badges.py` first. Needs Playwright with Chromium, and Python with Pillow.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const out = path.join(__dirname, '..', 'badges');

/** Returns the width and height in px that are written on the root element of an SVG. */
function size(svg) {
  const [, w, h] = svg.match(/width="(\d+)" height="(\d+)"/).map(Number);
  return [w, h];
}

/** Renders one SVG string to a PNG file at the given scale, with a transparent background. */
async function shot(browser, svg, scale, file) {
  const [w, h] = size(svg);
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
  await page.screenshot({ path: file, omitBackground: true });
  await page.close();
}

/** Renders every SVG and GIF frame, then joins the frames into the GIF with Pillow. */
async function main() {
  const browser = await chromium.launch();
  fs.mkdirSync(path.join(out, 'png'), { recursive: true });
  for (const f of fs.readdirSync(path.join(out, 'svg')).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(out, 'svg', f), 'utf8');
    const base = path.join(out, 'png', f.replace('.svg', ''));
    await shot(browser, svg, 1, `${base}.png`);
    await shot(browser, svg, 2, `${base}@2x.png`);
  }
  const gifs = JSON.parse(fs.readFileSync(path.join(out, 'frames', 'frames.json'), 'utf8'));
  for (const fr of Object.values(gifs).flat()) {
    const svg = fs.readFileSync(path.join(out, fr.svg), 'utf8');
    await shot(browser, svg, 1, path.join(out, fr.svg.replace('.svg', '.png')));
  }
  await browser.close();
  execFileSync('python3', [path.join(__dirname, 'make_gif.py')], { stdio: 'inherit' });
}

main();

// Turns an SVG into a PNG with Playwright:  node render.js in.svg out.png 2
// The game's Nunito font (assets/fonturi) is embedded so the text looks like in the game.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const [svg, png, scale] = process.argv.slice(2);
  const src = fs.readFileSync(svg, 'utf8');
  const m = src.match(/viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"/);
  const w = +m[3], h = +m[4];
  const fontDir = path.join(__dirname, '..', '..', 'assets', 'fonturi');
  let css = '';
  for (const [file, range] of [['nunito-latin.woff2', 'U+0000-00FF,U+2000-206F'], ['nunito-latin-ext.woff2', 'U+0100-02BA,U+1E00-1E9F']]) {
    const f = path.join(fontDir, file);
    if (fs.existsSync(f)) css += `@font-face{font-family:Nunito;font-weight:500 900;src:url(data:font/woff2;base64,${fs.readFileSync(f).toString('base64')}) format("woff2");unicode-range:${range}}`;
  }
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: +(scale || 1) });
  await p.setContent(`<html><head><style>${css} svg{display:block;width:${w}px;height:${h}px}</style></head><body style="margin:0">${src}</body></html>`);
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: png, clip: { x: 0, y: 0, width: w, height: h } });
  await b.close();
})();

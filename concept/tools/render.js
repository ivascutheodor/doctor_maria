const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [svg, png, scale] = process.argv.slice(2);
  const src = fs.readFileSync(svg, 'utf8');
  const m = src.match(/viewBox="0 0 (\d+) (\d+)"/);
  const w = +m[1], h = +m[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: +(scale||1) });
  await p.setContent(`<html><body style="margin:0">${src}</body></html>`);
  await p.screenshot({ path: png, clip: { x: 0, y: 0, width: w, height: h } });
  await b.close();
})();

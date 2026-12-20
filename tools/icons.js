// Makes the Home Screen icons (assets/icon-*.png) from Muffy's face.
// Run from the repo root:  node tools/icons.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const muffy = fs.readFileSync(path.join(root, "assets/muffy.svg"), "utf8")
  .replace(/viewBox="[^"]*"/, 'viewBox="170 170 460 460"');   // just the head

const html = (px) => `<html><body style="margin:0">
<div style="width:${px}px;height:${px}px;background:radial-gradient(circle at 50% 40%,#3b4a86,#1c2246);display:grid;place-items:center;overflow:hidden">
  <div style="width:${px * 0.82}px;height:${px * 0.82}px;border-radius:50%;background:#cfe0cb;display:grid;place-items:center">
    <div style="width:${px * 0.72}px;height:${px * 0.72}px;margin-top:${px * 0.02}px">${muffy.replace("<svg ", '<svg width="100%" height="100%" ')}</div>
  </div>
</div></body></html>`;

(async () => {
  const b = await chromium.launch();
  for (const px of [180, 192, 512]) {
    const p = await b.newPage({ viewport: { width: px, height: px } });
    await p.setContent(html(px));
    await p.screenshot({ path: path.join(root, `assets/icon-${px}.png`) });
    await p.close();
  }
  await b.close();
  console.log("icons ok");
})();

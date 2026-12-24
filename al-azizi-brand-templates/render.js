#!/usr/bin/env node
// node render.js posts/a.json [posts/b.json ...] [--out previews] [--final]
// --final refuses to export while the logo is still a placeholder.
const fs = require('fs'), path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');
const { build, LAYOUTS } = require('./template');
const MAX_BYTES = 800 * 1000;

const args = process.argv.slice(2);
const final = args.includes('--final');
const oi = args.indexOf('--out');
const out = path.resolve(oi >= 0 ? args[oi + 1] : path.join(__dirname, 'previews'));
const files = args.filter((a, i) => !a.startsWith('--') && (oi < 0 || i !== oi + 1));

function findLogo() {
  for (const ext of ['svg', 'png']) {
    const rel = `assets/logo/al-azizi-mark.${ext}`, f = path.join(__dirname, rel);
    if (!fs.existsSync(f)) continue;
    // PNG colour type: 4 and 6 carry alpha, 3 is a palette (may carry it)
    if (ext === 'png' && ![3, 4, 6].includes(fs.readFileSync(f)[25])) throw new Error(`${rel} has no transparency. Use a transparent PNG or an SVG.`);
    return rel;
  }
  return null;
}

(async () => {
  if (!files.length) throw new Error('Usage: node render.js posts/<post>.json [--out dir] [--final]');
  const logo = findLogo();
  if (!logo && final) throw new Error('No logo file in assets/logo/, so --final is blocked.');
  if (!logo) console.warn('! No logo file found: drawing the marked placeholder.');
  const whatsapp = fs.readFileSync(path.join(__dirname, 'assets/icons/whatsapp.svg'), 'utf8');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const tmp = path.join(__dirname, `.render-${process.pid}.html`);
  try {
    for (const file of files) {
      const post = JSON.parse(fs.readFileSync(file, 'utf8'));
      if (!post.photo || !fs.existsSync(path.join(__dirname, post.photo.file))) throw new Error(`${file}: photo.file not found (path is relative to this folder)`);
      const { w, h, safe } = LAYOUTS[post.template] || {};
      fs.writeFileSync(tmp, build(post, { logo, whatsapp }));
      const page = await browser.newPage({ viewport: { width: w, height: h } });
      await page.goto(pathToFileURL(tmp).href);
      const problems = await page.evaluate(async safe => {
        await document.fonts.ready;
        const bad = [];
        // photo: cover the band, then zoom / focus
        const img = document.getElementById('photo'); await img.decode();
        const box = img.parentElement, d = img.dataset;
        const s = Math.max(box.clientWidth / img.naturalWidth, box.clientHeight / img.naturalHeight) * Math.max(1, +d.zoom);
        const iw = img.naturalWidth * s, ih = img.naturalHeight * s;
        img.style.cssText = `width:${iw}px;height:${ih}px;left:${(box.clientWidth - iw) * d.x}px;top:${(box.clientHeight - ih) * d.y}px`;
        // headline: largest size that fits the safe width
        const H = document.querySelector('.headline'), room = safe[2] - safe[0];
        let size = +H.dataset.max;
        const wide = () => Math.max(...[...H.children].map(e => e.getBoundingClientRect().width));
        for (H.style.fontSize = size + 'px'; wide() > room && size > +H.dataset.min;) H.style.fontSize = --size + 'px';
        if (wide() > room) bad.push(`headline too long for ${size}px (smallest phone-readable size); shorten it`);
        const boxes = [...document.querySelectorAll('.check')].map(e => [e.textContent.trim().slice(0, 28), e.getBoundingClientRect()]);
        for (const [t, r] of boxes) if (r.left < safe[0] - 1 || r.top < safe[1] - 1 || r.right > safe[2] + 1 || r.bottom > safe[3] + 1)
          bad.push(`"${t}" leaves the safe zone (${[r.left, r.top, r.right, r.bottom].map(Math.round)})`);
        return { bad, size, scale: s };
      }, safe);
      if (problems.bad.length) throw new Error(`${file}:\n  ${problems.bad.join('\n  ')}`);
      if (problems.scale > 2) console.warn(`! ${file}: photo is enlarged ${problems.scale.toFixed(2)}x and may look soft; use a larger original.`);
      let q = 92, buf;
      do { buf = await page.screenshot({ type: 'jpeg', quality: q }); q -= 6; } while (buf.length > MAX_BYTES && q > 40);
      if (buf.length > MAX_BYTES) throw new Error(`${file}: cannot get under 800 KB`);
      const dest = path.join(out, path.basename(file, '.json') + '.jpg');
      fs.writeFileSync(dest, buf);
      console.log(`${dest}  ${w}x${h}  ${(buf.length / 1000).toFixed(0)} KB  headline ${problems.size}px  photo x${problems.scale.toFixed(2)}`);
      await page.close();
    }
  } finally { fs.rmSync(tmp, { force: true }); await browser.close(); }
})().catch(e => { console.error('ERROR ' + e.message); process.exit(1); });

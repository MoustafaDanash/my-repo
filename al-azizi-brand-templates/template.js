// Builds the HTML for one post. Layout numbers are per template; brand values are in template.css.
const COPY = {
  headline: ['Anatomy you can feel.', 'Aesthetics you can see.'],
  sub: 'Digital precision. Human finish.',
  phone: '+20 120 360 5552',
  place: 'Damanhour, Egypt',
  cta: 'Send your next Case on WhatsApp',
};

// safe = [left, top, right, bottom] edges that all text and the logo must stay inside.
// photo = [top, height] of the photo band; headlineMax = largest headline size (auto-shrinks to fit).
const LAYOUTS = {
  'photo-post':     { w: 1080, h: 1350, safe: [64, 56, 1016, 1294], photo: [0, 930],   brand: 56,  text: 134, headlineMax: 98,  footer: 60 },
  'carousel-cover': { w: 1080, h: 1350, safe: [64, 56, 1016, 1294], photo: [0, 930],   brand: 56,  text: 134, headlineMax: 114, footer: 60, arrow: true },
  'end-card-4x5':   { w: 1080, h: 1350, safe: [64, 56, 1016, 1294], photo: [0, 830],   brand: 56,  text: 340, headlineMax: 98,  end: 60 },
  'end-card-9x16':  { w: 1080, h: 1920, safe: [64, 384, 960, 1440], photo: [400, 640], brand: 392, text: 740, headlineMax: 92,  end: 484, fadeTop: true },
};
const HEADLINE_MIN = 76;

const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const PIN = `<svg viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="1.7"><path d="M12 21.5s7-6.6 7-12a7 7 0 0 0-14 0c0 5.4 7 12 7 12z"/><circle cx="12" cy="9.5" r="2.5"/></svg>`;
const ARROW = `<svg class="abs" style="right:64px;bottom:58px" width="72" height="34" viewBox="0 0 72 34" fill="none" stroke="var(--cyan)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 17h66M54 3l14 14-14 14"/></svg>`;
const WAVE = `<svg class="wave" width="352" height="34" viewBox="0 0 352 34" fill="none"><path d="M2 30C70 2 128 8 184 17S296 26 350 4" stroke="var(--cyan)" stroke-width="3" stroke-linecap="round"/></svg>`;

function build(post, { logo, whatsapp }) {
  const L = LAYOUTS[post.template];
  if (!L) throw new Error(`Unknown template "${post.template}". Use: ${Object.keys(LAYOUTS).join(', ')}`);
  const headline = post.headline || COPY.headline;
  if (!Array.isArray(headline) || headline.length !== 2) throw new Error('headline must be exactly two lines: ["cream line", "gold line"]');
  const wa = whatsapp.replace('<svg', '<svg fill="#fff"');
  const p = { zoom: 1, x: 0.5, y: 0.5, ...post.photo };
  const g = { x: 0.5, y: 0.5, w: 0.42, h: 0.34, ...post.glow }; // subject position inside the photo band, 0..1
  const [top, height] = L.photo;
  const fade = `linear-gradient(180deg,${L.fadeTop ? 'transparent 0%,#000 26%' : '#000 0%'},#000 75%,transparent 100%)`;
  const contact = `<div class="item check">${wa}<span>WhatsApp ${COPY.phone}</span></div>`;
  const place = `<div class="item check">${PIN}<span>${COPY.place}</span></div>`;
  const mark = logo ? `<img class="mark" src="${logo}">` : `<div class="placeholder">LOGO<br>FILE<br>NEEDED</div>`;

  return `<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="template.css">
<div id="post" style="--w:${L.w}px;--h:${L.h}px">
  <div class="abs photo" style="top:${top}px;height:${height}px;-webkit-mask-image:${fade};mask-image:${fade}">
    <img id="photo" src="${esc(p.file)}" data-zoom="${p.zoom}" data-x="${p.x}" data-y="${p.y}">
    <div class="glow" style="background:radial-gradient(ellipse ${g.w * 100}% ${g.h * 100}% at ${g.x * 100}% ${g.y * 100}%,#08607F 0%,#07506F 50%,transparent 100%)"></div>
  </div>
  <div class="abs shade" style="background:
    linear-gradient(180deg,rgba(6,13,29,.78) 0,rgba(6,13,29,0) 270px),
    linear-gradient(0deg,rgba(2,4,10,.92) 0,rgba(2,4,10,.55) 24%,rgba(2,4,10,0) 42%)"></div>
  <div class="abs check" style="left:64px;top:${L.brand}px">
    <div class="brand">${mark}<div><div class="name">AL-AZIZI</div><div class="lab">DENTAL LAB</div></div></div>${WAVE}
  </div>
  <div class="abs" style="left:64px;bottom:${L.text}px">
    <div class="headline" data-max="${L.headlineMax}" data-min="${HEADLINE_MIN}"><span class="l1 check">${esc(headline[0])}</span><span class="l2 check">${esc(headline[1])}</span></div>
    <div class="divider" style="margin:20px 0 22px"></div>
    <div class="sub"><span class="check">${esc(post.sub || COPY.sub)}</span></div>
  </div>
  ${L.end !== undefined ? `<div class="abs" style="left:64px;bottom:${L.end}px">
    <div class="cta-line" style="font-size:40px"><span class="check">${COPY.cta}</span></div>
    <div class="cta-number check" style="font-size:62px;width:max-content;margin:20px 0 34px">${wa.replace('<svg', '<svg width="58" height="58"')}<span>${COPY.phone}</span></div>
    <div class="footer">${place}</div></div>`
  : `<div class="abs footer" style="left:64px;bottom:${L.footer}px">${contact}${place}</div>${L.arrow ? ARROW : ''}`}
</div>`;
}
module.exports = { build, LAYOUTS };

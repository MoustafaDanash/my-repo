"""Build poster_v2_4x5.png and poster_v2_1x1.jpg from bridge-base.png.
Restoration pixels (teeth + gingiva) are locked: they are only cropped and resized."""
import os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)) + '/'
base = cv2.imread(D + 'bridge-base.png')
photo, H = base[:558].copy(), 558
W = photo.shape[1]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

# ---- restoration mask: warm pixels in the bridge area, solid, plus safety margin
box = (xx > 290) & (xx < 685) & (yy > 212) & (yy < 412)
warm = ((photo[..., 2].astype(int) - photo[..., 0]) > -8) & box
m = cv2.morphologyEx(warm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
m = cv2.drawContours(np.zeros_like(m), cnt, -1, 1, -1)
lock = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
free = np.clip(cv2.distanceTransform(1 - lock, cv2.DIST_L2, 5) / 12, 0, 1)  # 0 on restoration

# ---- dust: heal the visible speck on the background
img = photo.copy()
spot = np.zeros((H, W), np.uint8)
cv2.ellipse(spot, (585, 170), (9, 7), 20, 0, 360, 1, -1)
spot[lock > 0] = 0
src = np.roll(img, 26, axis=1)                       # matching texture from 26 px to the left
a = cv2.GaussianBlur(spot.astype(np.float32), (0, 0), 1.5)[..., None]
img = img * (1 - a) + (src.astype(np.float32) + cv2.GaussianBlur(img, (0, 0), 14).astype(np.float32)
                       - cv2.GaussianBlur(src, (0, 0), 14)) * a

# ---- shadow: move its soft tone 30% toward the unshadowed background
s = cv2.GaussianBlur(np.clip(1 - np.maximum(np.abs(xx - 488) / 235, 0) ** 4, 0, 1)
                     * ((yy > 392)).astype(np.float32), (0, 0), 14)
bgfit = (m == 0) & (((yy > 415) & ((xx < 270) | (xx > 720))) | ((yy > 330) & (xx < 285)))
A = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y], -1)
u, v = xx / W, yy / H
fw = np.maximum(1 - lock.astype(np.float32), 1e-4)
img = img.astype(np.float32)
low = np.stack([cv2.GaussianBlur(img[..., c] * fw, (0, 0), 12) / cv2.GaussianBlur(fw, (0, 0), 12) for c in range(3)], -1)
bg = np.stack([A(u, v) @ np.linalg.lstsq(A(u[bgfit], v[bgfit]), low[..., c][bgfit], rcond=None)[0] for c in range(3)], -1)
lift = .30 * np.maximum(bg - low, 0)      # 30% of the way to the unshadowed colour, grain kept
k = (s * free)[..., None]
img = img + lift * k
for x, y in ((345, 450), (440, 465), (520, 480), (620, 490)):
    z = np.s_[y - 12:y + 12, x - 12:x + 12]
    o, nw = photo[z].mean(), img[z].mean(); print('shadow', (x, y), 'before %.0f after %.0f bg %.0f' % (o, nw, bg[z].mean()))

def crop_photo(y0, h_out, w_out=1080):
    cw = 595; x0 = 487 - cw // 2; ch = round(cw * h_out / w_out)
    p = img[y0:y0 + ch, x0:x0 + cw].copy()
    Y, X = np.mgrid[0:ch, 0:cw]
    r = np.hypot((X - cw / 2) / (cw / 2), (Y - ch / 2) / (ch / 2))
    t = np.clip((r - .85) / .55, 0, 1); vig = 1 - .30 * t * t * (3 - 2 * t)
    f = free[y0:y0 + ch, x0:x0 + cw]
    p = p * (1 - (1 - vig) * f)[..., None]
    o = photo[y0:y0 + ch, x0:x0 + cw]; lk = lock[y0:y0 + ch, x0:x0 + cw] > 0
    p = np.clip(p + .5, 0, 255).astype(np.uint8); p[lk] = o[lk]
    print('restoration max change at native size:', int(np.abs(p[lk].astype(int) - o[lk]).max()),
          '| bridge width %.1f%%' % (100 * np.ptp(np.where(m.any(0))[0]) / cw))
    return Image.fromarray(cv2.cvtColor(cv2.resize(p, (w_out, h_out), interpolation=cv2.INTER_LANCZOS4), cv2.COLOR_BGR2RGB))

# ---- line art: fade the hatching inside the teeth, outlines untouched
art = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
big = cv2.resize(art, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
wall = (big > 135).astype(np.uint8)
inside = np.zeros_like(big)
for x, y in ((240, 850), (330, 850), (450, 850), (640, 850)):
    ff = np.zeros((big.shape[0] + 2, big.shape[1] + 2), np.uint8)
    cv2.floodFill(wall.copy(), ff, (x * 4, y * 4), 1, flags=4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    area = (ff == 255).sum() / 16; assert 3000 < area < 40000, area
    c, _ = cv2.findContours((ff[1:-1, 1:-1] == 255).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(inside, c, -1, 1, -1)
top = np.interp(np.arange(big.shape[1]) / 4,
    [205, 216, 240, 262, 285, 303, 311, 330, 380, 398, 406, 418, 440, 480, 550, 567, 580, 600, 690, 703, 712],
    [905, 908, 934, 933, 917, 900, 903, 927, 929, 917, 911, 916, 942, 945, 941, 924, 936, 940, 940, 925, 904])
band = (inside > 0) & (np.arange(big.shape[0])[:, None] / 4 > top[None])
fade = cv2.GaussianBlur(cv2.resize(np.where(band, .30, 1).astype(np.float32), art.shape[::-1], interpolation=cv2.INTER_AREA), (0, 0), .4)
art = np.clip(art * fade, 0, 255)
# symmetry axis: lift it off tooth 11 (bridging the lines it crossed), redraw on the 11/21 midline
MID = 567.5                                          # x of the 11/21 contact
for i, x in enumerate(range(485, 491)):
    art[664:1032, x] = art[664:1032, 484] * (1 - (i + 1) / 7) + art[664:1032, 491] * (i + 1) / 7
art[680:704, 400:576] = 0; art[988:1012, 400:576] = 0   # width brackets (before the axis is drawn)
for y in range(666, 1027):
    if (y - 666) % 12.85 < 7.8: art[y, 567:569] = np.maximum(art[y, 567:569], 97)
art[774:970, 736:752] = 0                            # unlabelled vertical ruler
art = art.astype(np.uint8)

SS = 3
F = lambda px, w='Regular': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf', px * SS)

def panel(im, y0, Y0, s, foot, logo_h):
    """y0 panel top, Y0 poster y of art row 665, s art scale, foot = footer rule y"""
    cw, H_ = im.size
    a = art[662:1030, 175:755]
    a = Image.fromarray(a).resize((round(580 * s), round(368 * s)), Image.LANCZOS)
    X = lambda x: 540 + (x - 464) * s
    Y = lambda y: Y0 + (y - 665) * s
    im.paste(a.convert('RGB'), (round(X(175)), round(Y(662))))
    ov = Image.new('L', (cw * SS, (H_ - y0) * SS), 0); d = ImageDraw.Draw(ov)
    P = lambda x, y: (x * SS, (y - y0) * SS)
    def text(x, y, t, px, al='l', w='Regular', tr=.05, c=255):
        f = F(px, w); wd = sum(f.getlength(ch) + tr * px * SS for ch in t) - tr * px * SS
        q = x * SS - (wd if al == 'r' else wd / 2 if al == 'm' else 0)
        for ch in t: d.text((q, (y - y0) * SS), ch, font=f, fill=c, anchor='ls'); q += f.getlength(ch) + tr * px * SS
    def lead(pts, dot=True):
        d.line([P(*p) for p in pts], fill=235, width=round(1.5 * SS), joint='curve')
        if dot:
            x, y = P(*pts[0]); r = 4 * SS; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    L, R, T = 40, 1040, 22
    ax, ay = X(MID + .5), Y(666); ry = ay - 22
    lead([(ax, ay), (ax + 34, ry), (R, ry)]); text(R, ry - 12, 'PROPORTIONAL SYMMETRY', T, 'r')
    zx, zy = X(183), Y(764); ry = zy - 34
    lead([(zx, zy), (zx - 24, ry), (L, ry)])
    text(L, ry - 39, 'GINGIVAL', T); text(L, ry - 12, 'ZENITH LINE', T)
    ix, iy = X(722), Y(980); ry = Y(1000)
    lead([(ix, iy), (ix + 18, ry), (R, ry)])
    text(R, ry + 29, 'INCISAL PLANE', T, 'r'); text(R, ry + 56, '& ALIGNMENT', T, 'r')
    cx, cy = X(305), Y(868)            # contact point; exits through the open embrasure
    lead([(cx, cy), (cx, ry), (L, ry)])
    text(L, ry + 29, 'INTERPROXIMAL', T); text(L, ry + 56, 'CONTACTS', T)
    for x, t in ((256, '13'), (354, '12'), (487.5, '11'), (640, '21')):
        text(X(x), Y(1025) + 30, t, 25, 'm', 'Medium')
    d.line([P(L, foot), P(R, foot)], fill=95, width=SS)
    text(L, foot + 32, 'FDI: 13 · 12 · 11 · 21', 17, tr=.08, c=190)
    text(L, foot + 66, 'Al-Azizi Dental Lab · Damanhour     WhatsApp +20 120 360 5552', 21, w='Medium', tr=.01)
    ov = ov.resize((cw, H_ - y0), Image.LANCZOS)
    im.paste(Image.new('RGB', ov.size, 'white'), (0, y0), ov)
    lg = np.array(Image.open(D + 'alazizi-logo-mark.png').convert('RGBA')).astype(np.float32)
    lg[..., 3] = np.clip((lg[..., 3] - 60) / 195, 0, 1) * 255   # drop ghost specks around the mark
    keep = cv2.connectedComponentsWithStats((lg[..., 3] > 0).astype(np.uint8))
    for i in range(1, keep[0]):
        if keep[2][i, 4] < 400: lg[keep[1] == i, 3] = 0
    r, c = np.where(lg[..., 3] > 0); lg = lg[r.min():r.max() + 1, c.min():c.max() + 1]
    lg = Image.fromarray(lg.astype(np.uint8)); lg = lg.resize((round(lg.width * logo_h / lg.height), logo_h), Image.LANCZOS)
    im.paste(lg, (R - lg.width, foot + 14), lg)

p = Image.new('RGB', (1080, 1350)); p.paste(crop_photo(150, 675), (0, 0))
panel(p, 675, 768, 1.13, 1236, 84); p.save(D + 'poster_v2_4x5.png')
q = Image.new('RGB', (1080, 1080)); q.paste(crop_photo(186, 485), (0, 0))
panel(q, 485, 562, .97, 972, 72); q.save(D + 'poster_v2_1x1.jpg', quality=95, subsampling=0)

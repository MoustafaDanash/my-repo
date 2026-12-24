# Al-Azizi Dental Lab: brand templates

Dark premium identity for Facebook, Instagram and TikTok. **Status: preview, waiting for Mostafa's approval.** Do not use on real posts yet.

## Make a post

1. Once per computer: install Node.js, then run `npm install` and `npx playwright install chromium` in this folder.
2. Put the photo in `assets/photos/`.
3. Copy a file from `posts/`, rename it, and change the photo and headline:

```json
{
  "template": "photo-post",
  "photo": { "file": "assets/photos/finished-bridge.jpg", "x": 0.52, "y": 0.5, "zoom": 1 },
  "glow":  { "x": 0.5, "y": 0.57, "w": 0.55, "h": 0.42 },
  "headline": ["Cream first line.", "Gold second line."]
}
```

4. Run `node render.js posts/my-post.json`. The JPG lands in `previews/`, always under 800 KB.
   For approved posts use `node render.js posts/my-post.json --out export --final`; `--final` refuses to export without the real logo.

| Setting | Meaning |
|---|---|
| `template` | `photo-post`, `carousel-cover`, `end-card-4x5`, `end-card-9x16` |
| `photo.x`, `photo.y` | Which part of the photo shows: 0 = left/top, 1 = right/bottom |
| `photo.zoom` | 1 = fill the frame, 1.2 = closer |
| `glow.x`, `glow.y` | Centre of the work inside the photo area, 0 to 1. `w`, `h` = glow size |
| `headline` | Exactly two lines. Leave it out to use the main slogan |
| `sub` | Optional. Default "Digital precision. Human finish." |

The number, place, CTA and default slogan are in `COPY` at the top of `template.js`.

**Photo choice:** at least 1080 px wide, work in the middle, some empty space at top left for the logo. The renderer warns if it has to enlarge a photo more than 2x. Check for patient names first.

## Logo

Save the original mark (no name, transparent background, original colours) as `assets/logo/al-azizi-mark.svg` or `.png`. All templates pick it up. A PNG without transparency is rejected. Never recolour or redraw it.

## Colours

| Use | Hex |
|---|---|
| Background gradient, top to bottom | `#0B1833` → `#060D1D` → `#02040A` |
| Cyan signature: wave, divider, carousel arrow | `#00AAE0` |
| Cyan glow behind the work | `#08607F` → `#07506F` → transparent |
| Headline line 1, AL-AZIZI | `#F5EDDD` |
| Headline line 2, DENTAL LAB, pin icon | `#CDA54E` |
| Sub-line, footer, CTA text | `#E9EDF3` |
| CTA number, WhatsApp icon | `#FFFFFF` |

The glow uses "lighten" blending: it brightens the dark background and leaves lighter tooth shades close to the original photo.

## Fonts

Both are open source (SIL OFL) and included in `assets/fonts/`.

- Headline: **Noto Serif Display** Medium 500, line height 1.05
- Everything else: **Figtree** 400 / 500 / 600

| Text | Size |
|---|---|
| Headline, maximum | photo post and 4:5 end card 98, cover 114, 9:16 end card 92 px |
| Headline, minimum | 76 px (it shrinks to fit, then stops with an error) |
| Sub-line / footer | 36 / 30 px |
| AL-AZIZI / DENTAL LAB | 34 px spaced 0.28em / 20 px spaced 0.2em |
| CTA line / number | 40 / 62 px |

## Spacing

| | 4:5 (1080x1350) | 9:16 (1080x1920) |
|---|---|---|
| Side margins | 64 px | 64 px left, 120 px right (app buttons) |
| Text area, top to bottom | 56 to 1294 px | 384 to 1440 px (clear of top 20% and bottom 25%) |
| Photo area | 0 to 930 px (end card 0 to 830) | 400 to 1040 px |

- Logo mark 112 px tall, 22 px gap to the name, wave 352 px wide and 16 px below.
- Divider 96x4 px, 20 px below the headline, 22 px above the sub-line.
- The photo starts fading at 75% of its area: keep the work above that line. No text boxes over the work.

The renderer stops with an error if the logo block or any text leaves the text area. App layouts change, so check a 9:16 card in the TikTok and Instagram preview before posting.

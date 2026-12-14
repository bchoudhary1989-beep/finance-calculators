#!/usr/bin/env python3
"""Makes the site icons and the social sharing image in icons/. Needs Pillow (pip install pillow).
Run once, or again if you change the colours or name:  python3 tools/make_icons.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons")
GREEN, WHITE, ACCENT = (15, 110, 86), (255, 255, 255), (217, 119, 6)
FONT_CANDIDATES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
                   "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
os.makedirs(OUT, exist_ok=True)


def font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def rupee(draw, cx, cy, size):
    f = font(size)
    draw.text((cx, cy), "\u20b9", font=f, fill=WHITE, anchor="mm")


def icon(px, radius_ratio, glyph_ratio, name):
    s = px * 4  # draw large, then shrink for smooth edges
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if radius_ratio is None:
        d.rectangle([0, 0, s, s], fill=GREEN)
    else:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * radius_ratio), fill=GREEN)
    rupee(d, s / 2, s / 2, int(s * glyph_ratio))
    img.resize((px, px), Image.LANCZOS).save(os.path.join(OUT, name))


icon(192, .22, .68, "icon-192.png")
icon(512, .22, .68, "icon-512.png")
icon(512, None, .48, "maskable-512.png")   # full bleed, glyph inside the 80% safe zone
icon(180, None, .62, "apple-touch-icon.png")
icon(48, .22, .72, "icon-48.png")    # Google Search shows favicons from multiples of 48 px
icon(96, .22, .72, "icon-96.png")

# favicon.ico at the site root (16, 32 and 48 px), which browsers and search engines ask for first
_big = Image.open(os.path.join(OUT, "icon-96.png"))
_big.save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])

# Social sharing image, 1200 x 630
og = Image.new("RGB", (1200, 630), GREEN)
d = ImageDraw.Draw(og)
d.rounded_rectangle([80, 175, 280, 375], radius=44, fill=WHITE)
d.text((180, 275), "\u20b9", font=font(150), fill=GREEN, anchor="mm")
d.text((330, 230), "NiveshCalc", font=font(84), fill=WHITE, anchor="lm")
d.text((332, 320), "Free Indian finance and trading calculators", font=font(42), fill=(220, 240, 234), anchor="lm")
d.rectangle([80, 470, 1120, 478], fill=ACCENT)
d.text((80, 530), "SIP  \u00b7  EMI  \u00b7  Tax  \u00b7  Capital gains  \u00b7  Options  \u00b7  Brokerage", font=font(36), fill=WHITE, anchor="lm")
og.save(os.path.join(OUT, "og-image.png"), optimize=True)

with open(os.path.join(OUT, "favicon.svg"), "w", encoding="utf-8") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0f6e56"/>'
            '<text x="16" y="23" font-size="20" text-anchor="middle" fill="#fff" font-family="Arial,sans-serif">&#8377;</text></svg>\n')
print("Icons written to", OUT)

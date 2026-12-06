#!/usr/bin/env python3
"""Draw the Cutest Puppy — Variant A: puppy hugging a tiny duckling.

Draws one 1024x1024 PNG entirely with code (PIL shapes, no photos, no
network) and writes it to /output/entry.png first, then (best effort) a
copy next to this script. Fully deterministic: fixed seed, no timestamps.
"""
import math
import os
import random
import shutil

from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
SS = 2  # supersampling factor for smooth edges
SW, SH = W * SS, H * SS
RNG = random.Random(20261206)

# ---------------------------------------------------------------- palette
CREAM = (255, 233, 210)
PEACH = (255, 214, 196)
PINK_SOFT = (255, 226, 214)
FUR = (247, 220, 176)
FUR_DARK = (233, 190, 126)
FUR_SHADE = (214, 164, 94)
EAR = (169, 116, 63)
EAR_INNER = (201, 143, 90)
BELLY = (255, 244, 224)
NOSE_C = (74, 46, 34)
EYE_C = (46, 31, 22)
TONGUE = (242, 139, 168)
TONGUE_DARK = (224, 110, 142)
BLUSH = (255, 150, 170)
DUCK = (255, 217, 77)
DUCK_SHADE = (240, 190, 50)
BEAK = (255, 159, 28)
GRASS = (168, 216, 160)
GRASS_DARK = (140, 198, 132)
WHITE = (255, 255, 255)


def S(v):
    return v * SS


def box(x0, y0, x1, y1):
    return (x0 * SS, y0 * SS, x1 * SS, y1 * SS)


def pt(x, y):
    return (x * SS, y * SS)


def pts(poly):
    return [(x * SS, y * SS) for x, y in poly]


# ---------------------------------------------------------------- helpers
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, mid, bottom):
    d = ImageDraw.Draw(img)
    for y in range(SH):
        t = y / SH
        if t < 0.55:
            c = lerp(top, mid, t / 0.55)
        else:
            c = lerp(mid, bottom, (t - 0.55) / 0.45)
        d.line([(0, y), (SW, y)], fill=c)


def blob(layer, cx, cy, rx, ry, fill):
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)


def rotated_ellipse(base, cx, cy, w, h, angle, fill, outline=None, width=1):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
               fill=fill, outline=outline, width=width * SS)
    layer = layer.rotate(angle, center=pt(cx, cy), resample=Image.BICUBIC)
    base.alpha_composite(layer)


def heart(d, cx, cy, s, fill):
    """Small heart centred at (cx, cy), size s (1024-space)."""
    d.ellipse(box(cx - s * 0.55, cy - s * 0.45, cx - s * 0.05, cy + s * 0.15), fill=fill)
    d.ellipse(box(cx + s * 0.05, cy - s * 0.45, cx + s * 0.55, cy + s * 0.15), fill=fill)
    d.polygon(pts([(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
                   (cx, cy + s * 0.75)]), fill=fill)


def sparkle(d, cx, cy, s, fill):
    d.polygon(pts([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
                   (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
                   (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
                   (cx - s * 0.28, cy - s * 0.28)]), fill=fill)


def daisy(d, cx, cy, r):
    for k in range(8):
        a = math.pi * 2 * k / 8
        px, py = cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62
        d.ellipse(box(px - r * 0.34, py - r * 0.34, px + r * 0.34, py + r * 0.34),
                  fill=WHITE + (255,))
    d.ellipse(box(cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34),
              fill=(255, 205, 60, 255))


def eye(d, cx, cy, r):
    """Big round glossy puppy eye."""
    # soft cream ring
    d.ellipse(box(cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6),
              fill=(255, 250, 240, 255))
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=EYE_C + (255,))
    # warm iris ring
    d.ellipse(box(cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82),
              outline=(122, 82, 40, 255), width=3 * SS)
    d.ellipse(box(cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55),
              fill=(20, 12, 8, 255))
    # highlights
    d.ellipse(box(cx - r * 0.55, cy - r * 0.62, cx - r * 0.05, cy - r * 0.12),
              fill=WHITE + (255,))
    d.ellipse(box(cx + r * 0.25, cy + r * 0.35, cx + r * 0.55, cy + r * 0.65),
              fill=(255, 255, 255, 220))


def draw_background(img):
    vgrad(img, CREAM, PEACH, PINK_SOFT)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for i in range(14, 0, -1):
        r = 60 + i * 26
        a = 10 + (14 - i) * 2
        blob(glow, 185, 165, r, r, (255, 240, 180, a))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img, "RGBA")
    # soft clouds
    for cx, cy, s in [(830, 120, 1.0), (150, 300, 0.8), (880, 330, 0.7)]:
        for dx, dy, r in [(-52, 8, 42), (0, -12, 52), (52, 8, 42), (0, 14, 46)]:
            blob(img, cx + dx * s, cy + dy * s, r * s, r * 0.72 * s,
                 (255, 255, 255, 110))
    # bokeh dots
    for _ in range(26):
        x = RNG.uniform(30, 994)
        y = RNG.uniform(30, 700)
        r = RNG.uniform(7, 34)
        c = RNG.choice([(255, 255, 255), (255, 190, 200), (255, 230, 150),
                        (255, 205, 170)])
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=c + (RNG.randint(16, 46),))
    # floating hearts
    for cx, cy, s, a in [(90, 120, 26, 200), (930, 210, 20, 170), (120, 560, 18, 150),
                         (905, 560, 24, 180), (70, 760, 16, 140), (950, 760, 18, 150),
                         (250, 90, 15, 130), (760, 70, 17, 140)]:
        heart(d, cx, cy, s, (255, 120, 150, a))
    for cx, cy, s in [(330, 120, 10), (700, 180, 9), (180, 420, 8), (860, 450, 9),
                      (60, 330, 7), (965, 330, 8)]:
        sparkle(d, cx, cy, s, (255, 255, 255, 210))


def draw_ground(img):
    d = ImageDraw.Draw(img, "RGBA")
    # rolling green hill
    d.ellipse(box(-160, 800, 1184, 1120), fill=GRASS + (255,))
    d.ellipse(box(-260, 880, 1284, 1180), fill=GRASS_DARK + (255,))
    # soft shadow under puppy
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    blob(sh, 512, 950, 300, 42, (90, 60, 40, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(8 * SS))
    img.alpha_composite(sh)
    # grass blades
    for _ in range(90):
        x = RNG.uniform(10, 1014)
        y = RNG.uniform(880, 1010)
        h = RNG.uniform(18, 52)
        lean = RNG.uniform(-16, 16)
        w = RNG.uniform(4, 8)
        d.polygon(pts([(x - w, y), (x + lean, y - h), (x + w, y)]),
                  fill=RNG.choice([GRASS_DARK, (120, 185, 110)]) + (255,))
    # daisies and tiny flowers
    for cx, cy, r in [(120, 935, 26), (905, 950, 28), (185, 975, 20), (840, 985, 22),
                      (60, 985, 18), (965, 905, 18)]:
        daisy(d, cx, cy, r)
    for cx, cy, r, c in [(250, 960, 12, (255, 150, 180)), (760, 960, 12, (255, 150, 180)),
                         (320, 990, 10, (255, 200, 120)), (700, 995, 10, (255, 200, 120))]:
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=c + (255,))
        d.ellipse(box(cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35),
                  fill=(255, 220, 80, 255))


def draw_duckling(d, cx, cy):
    """Tiny yellow duckling nestled in the puppy's paws (centre cx, cy)."""
    # body
    d.ellipse(box(cx - 78, cy - 18, cx + 78, cy + 108), fill=DUCK + (255,))
    d.ellipse(box(cx - 78, cy + 55, cx + 78, cy + 108), fill=DUCK_SHADE + (90,))
    # wing
    d.ellipse(box(cx - 82, cy + 8, cx - 18, cy + 78), fill=DUCK_SHADE + (255,))
    d.ellipse(box(cx - 70, cy + 18, cx - 30, cy + 66), fill=DUCK + (255,))
    # head
    d.ellipse(box(cx - 62, cy - 92, cx + 62, cy + 32), fill=DUCK + (255,))
    # head fluff
    for dx, dy, ln in [(-14, -92, 22), (0, -96, 26), (14, -92, 22)]:
        d.line([pt(cx + dx, cy + dy), pt(cx + dx * 1.4, cy + dy - ln)],
               fill=DUCK_SHADE + (255,), width=5 * SS)
    # closed happy eyes (curved arcs)
    d.arc(box(cx - 44, cy - 52, cx - 12, cy - 20), start=200, end=340,
          fill=(90, 60, 20, 255), width=5 * SS)
    d.arc(box(cx + 12, cy - 52, cx + 44, cy - 20), start=200, end=340,
          fill=(90, 60, 20, 255), width=5 * SS)
    # beak
    d.polygon(pts([(cx - 26, cy - 28), (cx + 26, cy - 28), (cx, cy - 2)]),
              fill=BEAK + (255,))
    d.polygon(pts([(cx - 14, cy - 26), (cx + 14, cy - 26), (cx, cy - 8)]),
              fill=(255, 190, 90, 255))
    # blush
    d.ellipse(box(cx - 56, cy - 34, cx - 28, cy - 14), fill=(255, 140, 130, 170))
    d.ellipse(box(cx + 28, cy - 34, cx + 56, cy - 14), fill=(255, 140, 130, 170))
    # tiny feet peeking out
    for fx in (-34, 34):
        d.ellipse(box(cx + fx - 16, cy + 96, cx + fx + 16, cy + 112),
                  fill=BEAK + (255,))


def draw_puppy(img):
    d = ImageDraw.Draw(img, "RGBA")
    # tail peeking out on the left, tucked against the body
    tail = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tail)
    td.ellipse(box(296, 700, 368, 806), fill=FUR_DARK + (255,))
    td.ellipse(box(312, 676, 366, 742), fill=FUR + (255,))
    img.alpha_composite(tail)

    # body
    d.ellipse(box(322, 600, 702, 955), fill=FUR + (255,))
    d.ellipse(box(398, 690, 626, 950), fill=BELLY + (255,))
    # back paws
    for px in (352, 612):
        d.ellipse(box(px, 868, px + 92, 940), fill=FUR + (255,))
        for k in range(2):
            tx = px + 32 + k * 30
            d.line([pt(tx, 880), pt(tx, 912)], fill=FUR_SHADE + (255,), width=4 * SS)
    # arms reaching down to hug
    rotated_ellipse(img, 392, 700, 78, 190, 28, FUR + (255,))
    rotated_ellipse(img, 632, 700, 78, 190, -28, FUR + (255,))

    # ---- head ----
    # floppy ears (behind head)
    rotated_ellipse(img, 296, 372, 150, 330, 24, EAR + (255,))
    rotated_ellipse(img, 728, 372, 150, 330, -24, EAR + (255,))
    rotated_ellipse(img, 306, 388, 96, 250, 24, EAR_INNER + (255,))
    rotated_ellipse(img, 718, 388, 96, 250, -24, EAR_INNER + (255,))
    # ear fur strokes
    for _ in range(26):
        ex = RNG.uniform(240, 330)
        ey = RNG.uniform(280, 520)
        d.line([pt(ex, ey), pt(ex + RNG.uniform(-8, 8), ey + RNG.uniform(14, 26))],
               fill=(140, 92, 48, 160), width=3 * SS)
        ex = RNG.uniform(694, 784)
        ey = RNG.uniform(280, 520)
        d.line([pt(ex, ey), pt(ex + RNG.uniform(-8, 8), ey + RNG.uniform(14, 26))],
               fill=(140, 92, 48, 160), width=3 * SS)

    # head base
    d.ellipse(box(282, 208, 742, 648), fill=FUR + (255,))
    # cheek fluff
    for cx, cy, r in [(310, 560, 34), (350, 600, 30), (674, 600, 30), (714, 560, 34),
                      (300, 500, 26), (724, 500, 26)]:
        d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=FUR + (255,))
    # forehead patch (tan, over left eye)
    d.ellipse(box(330, 232, 520, 360), fill=FUR_DARK + (255,))
    d.ellipse(box(352, 258, 500, 348), fill=FUR_DARK + (255,))
    # head top tuft
    d.polygon(pts([(492, 214), (512, 168), (530, 212)]), fill=FUR_DARK + (255,))
    d.polygon(pts([(516, 210), (540, 172), (552, 214)]), fill=FUR + (255,))

    # ---- face ----
    # eyes
    eye(d, 402, 428, 54)
    eye(d, 622, 428, 54)
    # eyelashes
    for ex, sgn in [(402, -1), (622, 1)]:
        for k, (dx, dy) in enumerate([(-38, -34), (-8, -48), (26, -40)]):
            d.line([pt(ex + dx, 428 + dy), pt(ex + dx + sgn * 14, 428 + dy - 18)],
                   fill=(70, 45, 25, 255), width=4 * SS)
    # eyebrows
    d.arc(box(348, 330, 456, 396), start=200, end=340, fill=(150, 100, 50, 255),
          width=6 * SS)
    d.arc(box(568, 330, 676, 396), start=200, end=340, fill=(150, 100, 50, 255),
          width=6 * SS)
    # blush
    d.ellipse(box(318, 500, 378, 536), fill=BLUSH + (150,))
    d.ellipse(box(646, 500, 706, 536), fill=BLUSH + (150,))

    # muzzle
    d.ellipse(box(408, 508, 512, 600), fill=BELLY + (255,))
    d.ellipse(box(512, 508, 616, 600), fill=BELLY + (255,))
    d.ellipse(box(452, 560, 572, 622), fill=BELLY + (255,))
    # nose
    d.polygon(pts([(478, 512), (546, 512), (534, 548), (512, 560), (490, 548)]),
              fill=NOSE_C + (255,))
    d.ellipse(box(488, 514, 510, 530), fill=(255, 255, 255, 200))
    # philtrum + smile
    d.line([pt(512, 560), pt(512, 584)], fill=NOSE_C + (255,), width=4 * SS)
    d.arc(box(452, 556, 512, 616), start=10, end=170, fill=NOSE_C + (255,),
          width=4 * SS)
    d.arc(box(512, 556, 572, 616), start=10, end=170, fill=NOSE_C + (255,),
          width=4 * SS)
    # tongue peeking out
    d.rounded_rectangle(box(486, 586, 538, 652), radius=22 * SS,
                        fill=TONGUE + (255,))
    d.line([pt(512, 600), pt(512, 644)], fill=TONGUE_DARK + (255,), width=4 * SS)
    # whiskers
    for wy, sgn in [(540, -1), (556, -1), (572, -1), (540, 1), (556, 1), (572, 1)]:
        x0 = 420 if sgn < 0 else 604
        d.line([pt(x0, wy), pt(x0 + sgn * 62, wy - 8)], fill=(120, 85, 55, 170),
               width=3 * SS)
    # fur texture strokes on head
    for _ in range(60):
        a = RNG.uniform(0, math.pi * 2)
        rr = RNG.uniform(180, 215)
        cx = 512 + math.cos(a) * rr * 1.05
        cy = 428 + math.sin(a) * rr * 0.95
        if cy < 240 or cy > 620:
            continue
        if cy > 520 and abs(cx - 512) < 150:
            continue  # keep the muzzle area clean
        d.line([pt(cx, cy), pt(cx + RNG.uniform(-6, 6), cy + RNG.uniform(8, 16))],
               fill=FUR_SHADE + (110,), width=3 * SS)

    # ---- the hug: duckling held in front, paws at its sides ----
    draw_duckling(d, 512, 776)
    # front paws wrapped around the duckling's sides
    d.ellipse(box(378, 824, 486, 912), fill=FUR + (255,))
    d.ellipse(box(538, 824, 646, 912), fill=FUR + (255,))
    # paw pads
    d.ellipse(box(414, 872, 456, 904), fill=(255, 170, 180, 255))
    d.ellipse(box(568, 872, 610, 904), fill=(255, 170, 180, 255))
    # toe lines
    for tx in (414, 438, 462):
        d.line([pt(tx, 836), pt(tx, 866)], fill=FUR_SHADE + (255,), width=4 * SS)
    for tx in (562, 586, 610):
        d.line([pt(tx, 836), pt(tx, 866)], fill=FUR_SHADE + (255,), width=4 * SS)
    # tiny hearts above the hug
    heart(d, 512, 168, 22, (255, 110, 145, 235))
    heart(d, 452, 138, 14, (255, 150, 175, 210))
    heart(d, 574, 140, 13, (255, 150, 175, 210))


def build():
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    draw_background(img)
    draw_ground(img)
    draw_puppy(img)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile("/output/entry.png", os.path.join(here, "entry.png"))
    except Exception:
        pass


if __name__ == "__main__":
    build()

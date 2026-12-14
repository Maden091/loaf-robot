#!/usr/bin/env python3
"""Draw a flour-dusted kitchen robot hoisting its first sourdough.

Everything is code-drawn with Pillow at double size, then
downscaled so edges stay soft. The scene is kept deliberately
simple: a warm wall, one window, a shelf of jars, and the
robot front and centre. The joke lives in two places, the
proud squinting eye and a loaf that leans far enough to look
like it is considering escape, while flour on the apron, the
face, and the floor tells how the bake went.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersampling factor, removed again at the end
W, H = 1280 * S, 960 * S

WALL = (246, 231, 205)
WALL_SHADE = (238, 216, 184)
FLOOR = (196, 138, 96)
TABLE = (150, 96, 62)
TABLE_EDGE = (122, 74, 46)
ENAMEL = (240, 244, 238)
ENAMEL_SHADE = (203, 216, 205)
MINT = (111, 168, 152)
MINT_DARK = (74, 122, 108)
APRON = (232, 222, 200)
APRON_TRIM = (196, 84, 66)
CRUST = (196, 124, 58)
CRUST_DARK = (158, 92, 40)
CRUMB = (244, 214, 160)
FLOUR = (252, 250, 244)
INK = (58, 48, 44)
AMBER = (255, 176, 66)
CHEEK = (240, 150, 128)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def draw_kitchen(d):
    d.rectangle(box(0, 0, 1280, 960), fill=WALL)
    d.rectangle(box(0, 700, 1280, 960), fill=FLOOR)
    for x in range(0, 1280, 160):
        d.line([x * S, 700 * S, (x - 60) * S, 960 * S], fill=(178, 120, 80), width=3 * S)
    # Window with morning light, left of the robot.
    d.rounded_rectangle(box(90, 90, 370, 430), radius=18 * S, fill=(255, 240, 196), outline=(176, 128, 84), width=10 * S)
    d.line([230 * S, 90 * S, 230 * S, 430 * S], fill=(176, 128, 84), width=8 * S)
    d.line([90 * S, 260 * S, 370 * S, 260 * S], fill=(176, 128, 84), width=8 * S)
    d.ellipse(box(130, 130, 210, 210), fill=(255, 205, 92))
    # Shelf with jars on the right, kept quiet and small.
    d.rectangle(box(880, 300, 1210, 318), fill=TABLE)
    for i, (jx, tone) in enumerate([(910, (214, 164, 96)), (990, (168, 190, 160)), (1070, (222, 178, 140))]):
        d.rounded_rectangle(box(jx, 228 - i * 6, jx + 58, 300), radius=10 * S, fill=tone, outline=(150, 112, 76), width=3 * S)
        d.rectangle(box(jx + 6, 214 - i * 6, jx + 52, 232 - i * 6), fill=(150, 112, 76))
    # Hanging pan, far right.
    d.line([1150 * S, 90 * S, 1150 * S, 150 * S], fill=INK, width=5 * S)
    d.ellipse(box(1095, 150, 1205, 235), fill=(96, 104, 110), outline=INK, width=3 * S)
    d.ellipse(box(1115, 165, 1185, 220), fill=(128, 138, 146))


def draw_table(d):
    d.rectangle(box(180, 760, 1100, 800), fill=TABLE)
    d.rectangle(box(180, 800, 1100, 824), fill=TABLE_EDGE)
    d.rectangle(box(240, 824, 282, 960), fill=TABLE_EDGE)
    d.rectangle(box(998, 824, 1040, 960), fill=TABLE_EDGE)


def flour_patches(d, cx, cy, spread, count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        x = cx + rng.uniform(-spread, spread)
        y = cy + rng.uniform(-spread * 0.7, spread * 0.7)
        r = rng.uniform(6, 26)
        d.ellipse(box(x - r, y - r * 0.55, x + r, y + r * 0.55), fill=FLOUR)


def draw_robot(d):
    # Legs and feet behind the table line.
    d.rounded_rectangle(box(560, 690, 610, 800), radius=16 * S, fill=MINT_DARK)
    d.rounded_rectangle(box(672, 690, 722, 800), radius=16 * S, fill=MINT_DARK)
    d.rounded_rectangle(box(536, 788, 626, 824), radius=14 * S, fill=INK)
    d.rounded_rectangle(box(656, 788, 746, 824), radius=14 * S, fill=INK)
    # Body: a plump enamel barrel with a mint belly band.
    d.rounded_rectangle(box(492, 430, 790, 730), radius=90 * S, fill=ENAMEL, outline=ENAMEL_SHADE, width=4 * S)
    d.rounded_rectangle(box(492, 640, 790, 730), radius=60 * S, fill=MINT)
    # Apron with a red trim and a pocket.
    d.polygon([(560 * S, 470 * S), (722 * S, 470 * S), (748 * S, 700 * S), (534 * S, 700 * S)], fill=APRON)
    d.line([560 * S, 470 * S, 722 * S, 470 * S], fill=APRON_TRIM, width=10 * S)
    d.rounded_rectangle(box(606, 600, 682, 668), radius=10 * S, outline=APRON_TRIM, width=4 * S)
    # Head: rounded dome, ear caps, one antenna with a warm bulb.
    d.line([641 * S, 250 * S, 641 * S, 196 * S], fill=MINT_DARK, width=8 * S)
    d.ellipse(box(618, 160, 664, 206), fill=AMBER, outline=(214, 138, 40), width=3 * S)
    d.rounded_rectangle(box(492, 240, 790, 470), radius=100 * S, fill=ENAMEL, outline=ENAMEL_SHADE, width=4 * S)
    d.ellipse(box(462, 330, 512, 400), fill=MINT, outline=MINT_DARK, width=3 * S)
    d.ellipse(box(770, 330, 820, 400), fill=MINT, outline=MINT_DARK, width=3 * S)
    # Face screen.
    d.rounded_rectangle(box(536, 286, 746, 438), radius=64 * S, fill=(46, 54, 58))
    # Left eye: a happy closed arc. Right eye: glowing, squinting.
    d.arc(box(566, 322, 626, 372), start=15, end=165, fill=(168, 230, 205), width=9 * S)
    for r, tone in [(46, (120, 84, 30)), (34, (196, 128, 40)), (24, AMBER)]:
        d.ellipse(box(682 - r, 348 - r, 682 + r, 348 + r), fill=tone)
    d.ellipse(box(668, 334, 696, 362), fill=(255, 226, 160))
    d.line([646 * S, 318 * S, 718 * S, 330 * S], fill=(46, 54, 58), width=16 * S)
    # Small proud mouth and cheeks.
    d.arc(box(614, 372, 672, 416), start=20, end=160, fill=(168, 230, 205), width=8 * S)
    d.ellipse(box(548, 384, 592, 410), fill=CHEEK)
    d.ellipse(box(696, 384, 740, 410), fill=CHEEK)
    # Arms raised high, holding the board from below.
    d.line([516 * S, 520 * S, 398 * S, 284 * S], fill=MINT_DARK, width=34 * S)
    d.line([766 * S, 520 * S, 884 * S, 284 * S], fill=MINT_DARK, width=34 * S)
    d.ellipse(box(362, 248, 434, 320), fill=ENAMEL, outline=ENAMEL_SHADE, width=3 * S)
    d.ellipse(box(848, 248, 920, 320), fill=ENAMEL, outline=ENAMEL_SHADE, width=3 * S)


def draw_loaf(d):
    # Board, tilted a touch under the loaf's lean.
    d.polygon([(330 * S, 268 * S), (952 * S, 234 * S), (966 * S, 264 * S), (344 * S, 300 * S)], fill=(172, 116, 72), outline=TABLE_EDGE)
    # The loaf itself: one side plump, the other slumped.
    loaf = []
    for deg in range(0, 361, 4):
        t = math.radians(deg)
        lean = 46 * math.sin(t) if math.sin(t) > 0 else 0
        x = 641 + 252 * math.cos(t) + lean * math.cos(t)
        y = 212 + 88 * math.sin(t) - (30 * math.sin(t) if math.cos(t) > 0 else 0)
        loaf.append((x * S, y * S))
    d.polygon(loaf, fill=CRUST, outline=CRUST_DARK)
    # Pale scored slashes across the crust.
    for i, x in enumerate([500, 600, 700]):
        y = 168 + i * 6
        d.arc(box(x - 58, y - 26, x + 58, y + 34), start=200, end=340, fill=CRUMB, width=13 * S)
    # Steam curls rising off the warm crust.
    for x in (520, 641, 762):
        pts = [(x + 16 * math.sin((y - 60) / 26), y) for y in range(112, 36, -6)]
        d.line([(px * S, py * S) for px, py in pts], fill=(255, 255, 255), width=7 * S)


def draw_flour_story(d):
    # A tipped flour sack on the table, spilling its evidence.
    d.polygon([(252 * S, 760 * S), (300 * S, 664 * S), (372 * S, 664 * S), (404 * S, 760 * S)], fill=(226, 208, 176), outline=(176, 150, 110))
    d.ellipse(box(300, 648, 376, 686), fill=FLOUR)
    flour_patches(d, 430, 770, 90, 16, seed=7)
    flour_patches(d, 641, 560, 86, 22, seed=11)   # apron
    flour_patches(d, 560, 452, 44, 8, seed=13)    # chin and collar
    flour_patches(d, 880, 770, 70, 10, seed=17)   # table right
    flour_patches(d, 641, 880, 240, 18, seed=19)  # floor


def render(path):
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")
    draw_kitchen(d)
    draw_robot(d)
    draw_loaf(d)
    draw_table(d)
    draw_flour_story(d)
    img = img.resize((W // S, H // S), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    img.save(path)
    return path


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "loaf-achieved.png")
    render(out)
    # Guard: refuse to call it done unless a real, readable
    # picture of the expected size actually landed on disk.
    with Image.open(out) as check:
        if check.size != (1280, 960):
            raise ValueError("rendered picture has the wrong size: %r" % (check.size,))
    print(out)


if __name__ == "__main__":
    main()

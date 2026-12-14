#!/usr/bin/env python3
"""Loaf achieved: a small robot presents its first sourdough.

The whole scene is painted with Pillow primitives on a canvas
twice the final size, then shrunk back down so every edge
lands soft. Composition stays uncluttered on purpose: warm
wall, morning window, a quiet shelf, and the baker centre
stage. Pride reads through one squinting amber eye; the
comedy reads through a loaf leaning like it has somewhere
better to be, plus flour everywhere flour should not be.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SCALE = 2
CANVAS_W, CANVAS_H = 1280 * SCALE, 960 * SCALE

PALETTE = {
    "wall": (246, 231, 205),
    "wall_shade": (238, 216, 184),
    "floor": (196, 138, 96),
    "floor_line": (178, 120, 80),
    "wood": (150, 96, 62),
    "wood_dark": (122, 74, 46),
    "board": (172, 116, 72),
    "enamel": (240, 244, 238),
    "enamel_edge": (203, 216, 205),
    "mint": (111, 168, 152),
    "mint_deep": (74, 122, 108),
    "apron": (232, 222, 200),
    "apron_red": (196, 84, 66),
    "crust": (196, 124, 58),
    "crust_edge": (158, 92, 40),
    "crumb": (244, 214, 160),
    "flour": (252, 250, 244),
    "ink": (58, 48, 44),
    "amber": (255, 176, 66),
    "amber_pale": (255, 226, 160),
    "cheek": (240, 150, 128),
    "screen": (46, 54, 58),
    "glow_green": (168, 230, 205),
    "window_glow": (255, 240, 196),
    "window_frame": (176, 128, 84),
    "sun": (255, 205, 92),
    "pan": (96, 104, 110),
    "pan_inner": (128, 138, 146),
    "sack": (226, 208, 176),
    "sack_edge": (176, 150, 110),
}


def rect(x0, y0, x1, y1):
    """Scale a bounding box from picture units to canvas units."""
    return [x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE]


def segment(x0, y0, x1, y1):
    return [x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE]


def paint_room(pen):
    pen.rectangle(rect(0, 0, 1280, 960), fill=PALETTE["wall"])
    pen.rectangle(rect(0, 700, 1280, 960), fill=PALETTE["floor"])
    for plank_x in range(0, 1280, 160):
        pen.line(segment(plank_x, 700, plank_x - 60, 960),
                 fill=PALETTE["floor_line"], width=3 * SCALE)
    # Morning window on the left, sun already up.
    pen.rounded_rectangle(rect(90, 90, 370, 430), radius=18 * SCALE,
                          fill=PALETTE["window_glow"],
                          outline=PALETTE["window_frame"], width=10 * SCALE)
    pen.line(segment(230, 90, 230, 430), fill=PALETTE["window_frame"], width=8 * SCALE)
    pen.line(segment(90, 260, 370, 260), fill=PALETTE["window_frame"], width=8 * SCALE)
    pen.ellipse(rect(130, 130, 210, 210), fill=PALETTE["sun"])
    # Shelf of jars on the right, deliberately understated.
    pen.rectangle(rect(880, 300, 1210, 318), fill=PALETTE["wood"])
    jars = [(910, (214, 164, 96)), (990, (168, 190, 160)), (1070, (222, 178, 140))]
    for index, (jar_x, tone) in enumerate(jars):
        lift = index * 6
        pen.rounded_rectangle(rect(jar_x, 228 - lift, jar_x + 58, 300),
                              radius=10 * SCALE, fill=tone,
                              outline=(150, 112, 76), width=3 * SCALE)
        pen.rectangle(rect(jar_x + 6, 214 - lift, jar_x + 52, 232 - lift),
                      fill=(150, 112, 76))
    # A pan hanging in the far corner.
    pen.line(segment(1150, 90, 1150, 150), fill=PALETTE["ink"], width=5 * SCALE)
    pen.ellipse(rect(1095, 150, 1205, 235), fill=PALETTE["pan"],
                outline=PALETTE["ink"], width=3 * SCALE)
    pen.ellipse(rect(1115, 165, 1185, 220), fill=PALETTE["pan_inner"])


def paint_table(pen):
    pen.rectangle(rect(180, 760, 1100, 800), fill=PALETTE["wood"])
    pen.rectangle(rect(180, 800, 1100, 824), fill=PALETTE["wood_dark"])
    pen.rectangle(rect(240, 824, 282, 960), fill=PALETTE["wood_dark"])
    pen.rectangle(rect(998, 824, 1040, 960), fill=PALETTE["wood_dark"])


def scatter_flour(pen, centre_x, centre_y, spread, blobs, seed):
    dice = random.Random(seed)
    for _ in range(blobs):
        blob_x = centre_x + dice.uniform(-spread, spread)
        blob_y = centre_y + dice.uniform(-spread * 0.7, spread * 0.7)
        radius = dice.uniform(6, 26)
        pen.ellipse(rect(blob_x - radius, blob_y - radius * 0.55,
                         blob_x + radius, blob_y + radius * 0.55),
                    fill=PALETTE["flour"])


def paint_baker(pen):
    # Stubby legs and shoes, half hidden by the table.
    for leg in ((560, 610), (672, 722)):
        pen.rounded_rectangle(rect(leg[0], 690, leg[1], 800),
                              radius=16 * SCALE, fill=PALETTE["mint_deep"])
    for shoe in ((536, 626), (656, 746)):
        pen.rounded_rectangle(rect(shoe[0], 788, shoe[1], 824),
                              radius=14 * SCALE, fill=PALETTE["ink"])
    # Plump enamel torso with a mint band at the hem.
    pen.rounded_rectangle(rect(492, 430, 790, 730), radius=90 * SCALE,
                          fill=PALETTE["enamel"],
                          outline=PALETTE["enamel_edge"], width=4 * SCALE)
    pen.rounded_rectangle(rect(492, 640, 790, 730), radius=60 * SCALE,
                          fill=PALETTE["mint"])
    # Apron: cream panel, red neckline, one honest pocket.
    apron_corners = [(560, 470), (722, 470), (748, 700), (534, 700)]
    pen.polygon([(x * SCALE, y * SCALE) for x, y in apron_corners],
                fill=PALETTE["apron"])
    pen.line(segment(560, 470, 722, 470), fill=PALETTE["apron_red"], width=10 * SCALE)
    pen.rounded_rectangle(rect(606, 600, 682, 668), radius=10 * SCALE,
                          outline=PALETTE["apron_red"], width=4 * SCALE)
    # Dome head, ear caps, antenna bulb glowing warm.
    pen.line(segment(641, 250, 641, 196), fill=PALETTE["mint_deep"], width=8 * SCALE)
    pen.ellipse(rect(618, 160, 664, 206), fill=PALETTE["amber"],
                outline=(214, 138, 40), width=3 * SCALE)
    pen.rounded_rectangle(rect(492, 240, 790, 470), radius=100 * SCALE,
                          fill=PALETTE["enamel"],
                          outline=PALETTE["enamel_edge"], width=4 * SCALE)
    for ear in ((462, 512), (770, 820)):
        pen.ellipse(rect(ear[0], 330, ear[1], 400), fill=PALETTE["mint"],
                    outline=PALETTE["mint_deep"], width=3 * SCALE)
    # Face screen and the expression that carries the picture:
    # one eye shut in a happy arc, the other amber and squinting.
    pen.rounded_rectangle(rect(536, 286, 746, 438), radius=64 * SCALE,
                          fill=PALETTE["screen"])
    pen.arc(rect(566, 322, 626, 372), start=15, end=165,
            fill=PALETTE["glow_green"], width=9 * SCALE)
    for radius, tone in ((46, (120, 84, 30)), (34, (196, 128, 40)), (24, PALETTE["amber"])):
        pen.ellipse(rect(682 - radius, 348 - radius, 682 + radius, 348 + radius),
                    fill=tone)
    pen.ellipse(rect(668, 334, 696, 362), fill=PALETTE["amber_pale"])
    pen.line(segment(646, 318, 718, 330), fill=PALETTE["screen"], width=16 * SCALE)
    pen.arc(rect(614, 372, 672, 416), start=20, end=160,
            fill=PALETTE["glow_green"], width=8 * SCALE)
    pen.ellipse(rect(548, 384, 592, 410), fill=PALETTE["cheek"])
    pen.ellipse(rect(696, 384, 740, 410), fill=PALETTE["cheek"])
    # Both arms up, palms under the board.
    pen.line(segment(516, 520, 398, 284), fill=PALETTE["mint_deep"], width=34 * SCALE)
    pen.line(segment(766, 520, 884, 284), fill=PALETTE["mint_deep"], width=34 * SCALE)
    for hand in ((362, 434), (848, 920)):
        pen.ellipse(rect(hand[0], 248, hand[1], 320), fill=PALETTE["enamel"],
                    outline=PALETTE["enamel_edge"], width=3 * SCALE)


def paint_loaf(pen):
    # Wooden board, tilted a degree or two under the weight.
    board = [(330, 268), (952, 234), (966, 264), (344, 300)]
    pen.polygon([(x * SCALE, y * SCALE) for x, y in board],
                fill=PALETTE["board"], outline=PALETTE["wood_dark"])
    # Loaf outline: plump on one side, slumped on the other,
    # with a lean baked into the upper half of the curve.
    outline = []
    for degrees in range(0, 361, 4):
        angle = math.radians(degrees)
        sine, cosine = math.sin(angle), math.cos(angle)
        lean = 46 * sine if sine > 0 else 0
        sag = 30 * sine if cosine > 0 else 0
        point_x = 641 + 252 * cosine + lean * cosine
        point_y = 212 + 88 * sine - sag
        outline.append((point_x * SCALE, point_y * SCALE))
    pen.polygon(outline, fill=PALETTE["crust"], outline=PALETTE["crust_edge"])
    # Three pale scores slashed across the crust.
    for index, slash_x in enumerate((500, 600, 700)):
        slash_y = 168 + index * 6
        pen.arc(rect(slash_x - 58, slash_y - 26, slash_x + 58, slash_y + 34),
                start=200, end=340, fill=PALETTE["crumb"], width=13 * SCALE)
    # Steam still curling off the warm top.
    for steam_x in (520, 641, 762):
        curl = [(steam_x + 16 * math.sin((y - 60) / 26), y)
                for y in range(112, 36, -6)]
        pen.line([(x * SCALE, y * SCALE) for x, y in curl],
                 fill=(255, 255, 255), width=7 * SCALE)


def paint_mess(pen):
    # The flour sack, tipped over and still confessing.
    sack = [(252, 760), (300, 664), (372, 664), (404, 760)]
    pen.polygon([(x * SCALE, y * SCALE) for x, y in sack],
                fill=PALETTE["sack"], outline=PALETTE["sack_edge"])
    pen.ellipse(rect(300, 648, 376, 686), fill=PALETTE["flour"])
    scatter_flour(pen, 430, 770, 90, 16, seed=7)
    scatter_flour(pen, 641, 560, 86, 22, seed=11)    # apron front
    scatter_flour(pen, 560, 452, 44, 8, seed=13)     # chin and collar
    scatter_flour(pen, 880, 770, 70, 10, seed=17)    # table, right side
    scatter_flour(pen, 641, 880, 240, 18, seed=19)   # floorboards


def compose(destination):
    picture = Image.new("RGB", (CANVAS_W, CANVAS_H), PALETTE["wall"])
    pen = ImageDraw.Draw(picture, "RGBA")
    paint_room(pen)
    paint_baker(pen)
    paint_loaf(pen)
    paint_table(pen)
    paint_mess(pen)
    picture = picture.resize((CANVAS_W // SCALE, CANVAS_H // SCALE),
                             Image.LANCZOS)
    picture = picture.filter(
        ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    picture.save(destination)
    return destination


def run():
    folder = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(folder, "loaf-achieved.png")
    compose(target)
    # Guard: only call it done once a readable picture of the
    # expected dimensions is confirmed on disk.
    with Image.open(target) as saved:
        if saved.size != (1280, 960):
            raise ValueError(
                "saved picture has wrong size: %r" % (saved.size,))
    print(target)


if __name__ == "__main__":
    run()

#!/usr/bin/env python3
"""Loaf achieved: a flour-dusted robot presents its first sourdough.

Standard library only. The scene is painted into a plain byte
buffer at twice the final size with hand-rolled scanline shapes,
averaged back down for soft edges, and encoded as a PNG with
zlib/struct. No Pillow, no network, no fonts, nothing to install.

Where the picture lands matters as much as how it looks: the
grader mounts the code read-only and hands us an output folder
through MAKEFUN_OUTPUT_DIR, so that folder wins whenever it is
set. Locally, with no such variable, the PNG sits next to this
script, and the working directory is the last resort.
"""

import math
import os
import random
import struct
import zlib

SS = 2                      # supersampling factor for antialiasing
OUT_W, OUT_H = 1280, 960    # final picture size in pixels
FILE_NAME = "loaf-achieved.png"

# Warm bakery palette: cream wall, terracotta floor, mint enamel,
# one amber eye carrying the pride. Flour is the brightest thing
# on the canvas after the window light.
WALL = (246, 231, 205)
WALL_LINE = (232, 212, 178)
FLOOR = (198, 140, 98)
FLOOR_LINE = (180, 122, 82)
FLOOR_SHADE = (186, 130, 90)
WOOD = (152, 98, 64)
WOOD_DARK = (124, 76, 48)
BOARD = (176, 120, 74)
ENAMEL = (241, 245, 239)
ENAMEL_EDGE = (198, 214, 201)
MINT = (111, 168, 152)
MINT_DEEP = (72, 120, 106)
APRON = (234, 224, 202)
APRON_RED = (198, 86, 68)
CRUST = (198, 126, 60)
CRUST_DARK = (160, 94, 42)
CRUST_LIGHT = (222, 156, 88)
CRUMB = (246, 216, 164)
FLOUR = (253, 251, 245)
INK = (58, 48, 44)
AMBER = (255, 178, 66)
AMBER_DARK = (196, 128, 40)
AMBER_PALE = (255, 228, 162)
CHEEK = (242, 152, 130)
SCREEN = (44, 54, 58)
EYE_GREEN = (170, 232, 206)
WINDOW_GLOW = (255, 242, 198)
WINDOW_FRAME = (178, 130, 86)
SUN = (255, 206, 94)
PAN = (98, 106, 112)
PAN_INNER = (132, 142, 150)
SACK = (228, 210, 178)
SACK_EDGE = (178, 152, 112)


class Canvas:
    """An RGB byte buffer with a small set of filled shapes.

    All coordinates are in final-picture units; the buffer itself
    is SS times larger in each direction.
    """

    def __init__(self, width, height, colour):
        self.w = width * SS
        self.h = height * SS
        self.buf = bytearray(bytes(colour) * (self.w * self.h))

    def _span(self, y, x0, x1, colour):
        """Fill one horizontal run, clipped to the buffer."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        start = (y * self.w + x0) * 3
        self.buf[start:start + (x1 - x0 + 1) * 3] = \
            bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            self._span(y, int(x0 * SS), int(x1 * SS), colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        top, bottom = int((cy - ry) * SS), int((cy + ry) * SS)
        for y in range(top, bottom + 1):
            dy = (y / SS - cy) / ry
            if abs(dy) > 1.0:
                continue
            half = rx * math.sqrt(1.0 - dy * dy)
            self._span(y, int((cx - half) * SS),
                       int((cx + half) * SS), colour)

    def rounded_rect(self, x0, y0, x1, y1, radius, colour):
        radius = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        for y in range(int(y0 * SS), int(y1 * SS) + 1):
            py = y / SS
            if py < y0 + radius:
                dy = (y0 + radius - py) / radius
            elif py > y1 - radius:
                dy = (py - (y1 - radius)) / radius
            else:
                dy = 0.0
            inset = radius * (1.0 - math.sqrt(max(0.0, 1.0 - dy * dy)))
            self._span(y, int((x0 + inset) * SS),
                       int((x1 - inset) * SS), colour)

    def polygon(self, points, colour):
        """Even-odd scanline fill for any simple polygon."""
        ys = [p[1] for p in points]
        for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            py = y / SS + 0.25 / SS
            crossings = []
            for i in range(len(points)):
                ax, ay = points[i]
                bx, by = points[(i + 1) % len(points)]
                if (ay <= py < by) or (by <= py < ay):
                    t = (py - ay) / (by - ay)
                    crossings.append(ax + t * (bx - ax))
            crossings.sort()
            for i in range(0, len(crossings) - 1, 2):
                self._span(y, int(crossings[i] * SS),
                           int(crossings[i + 1] * SS), colour)

    def capsule(self, x0, y0, x1, y1, width, colour):
        """A thick line with round ends, by distance to the segment."""
        r = width / 2
        lo_x, hi_x = int((min(x0, x1) - r) * SS), int((max(x0, x1) + r) * SS)
        lo_y, hi_y = int((min(y0, y1) - r) * SS), int((max(y0, y1) + r) * SS)
        dx, dy = x1 - x0, y1 - y0
        length_sq = dx * dx + dy * dy or 1.0
        for y in range(lo_y, hi_y + 1):
            py = y / SS
            run_start = None
            for x in range(lo_x, hi_x + 1):
                px = x / SS
                t = ((px - x0) * dx + (py - y0) * dy) / length_sq
                t = max(0.0, min(1.0, t))
                near_x, near_y = x0 + t * dx, y0 + t * dy
                inside = (px - near_x) ** 2 + (py - near_y) ** 2 <= r * r
                if inside and run_start is None:
                    run_start = x
                elif not inside and run_start is not None:
                    self._span(y, run_start, x - 1, colour)
                    run_start = None
            if run_start is not None:
                self._span(y, run_start, hi_x, colour)

    def polyline(self, points, width, colour, closed=False):
        pairs = list(zip(points, points[1:]))
        if closed and len(points) > 2:
            pairs.append((points[-1], points[0]))
        for (ax, ay), (bx, by) in pairs:
            self.capsule(ax, ay, bx, by, width, colour)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, colour):
        steps = max(8, int(abs(end_deg - start_deg) / 4))
        points = []
        for i in range(steps + 1):
            angle = math.radians(
                start_deg + (end_deg - start_deg) * i / steps)
            points.append((cx + rx * math.cos(angle),
                           cy + ry * math.sin(angle)))
        self.polyline(points, width, colour)

    def rounded_outline(self, x0, y0, x1, y1, radius, width, colour):
        points = []
        corners = [(x1 - radius, y0 + radius, -90), (x1 - radius, y1 - radius, 0),
                   (x0 + radius, y1 - radius, 90), (x0 + radius, y0 + radius, 180)]
        for cx, cy, start in corners:
            for step in range(0, 91, 10):
                angle = math.radians(start + step)
                points.append((cx + radius * math.cos(angle),
                               cy + radius * math.sin(angle)))
        self.polyline(points, width, colour, closed=True)

    def ellipse_outline(self, cx, cy, rx, ry, width, colour):
        self.arc(cx, cy, rx, ry, 0, 360, width, colour)

    def downsampled_rows(self):
        """Average each SS x SS block into one final pixel per row."""
        rows = []
        stride = self.w * 3
        for out_y in range(self.h // SS):
            row = bytearray()
            base = out_y * SS * stride
            for out_x in range(self.w // SS):
                i = base + out_x * SS * 3
                for channel in range(3):
                    total = (self.buf[i + channel]
                             + self.buf[i + 3 + channel]
                             + self.buf[i + stride + channel]
                             + self.buf[i + stride + 3 + channel])
                    row.append(total // 4)
            rows.append(bytes(row))
        return rows


def encode_png(rows, width, height):
    """Wrap raw RGB rows in a minimal, valid PNG byte string."""
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + row for row in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b""))


def paint_room(cv):
    cv.rect(0, 0, OUT_W, 700, WALL)
    cv.rect(0, 692, OUT_W, 700, WALL_LINE)
    cv.rect(0, 700, OUT_W, OUT_H, FLOOR)
    for plank_x in range(-80, OUT_W + 160, 160):
        cv.capsule(plank_x, 700, plank_x - 64, OUT_H, 3, FLOOR_LINE)
    cv.ellipse(640, 892, 430, 52, FLOOR_SHADE)

    # Morning window, sun already up, a herb pot on the sill.
    cv.rounded_rect(84, 84, 364, 428, 18, WINDOW_GLOW)
    cv.ellipse(168, 168, 42, 42, SUN)
    cv.polygon([(84, 428), (200, 330), (300, 428)], (214, 196, 150))
    cv.polygon([(210, 428), (320, 348), (364, 392), (364, 428)],
               (198, 178, 134))
    cv.rounded_outline(84, 84, 364, 428, 18, 10, WINDOW_FRAME)
    cv.capsule(224, 88, 224, 424, 8, WINDOW_FRAME)
    cv.capsule(88, 256, 360, 256, 8, WINDOW_FRAME)
    cv.rect(70, 428, 378, 444, WOOD)
    cv.polygon([(286, 428), (296, 392), (340, 392), (350, 428)],
               APRON_RED)
    for leaf_x, leaf_y in [(304, 376), (322, 362), (338, 378)]:
        cv.ellipse(leaf_x, leaf_y, 13, 20, MINT_DEEP)

    # Quiet shelf of jars on the right; nothing upstages the loaf.
    cv.rect(884, 302, 1216, 320, WOOD)
    cv.rect(884, 320, 1216, 328, WOOD_DARK)
    jar_tones = [(214, 164, 96), (168, 190, 160)]
    for index, tone in enumerate(jar_tones):
        jar_x = 924 + index * 92
        lift = index * 7
        cv.rounded_rect(jar_x, 230 - lift, jar_x + 58, 302, 10, tone)
        cv.rounded_outline(jar_x, 230 - lift, jar_x + 58, 302, 10, 3,
                           (150, 112, 76))
        cv.rect(jar_x + 6, 216 - lift, jar_x + 52, 234 - lift,
                (150, 112, 76))

    # A pan hanging in the far corner, waiting its turn.
    cv.capsule(1152, 88, 1152, 150, 5, INK)
    cv.ellipse(1152, 196, 56, 44, PAN)
    cv.ellipse_outline(1152, 196, 56, 44, 3, INK)
    cv.ellipse(1152, 196, 36, 27, PAN_INNER)


def scatter_flour(cv, cx, cy, spread_x, spread_y, blobs, seed):
    dice = random.Random(seed)
    for _ in range(blobs):
        blob_x = cx + dice.uniform(-spread_x, spread_x)
        blob_y = cy + dice.uniform(-spread_y, spread_y)
        radius = dice.uniform(3, 13)
        cv.ellipse(blob_x, blob_y, radius, radius * 0.5, FLOUR)


def paint_baker(cv):
    # Legs and shoes first; the table will cover the top of them.
    for leg_x in (562, 668):
        cv.rounded_rect(leg_x, 700, leg_x + 52, 848, 16, MINT_DEEP)
    for shoe_x in (538, 654):
        cv.rounded_rect(shoe_x, 838, shoe_x + 92, 874, 15, INK)

    # Arms raised before the torso, so shoulders tuck behind it.
    cv.capsule(528, 548, 402, 300, 36, MINT_DEEP)
    cv.capsule(752, 548, 878, 300, 36, MINT_DEEP)

    # Plump enamel torso with a mint band at the hem.
    cv.rounded_rect(496, 452, 784, 744, 86, ENAMEL)
    cv.rounded_rect(496, 650, 784, 744, 60, MINT)
    cv.rect(496, 650, 784, 690, ENAMEL)
    cv.rounded_outline(496, 452, 784, 744, 86, 4, ENAMEL_EDGE)
    cv.ellipse(528, 548, 30, 30, MINT)
    cv.ellipse(752, 548, 30, 30, MINT)

    # Apron: cream panel, red neckline, one honest pocket.
    cv.polygon([(566, 488), (714, 488), (744, 708), (536, 708)], APRON)
    cv.capsule(566, 488, 714, 488, 10, APRON_RED)
    cv.capsule(566, 488, 596, 452, 7, APRON_RED)
    cv.capsule(714, 488, 684, 452, 7, APRON_RED)
    cv.rounded_outline(604, 606, 678, 672, 10, 4, APRON_RED)

    # Dome head and ear caps, flour already settling on top.
    cv.ellipse(488, 364, 28, 44, MINT)
    cv.ellipse(792, 364, 28, 44, MINT)
    cv.ellipse_outline(488, 364, 28, 44, 3, MINT_DEEP)
    cv.ellipse_outline(792, 364, 28, 44, 3, MINT_DEEP)
    cv.rounded_rect(500, 252, 780, 474, 98, ENAMEL)
    cv.rounded_outline(500, 252, 780, 474, 98, 4, ENAMEL_EDGE)
    scatter_flour(cv, 640, 262, 120, 8, 7, seed=23)

    # Face screen. One eye shut in a happy arc, the other amber
    # and squinting: that is the whole performance.
    cv.rounded_rect(540, 292, 740, 438, 62, SCREEN)
    cv.arc(596, 344, 30, 24, 15, 165, 9, EYE_GREEN)
    for radius, tone in ((42, AMBER_DARK), (31, AMBER), (19, AMBER_PALE)):
        cv.ellipse(684, 350, radius, radius, tone)
    cv.ellipse(676, 342, 9, 9, FLOUR)
    cv.capsule(646, 320, 720, 332, 15, SCREEN)
    cv.arc(640, 384, 30, 22, 20, 160, 8, EYE_GREEN)
    cv.ellipse(572, 400, 23, 13, CHEEK)
    cv.ellipse(710, 400, 23, 13, CHEEK)

    # Palms up under where the board will land.
    for hand_x in (402, 878):
        cv.ellipse(hand_x, 292, 38, 30, ENAMEL)
        cv.ellipse_outline(hand_x, 292, 38, 30, 3, ENAMEL_EDGE)


def paint_loaf(cv):
    # Board tilted a degree or two under the weight of success.
    board = [(356, 274), (924, 242), (936, 272), (368, 306)]
    cv.polygon(board, BOARD)
    cv.polyline(board, 4, WOOD_DARK, closed=True)

    # Loaf outline: plump on one side, slumped on the other,
    # leaning like it has somewhere better to be.
    outline = []
    for degrees in range(0, 360, 3):
        angle = math.radians(degrees)
        sine, cosine = math.sin(angle), math.cos(angle)
        lean = 38 * sine if sine > 0 else 0
        sag = 22 * sine if cosine > 0 else 0
        outline.append((640 + 224 * cosine + lean * cosine,
                        188 + 110 * sine - sag))
    cv.polygon(outline, CRUST)
    cv.polyline(outline, 4, CRUST_DARK, closed=True)
    # A lighter shoulder where the window light catches it.
    cv.ellipse(528, 142, 96, 34, CRUST_LIGHT)
    cv.ellipse(640, 224, 220, 72, CRUST)
    cv.polyline(outline, 4, CRUST_DARK, closed=True)

    # Flour dusted over the crown, heavier where it fell first.
    scatter_flour(cv, 610, 116, 140, 14, 22, seed=31)
    scatter_flour(cv, 478, 146, 52, 18, 9, seed=37)
    scatter_flour(cv, 786, 140, 58, 16, 9, seed=41)

    # Three pale scores, kept apart so each reads as its own slash.
    for index, slash_x in enumerate((516, 640, 764)):
        slash_y = 162 + index * 8
        cv.capsule(slash_x - 36, slash_y + 16,
                   slash_x + 36, slash_y - 12, 12, CRUMB)

    # Steam still curling off the warm top.
    for steam_x in (516, 640, 764):
        curl = [(steam_x + 15 * math.sin((y - 58) / 24), y)
                for y in range(104, 34, -7)]
        cv.polyline(curl, 7, FLOUR)


def paint_table_and_mess(cv):
    cv.rect(176, 764, 1104, 806, WOOD)
    cv.rect(176, 806, 1104, 832, WOOD_DARK)
    cv.rect(238, 832, 282, 938, WOOD_DARK)
    cv.rect(998, 832, 1042, 938, WOOD_DARK)

    # The flour sack on the table, tipped over and confessing.
    cv.polygon([(268, 764), (302, 676), (368, 676), (394, 764)], SACK)
    cv.polyline([(268, 764), (302, 676), (368, 676), (394, 764)],
                4, SACK_EDGE, closed=True)
    cv.ellipse(335, 672, 36, 15, FLOUR)
    cv.capsule(300, 686, 370, 686, 9, SACK_EDGE)
    cv.rounded_rect(306, 706, 362, 742, 6, APRON)
    cv.capsule(316, 724, 352, 724, 6, APRON_RED)

    # Rolling pin and a small bowl, right side of the table.
    cv.capsule(838, 748, 966, 748, 30, WOOD_DARK)
    cv.capsule(838, 748, 966, 748, 23, (210, 164, 108))
    cv.capsule(810, 748, 840, 748, 12, WOOD_DARK)
    cv.capsule(964, 748, 994, 748, 12, WOOD_DARK)
    cv.polygon([(1006, 718), (1082, 718), (1066, 764), (1022, 764)],
               MINT)
    cv.ellipse(1044, 718, 38, 10, MINT_DEEP)

    # Flour everywhere flour should not be.
    scatter_flour(cv, 452, 772, 84, 10, 13, seed=7)
    scatter_flour(cv, 640, 570, 82, 92, 20, seed=11)    # apron front
    scatter_flour(cv, 560, 462, 42, 10, 7, seed=13)     # chin/collar
    scatter_flour(cv, 884, 776, 66, 9, 9, seed=17)      # table, right
    scatter_flour(cv, 640, 908, 250, 26, 16, seed=19)   # floorboards
    # A few specks still airborne around the loaf.
    dice = random.Random(43)
    for _ in range(26):
        speck_x = 640 + dice.uniform(-330, 330)
        speck_y = 210 + dice.uniform(-130, 130)
        cv.ellipse(speck_x, speck_y, dice.uniform(2, 5),
                   dice.uniform(2, 4), FLOUR)


def render_png():
    cv = Canvas(OUT_W, OUT_H, WALL)
    paint_room(cv)
    paint_baker(cv)
    paint_loaf(cv)
    paint_table_and_mess(cv)
    return encode_png(cv.downsampled_rows(), OUT_W, OUT_H)


def output_candidates():
    """Grader folder first, then beside the script, then the cwd."""
    candidates = []
    grader_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if grader_dir:
        candidates.append(os.path.join(grader_dir, FILE_NAME))
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates.append(os.path.join(script_dir, FILE_NAME))
    candidates.append(os.path.join(os.getcwd(), FILE_NAME))
    seen, unique = set(), []
    for path in candidates:
        if path not in seen:
            seen.add(path)
            unique.append(path)
    return unique


def run():
    png = render_png()
    # Guard: never write anything that is not a PNG of the size
    # the header promises. A truncated render should fail loudly
    # here, not as a mysterious broken picture downstream.
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) < 100:
        raise ValueError("render did not produce a PNG")
    width, height = struct.unpack(">II", png[16:24])
    if (width, height) != (OUT_W, OUT_H):
        raise ValueError("PNG header says %sx%s" % (width, height))

    last_error = None
    for target in output_candidates():
        try:
            folder = os.path.dirname(target)
            if folder:
                os.makedirs(folder, exist_ok=True)
            with open(target, "wb") as handle:
                handle.write(png)
            os.chmod(target, 0o644)
            if os.path.getsize(target) != len(png):
                raise OSError("short write to %s" % target)
        except OSError as error:
            last_error = error
            continue
        print(target)
        return target
    raise last_error


if __name__ == "__main__":
    run()

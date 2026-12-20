#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless sight gag drawn procedurally with the Python standard library
only. A big, beaming guard dog proudly holds out a tray piled with snacks
to a tiny raccoon sitting on the kitchen counter, cheeks stuffed, while
a tipped cookie jar spills crumbs everywhere. No text anywhere.

The picture is painted on a 2048x2048 supersampled canvas and box-filtered
down to the required 1024x1024 PNG for clean, smooth edges.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
S = 2
W2 = W * S
H2 = H * S

buf = bytearray(W2 * H2 * 3)


def _set(x, y, rgb):
    if 0 <= x < W2 and 0 <= y < H2:
        i = (y * W2 + x) * 3
        buf[i] = rgb[0]
        buf[i + 1] = rgb[1]
        buf[i + 2] = rgb[2]


def _blend(x, y, rgb, a):
    if 0 <= x < W2 and 0 <= y < H2:
        i = (y * W2 + x) * 3
        buf[i] = int(buf[i] * (1 - a) + rgb[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + rgb[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + rgb[2] * a)


def fill_rect(x0, y0, x1, y1, rgb):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    for y in range(max(0, y0), min(H2, y1)):
        base = y * W2 * 3
        for x in range(max(0, x0), min(W2, x1)):
            i = base + x * 3
            buf[i] = rgb[0]
            buf[i + 1] = rgb[1]
            buf[i + 2] = rgb[2]


def fill_circle(cx, cy, r, rgb):
    cx, cy, r = cx * S, cy * S, r * S
    r2 = r * r
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        for x in range(int(cx - r), int(cx + r) + 1):
            dx = x - cx
            if dx * dx + dy * dy <= r2:
                _set(x, y, rgb)


def fill_ellipse(cx, cy, rx, ry, rgb):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                _set(x, y, rgb)


def ellipse_ring(cx, cy, rx, ry, thick, rgb):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    t = thick * S
    for y in range(int(cy - ry - t), int(cy + ry + t) + 1):
        for x in range(int(cx - rx - t), int(cx + rx + t) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if abs(d - 1.0) * min(rx, ry) <= t:
                _set(x, y, rgb)


def arc(cx, cy, r, a0, a1, thick, rgb):
    cx, cy, r, thick = cx * S, cy * S, r * S, thick * S
    for y in range(int(cy - r - thick), int(cy + r + thick) + 1):
        for x in range(int(cx - r - thick), int(cx + r + thick) + 1):
            dx, dy = x - cx, y - cy
            d = math.sqrt(dx * dx + dy * dy)
            if abs(d - r) <= thick:
                ang = math.degrees(math.atan2(-dy, dx)) % 360
                lo, hi = a0 % 360, a1 % 360
                inside = (lo <= ang <= hi) if lo <= hi else (ang >= lo or ang <= hi)
                if inside:
                    _set(x, y, rgb)


def thick_line(x0, y0, x1, y1, thick, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, rgb)


def fill_poly(points, rgb):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                _set(x, y, rgb)


def star(cx, cy, r_out, r_in, rgb):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(-90 + i * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    fill_poly(pts, rgb)


def heart(cx, cy, size, rgb):
    fill_circle(cx - size * 0.42, cy - size * 0.18, size * 0.46, rgb)
    fill_circle(cx + size * 0.42, cy - size * 0.18, size * 0.46, rgb)
    fill_poly([(cx - size * 0.85, cy - size * 0.05),
               (cx + size * 0.85, cy - size * 0.05),
               (cx, cy + size * 0.95)], rgb)


# ---------------------------------------------------------------- palette
WALL = (250, 233, 205)
WALL_D = (243, 219, 183)
FLOOR = (196, 141, 96)
FLOOR_D = (172, 118, 76)
COUNTER = (120, 84, 56)
COUNTER_T = (245, 222, 180)
CABINET = (94, 124, 140)
CABINET_D = (74, 100, 114)
DOG = (232, 168, 92)
DOG_D = (196, 126, 58)
DOG_L = (250, 224, 178)
CREAM = (255, 248, 232)
NOSE = (66, 44, 38)
TONGUE = (240, 120, 140)
COLLAR = (204, 52, 52)
GOLD = (250, 196, 64)
RAC = (128, 130, 138)
RAC_D = (84, 86, 94)
RAC_L = (214, 216, 222)
MASK = (52, 52, 60)
COOKIE = (214, 150, 84)
CHOC = (96, 56, 32)
CHIP = (250, 205, 92)
BAG = (240, 96, 64)
JAR = (168, 206, 224)
HEART = (238, 96, 120)
INK = (58, 40, 30)


def draw_cookie(cx, cy, r):
    fill_circle(cx, cy, r, COOKIE)
    ellipse_ring(cx, cy, r, r, 3, (178, 118, 58))
    for dx, dy in [(-0.4, -0.3), (0.3, -0.45), (0.45, 0.25), (-0.25, 0.4), (0.05, 0.05)]:
        fill_circle(cx + dx * r, cy + dy * r, r * 0.16, CHOC)


def draw_scene():
    # ---- kitchen backdrop -------------------------------------------------
    fill_rect(0, 0, W, H, WALL)
    for gx in range(0, W, 128):
        fill_rect(gx, 0, gx + 3, 640, WALL_D)
    for gy in range(0, 640, 128):
        fill_rect(0, gy, W, gy + 3, WALL_D)
    fill_rect(0, 820, W, H, FLOOR)
    for gx in range(-200, W, 200):
        thick_line(gx, 1024, gx + 130, 820, 5, FLOOR_D)
    fill_rect(0, 818, W, 826, FLOOR_D)

    # ---- counter + cabinets (right two thirds) ----------------------------
    fill_rect(430, 636, W, 660, COUNTER)
    fill_rect(430, 624, W, 638, COUNTER_T)
    fill_rect(452, 660, W, 1000, CABINET)
    for cx0 in (500, 680, 860):
        fill_rect(cx0, 692, cx0 + 140, 830, CABINET_D)
        fill_rect(cx0 + 10, 702, cx0 + 130, 820, CABINET)
        fill_circle(cx0 + 70, 752, 9, GOLD)
        fill_rect(cx0, 852, cx0 + 140, 968, CABINET_D)
        fill_rect(cx0 + 10, 862, cx0 + 130, 958, CABINET)

    # ---- dog tail wagging low behind the body ----------------------------
    arc(66, 778, 44, 270, 90, 7, DOG_D)
    arc(58, 778, 70, 275, 85, 7, DOG_D)
    thick_line(185, 830, 66, 758, 42, DOG)
    fill_circle(62, 752, 26, DOG_L)

    # ---- dog body: sitting proudly, chest out -----------------------------
    fill_ellipse(300, 720, 175, 190, DOG)
    fill_ellipse(300, 760, 115, 140, DOG_L)
    fill_ellipse(175, 885, 92, 50, DOG)        # haunch L
    fill_ellipse(430, 885, 92, 50, DOG)        # haunch R
    ellipse_ring(175, 885, 92, 50, 4, DOG_D)
    ellipse_ring(430, 885, 92, 50, 4, DOG_D)
    fill_ellipse(170, 940, 72, 30, DOG_L)      # foot L
    fill_ellipse(435, 940, 72, 30, DOG_L)      # foot R
    for fx in (145, 175, 205, 410, 440, 470):
        thick_line(fx, 928, fx, 950, 6, DOG_D)

    # far front leg planted straight down (the near one reaches for the tray)
    thick_line(248, 690, 242, 920, 58, DOG_D)
    thick_line(248, 690, 242, 920, 46, DOG)
    fill_ellipse(242, 935, 44, 24, DOG_L)
    ellipse_ring(242, 935, 44, 24, 3, DOG_D)

    # ---- dog head: long floppy ears, huge dopey grin ----------------------
    fill_ellipse(158, 380, 56, 150, DOG_D)     # ear L, hanging low
    fill_ellipse(158, 400, 32, 112, DOG)
    fill_ellipse(466, 380, 56, 150, DOG_D)     # ear R, hanging low
    fill_ellipse(466, 400, 32, 112, DOG)
    fill_circle(312, 350, 158, DOG)
    fill_ellipse(312, 280, 120, 88, DOG)       # forehead
    fill_ellipse(312, 430, 112, 78, DOG_L)     # muzzle
    # happy closed eyes (upside-down U arcs)
    arc(238, 352, 34, 15, 165, 11, INK)
    arc(386, 352, 34, 15, 165, 11, INK)
    # raised proud brows
    arc(238, 318, 42, 25, 155, 8, DOG_D)
    arc(386, 318, 42, 25, 155, 8, DOG_D)
    # nose
    fill_ellipse(312, 398, 40, 28, NOSE)
    fill_ellipse(298, 388, 13, 8, (140, 110, 100))
    # giant open grin with tongue lolling out
    fill_ellipse(312, 452, 54, 48, (120, 50, 44))
    fill_ellipse(312, 478, 40, 36, TONGUE)
    thick_line(312, 452, 312, 496, 5, (214, 92, 112))
    fill_ellipse(312, 426, 62, 24, DOG_L)      # upper lip over mouth top
    arc(312, 446, 54, 190, 350, 7, INK)
    # rosy cheeks
    fill_circle(196, 420, 30, (246, 170, 130))
    fill_circle(428, 420, 30, (246, 170, 130))

    # ---- guard collar with gold star badge (no lettering) -----------------
    fill_poly([(222, 498), (402, 498), (392, 544), (232, 544)], COLLAR)
    fill_circle(312, 556, 32, GOLD)
    star(312, 556, 22, 9, (214, 150, 30))

    # chip bag dropped on the floor, spilling (drawn before the reaching arm)
    fill_poly([(565, 885), (632, 880), (644, 978), (555, 978)], BAG)
    fill_poly([(565, 885), (632, 880), (627, 904), (570, 908)], (214, 70, 44))
    fill_ellipse(600, 932, 24, 26, CHIP)
    for dx, dy in [(-30, 52), (6, 58), (42, 50), (70, 58)]:
        fill_ellipse(600 + dx, 932 + dy, 16, 8, CHIP)

    # ---- near front leg reaching out, holding the tray --------------------
    thick_line(405, 660, 578, 548, 56, DOG)
    fill_circle(586, 542, 34, DOG_L)

    # tray piled with snacks, presented to the raccoon
    fill_ellipse(660, 520, 125, 26, (190, 196, 205))
    fill_ellipse(660, 512, 125, 24, (226, 231, 238))
    draw_cookie(575, 492, 34)
    draw_cookie(640, 478, 38)
    draw_cookie(705, 492, 34)
    draw_cookie(608, 462, 30)
    draw_cookie(672, 462, 30)
    # little chip pile + a sausage
    for dx, dy in [(-70, -18), (-52, -30), (60, -26), (76, -14)]:
        fill_ellipse(640 + dx, 500 + dy, 20, 10, CHIP)
    thick_line(585, 440, 660, 428, 22, (196, 92, 62))
    fill_circle(585, 440, 13, (196, 92, 62))
    fill_circle(660, 428, 13, (196, 92, 62))

    # ---- raccoon on the counter, cheeks stuffed ---------------------------
    # ringed tail curling up behind
    arc(905, 520, 78, 280, 120, 34, RAC)
    arc(905, 520, 78, 300, 340, 36, RAC_D)
    arc(905, 520, 78, 20, 55, 36, RAC_D)
    arc(905, 520, 78, 75, 105, 36, RAC_D)
    # body
    fill_ellipse(800, 560, 92, 78, RAC)
    fill_ellipse(800, 585, 58, 50, RAC_L)
    fill_ellipse(745, 632, 42, 20, RAC_D)      # foot
    fill_ellipse(855, 632, 42, 20, RAC_D)
    # head with bandit mask
    fill_circle(735, 442, 26, RAC)             # ear L
    fill_circle(735, 442, 13, RAC_L)
    fill_circle(845, 442, 26, RAC)             # ear R
    fill_circle(845, 442, 13, RAC_L)
    fill_circle(790, 492, 74, RAC)
    fill_ellipse(790, 492, 74, 30, MASK)       # mask band
    fill_circle(758, 492, 13, CREAM)           # eye whites
    fill_circle(822, 492, 13, CREAM)
    fill_circle(762, 490, 7, INK)              # sneaky side-glance pupils
    fill_circle(826, 490, 7, INK)
    arc(758, 478, 16, 20, 160, 5, INK)         # smug lids
    arc(822, 478, 16, 20, 160, 5, INK)
    # bulging stuffed cheeks
    fill_circle(736, 540, 36, RAC_L)
    fill_circle(844, 540, 36, RAC_L)
    ellipse_ring(736, 540, 36, 36, 3, (168, 170, 178))
    ellipse_ring(844, 540, 36, 36, 3, (168, 170, 178))
    fill_ellipse(790, 542, 40, 30, RAC_L)
    fill_ellipse(790, 528, 16, 11, NOSE)
    arc(790, 538, 26, 200, 340, 6, INK)        # stuffed grin
    # arms: one clutching a cookie, one reaching low toward the tray
    thick_line(745, 560, 700, 600, 30, RAC)
    draw_cookie(692, 606, 26)
    thick_line(762, 562, 724, 510, 28, RAC)
    fill_circle(720, 504, 17, RAC_D)

    # ---- tipped cookie jar + chip bag spilling on the counter -------------
    fill_poly([(880, 560), (985, 585), (975, 640), (872, 622)], JAR)
    ellipse_ring(880, 592, 18, 34, 6, (120, 165, 190))
    draw_cookie(845, 622, 24)
    draw_cookie(895, 630, 20)
    # crumbs scattered everywhere (the heist in progress)
    for cx, cy, r in [(620, 620, 7), (660, 628, 5), (700, 618, 6),
                      (760, 624, 5), (480, 700, 6), (520, 760, 5),
                      (610, 820, 6), (700, 900, 5), (350, 960, 6),
                      (250, 980, 5), (860, 700, 5), (940, 780, 6)]:
        fill_circle(cx, cy, r, COOKIE)

    # happy hearts floating between the partners in crime
    heart(520, 300, 34, HEART)
    heart(612, 228, 26, HEART)
    heart(455, 205, 22, (244, 140, 160))


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in (0, 1):
                base = ((y * 2 + dy) * W2 + x * 2) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            i = (y * W + x) * 3
            out[i] = r // 4
            out[i + 1] = g // 4
            out[i + 2] = b // 4
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    draw_scene()
    pixels = downsample()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", pixels)


if __name__ == "__main__":
    main()

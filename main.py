#!/usr/bin/env python3
"""Draw a single original illustration: an egg moving out of the fridge at 3 a.m."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

W = H = 1024
INK = (16, 34, 58)
CREAM = (255, 248, 226)
EGG = (255, 252, 240)
EGG_SHADE = (238, 226, 199)
RED = (232, 48, 64)
RED_DARK = (183, 28, 48)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def egg_points(cx, cy, w, h):
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        # narrower at the top, fuller at the bottom
        taper = 1.0 - 0.22 * max(0.0, -math.sin(t))
        x = cx + (w / 2) * math.cos(t) * taper
        y = cy + (h / 2) * math.sin(t)
        pts.append((x, y))
    return pts


def draw_egg(d, cx, cy, w, h, fill=EGG, outline=INK, width=7):
    pts = egg_points(cx, cy, w, h)
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")
    # soft shade on the lower right
    shade = egg_points(cx + w * 0.10, cy + h * 0.10, w * 0.78, h * 0.82)
    d.arc([cx - w * 0.34, cy - h * 0.30, cx + w * 0.42, cy + h * 0.44],
          start=300, end=95, fill=EGG_SHADE, width=max(4, width))
    # highlight
    d.ellipse([cx - w * 0.30, cy - h * 0.34, cx - w * 0.13, cy - h * 0.10],
              fill=(255, 255, 255))


def face(d, cx, cy, s=1.0, mood="proud", look=6):
    """Expressive simple face centred at cx, cy; s scales it."""
    ew, eh = 13 * s, 18 * s
    for dx in (-30 * s, 30 * s):
        if mood == "sleepy":
            d.arc([cx + dx - ew, cy - eh * 0.7, cx + dx + ew, cy + eh * 0.7],
                  start=15, end=165, fill=INK, width=max(3, int(5 * s)))
        elif mood == "cry":
            d.ellipse([cx + dx - ew * 0.8 + look, cy - eh * 0.8,
                       cx + dx + ew * 0.8 + look, cy + eh * 0.8], fill=INK)
            d.ellipse([cx + dx - 3 * s + look, cy - 8 * s,
                       cx + dx + 3 * s + look, cy - 2 * s], fill=(255, 255, 255))
        else:
            d.ellipse([cx + dx - ew * 0.75 + look, cy - eh * 0.85,
                       cx + dx + ew * 0.75 + look, cy + eh * 0.85], fill=INK)
            d.ellipse([cx + dx - 4 * s + look, cy - 10 * s,
                       cx + dx + 3 * s + look, cy - 3 * s], fill=(255, 255, 255))
    # cheeks
    for dx in (-52 * s, 52 * s):
        d.ellipse([cx + dx - 15 * s, cy + 16 * s, cx + dx + 15 * s, cy + 32 * s],
                  fill=(255, 183, 168))
    if mood == "proud":
        d.line([(cx - 46 * s, cy - 34 * s), (cx - 16 * s, cy - 26 * s)], fill=INK, width=int(6 * s))
        d.line([(cx + 46 * s, cy - 34 * s), (cx + 16 * s, cy - 26 * s)], fill=INK, width=int(6 * s))
        d.arc([cx - 24 * s, cy + 8 * s, cx + 28 * s, cy + 48 * s],
              start=15, end=150, fill=INK, width=int(6 * s))
    elif mood == "cry":
        d.line([(cx - 44 * s, cy - 24 * s), (cx - 18 * s, cy - 36 * s)], fill=INK, width=int(5 * s))
        d.line([(cx + 44 * s, cy - 24 * s), (cx + 18 * s, cy - 36 * s)], fill=INK, width=int(5 * s))
        d.arc([cx - 18 * s, cy + 34 * s, cx + 18 * s, cy + 62 * s],
              start=200, end=340, fill=INK, width=int(5 * s))
    elif mood == "sleepy":
        d.ellipse([cx - 9 * s, cy + 24 * s, cx + 9 * s, cy + 42 * s], outline=INK, width=max(3, int(4 * s)))
    else:  # happy / waving
        d.arc([cx - 22 * s, cy + 6 * s, cx + 22 * s, cy + 44 * s],
              start=15, end=165, fill=INK, width=int(5 * s))


def bottle(d, x, y, w, h, body, cap):
    d.rounded_rectangle([x, y + h * 0.22, x + w, y + h], radius=int(w * 0.28),
                        fill=body, outline=INK, width=5)
    d.rectangle([x + w * 0.32, y + h * 0.08, x + w * 0.68, y + h * 0.26],
                fill=body, outline=INK, width=5)
    d.rounded_rectangle([x + w * 0.26, y, x + w * 0.74, y + h * 0.12], radius=5,
                        fill=cap, outline=INK, width=5)
    d.rounded_rectangle([x + w * 0.16, y + h * 0.48, x + w * 0.84, y + h * 0.76],
                        radius=8, fill=CREAM, outline=INK, width=4)


def main():
    img = Image.new("RGB", (W, H), (10, 42, 66))
    d = ImageDraw.Draw(img, "RGBA")

    # interior wall gradient: deep blue at top to teal below
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp((8, 38, 74), (16, 96, 110), y / H))
    # back-wall panel lines
    for x in (256, 512, 768):
        d.line([(x, 52), (x, 900)], fill=(255, 255, 255, 26), width=3)

    # warm light cone from the bulb
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon([(512, 128), (150, 880), (880, 880)], fill=(255, 205, 110, 62))
    gd.ellipse([512 - 210, 128 - 210, 512 + 210, 128 + 210], fill=(255, 214, 130, 70))
    glow = glow.filter(ImageFilter.GaussianBlur(46))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # fridge frame
    d.rounded_rectangle([30, 30, 994, 994], radius=46, outline=(190, 226, 238), width=14)
    d.rounded_rectangle([48, 48, 976, 976], radius=36, outline=INK, width=6)

    # bulb, top centre
    d.rectangle([496, 52, 528, 92], fill=(120, 140, 160), outline=INK, width=5)
    d.ellipse([462, 82, 562, 182], fill=(255, 226, 140), outline=INK, width=7)
    d.ellipse([486, 102, 522, 140], fill=(255, 252, 220))
    for ang in range(0, 360, 45):
        x1 = 512 + 66 * math.cos(math.radians(ang))
        y1 = 132 + 66 * math.sin(math.radians(ang))
        x2 = 512 + 86 * math.cos(math.radians(ang))
        y2 = 132 + 86 * math.sin(math.radians(ang))
        if y2 > 84:
            d.line([(x1, y1), (x2, y2)], fill=(255, 214, 120), width=7)

    # wall clock showing 3:00 (no numerals)
    cx, cy, r = 176, 176, 66
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM, outline=INK, width=8)
    for ang in range(0, 360, 90):
        x1 = cx + (r - 16) * math.cos(math.radians(ang))
        y1 = cy + (r - 16) * math.sin(math.radians(ang))
        x2 = cx + (r - 7) * math.cos(math.radians(ang))
        y2 = cy + (r - 7) * math.sin(math.radians(ang))
        d.line([(x1, y1), (x2, y2)], fill=INK, width=6)
    d.line([(cx, cy), (cx, cy - 42)], fill=INK, width=9)          # minute hand up
    d.line([(cx, cy), (cx + 34, cy)], fill=RED, width=11)          # hour hand at 3
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=INK)

    # door-shelf bottles silhouetted at the sides
    for i, (body, cap) in enumerate([((38, 92, 120), (240, 120, 90)),
                                     ((30, 76, 104), (250, 200, 90)),
                                     ((44, 104, 126), (150, 210, 170))]):
        bottle(d, 66, 300 + i * 196, 58, 150, body, cap)
        bottle(d, 900, 300 + i * 196, 58, 150, body, cap)
    for y in (452, 648, 844):
        d.line([(56, y), (136, y)], fill=(190, 226, 238), width=8)
        d.line([(890, y), (968, y)], fill=(190, 226, 238), width=8)

    # upper glass shelf with sleepy background characters
    bottle(d, 238, 196, 92, 178, (245, 250, 255), (90, 170, 230))   # milk
    face(d, 284, 300, s=0.62, mood="sleepy", look=0)
    # cheese wedge
    d.polygon([(690, 374), (856, 374), (856, 262)], fill=(255, 196, 64), outline=INK, width=7)
    d.line([(690, 374), (856, 374), (856, 262), (690, 374)], fill=INK, width=7, joint="curve")
    for hx, hy, hr in [(836, 286, 12), (724, 358, 10), (840, 352, 14)]:
        d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(240, 164, 40), outline=INK, width=4)
    face(d, 802, 340, s=0.48, mood="sleepy", look=0)
    d.rounded_rectangle([150, 374, 884, 398], radius=10, fill=(170, 222, 236, 190),
                        outline=INK, width=6)
    d.line([(168, 386), (866, 386)], fill=(255, 255, 255), width=4)

    # lower shelf floor
    d.rounded_rectangle([128, 838, 900, 876], radius=12, fill=(150, 210, 228), outline=INK, width=7)
    d.line([(150, 852), (878, 852)], fill=(255, 255, 255), width=5)
    d.rectangle([128, 876, 900, 952], fill=(12, 62, 88))
    d.line([(128, 876), (900, 876)], fill=INK, width=6)

    # dotted footprints from the carton toward the departing egg
    for i in range(6):
        fx = 622 - i * 38
        fy = 858 + (8 if i % 2 else -4)
        d.ellipse([fx - 13, fy - 7, fx + 13, fy + 7], fill=(255, 240, 200),
                  outline=(90, 130, 150), width=3)

    # ---- open egg carton, like a little apartment (right) ----
    # raised lid behind
    d.polygon([(592, 640), (636, 452), (884, 452), (916, 640)],
              fill=(196, 158, 112), outline=INK, width=7)
    d.line([(592, 640), (636, 452), (884, 452), (916, 640)], fill=INK, width=7, joint="curve")
    d.polygon([(624, 616), (660, 486), (860, 486), (888, 616)], fill=(222, 188, 140))
    # five remaining eggs, spaced so every face stays clear
    carton_eggs = [(632, 618, "cry"), (700, 596, "happy"), (768, 590, "happy"),
                   (836, 596, "happy"), (900, 622, "happy")]
    # raised arms first, reaching up beside each head (never across a face)
    arm_tops = [(590, 566), (656, 524), (724, 518), (878, 524), (940, 560)]
    arm_bases = [(600, 640), (668, 618), (736, 612), (868, 618), (928, 644)]
    for (ax, ay), (bx, by) in zip(arm_tops, arm_bases):
        d.line([(bx, by), (ax, ay)], fill=INK, width=8)
    for (ex, ey, mood) in carton_eggs:
        draw_egg(d, ex, ey, 74, 96)
        face(d, ex, ey + 2, s=0.48, mood=mood, look=-4)
    # crying egg: tears + tissue held low, clear of its neighbour
    ex, ey = carton_eggs[0][0], carton_eggs[0][1]
    for tx in (ex - 24, ex + 18):
        d.polygon([(tx, ey + 14), (tx - 8, ey + 38), (tx + 9, ey + 38)],
                  fill=(120, 205, 250), outline=INK, width=3)
    d.polygon([(ex - 52, ey + 34), (ex - 18, ey + 24), (ex - 12, ey + 52), (ex - 44, ey + 58)],
              fill=(255, 255, 255), outline=INK, width=4)
    # white handkerchief waved high above the second egg
    ax, ay = arm_tops[1]
    d.polygon([(ax, ay), (ax - 34, ay - 30), (ax + 4, ay - 44), (ax + 22, ay - 12)],
              fill=(255, 255, 255), outline=INK, width=4)
    # plain waving hands above the middle and last eggs
    for ax, ay in (arm_tops[2], arm_tops[4]):
        d.ellipse([ax - 12, ay - 22, ax + 12, ay + 2], fill=EGG, outline=INK, width=4)
    # small heart held high above the fourth egg
    hx, hy = arm_tops[3][0] + 4, arm_tops[3][1] - 26
    d.ellipse([hx - 28, hy - 22, hx - 1, hy + 6], fill=RED)
    d.ellipse([hx + 1, hy - 22, hx + 28, hy + 6], fill=RED)
    d.polygon([(hx - 26, hy - 4), (hx + 26, hy - 4), (hx, hy + 30)], fill=RED)
    d.arc([hx - 28, hy - 22, hx - 1, hy + 6], start=90, end=300, fill=INK, width=4)
    d.arc([hx + 1, hy - 22, hx + 28, hy + 6], start=240, end=90, fill=INK, width=4)
    d.line([(hx - 25, hy), (hx, hy + 30), (hx + 25, hy)], fill=INK, width=4, joint="curve")
    # carton base with cups over the eggs' bottoms
    d.polygon([(574, 668), (932, 668), (904, 838), (602, 838)],
              fill=(210, 172, 122), outline=INK, width=7)
    d.line([(574, 668), (932, 668), (904, 838), (602, 838), (574, 668)],
           fill=INK, width=7, joint="curve")
    for i in range(5):
        cup_x = 606 + i * 66
        d.polygon([(cup_x, 668), (cup_x + 58, 668), (cup_x + 46, 742), (cup_x + 12, 742)],
                  fill=(186, 146, 98), outline=INK, width=5)
    d.rounded_rectangle([574, 742, 932, 838], radius=14, fill=(198, 160, 110), outline=INK, width=6)
    for i in range(4):
        vx = 660 + i * 68
        d.line([(vx, 752), (vx - 8, 828)], fill=(160, 122, 78), width=6)

    # ---- the departing egg (foreground, centre-left) ----
    hx, hy = 330, 612
    # soft shadow
    d.ellipse([hx - 130, 820, hx + 150, 862], fill=(6, 30, 48, 110))
    # suitcase behind it, to the right
    d.line([(hx + 108, hy + 78), (512, 700)], fill=INK, width=10)
    d.rounded_rectangle([486, 692, 612, 838], radius=22, fill=(150, 96, 56), outline=INK, width=8)
    d.rectangle([486, 748, 612, 766], fill=(110, 66, 36))
    d.line([(522, 692), (522, 838)], fill=(110, 66, 36), width=10)
    d.line([(576, 692), (576, 838)], fill=(110, 66, 36), width=10)
    d.ellipse([500, 706, 536, 742], fill=(90, 200, 220), outline=INK, width=4)   # stickers
    d.polygon([(566, 716), (578, 736), (598, 736), (584, 750), (590, 770),
               (566, 756), (542, 770), (548, 750), (534, 736), (554, 736)],
              fill=(255, 205, 70), outline=INK, width=4)
    d.ellipse([540, 786, 578, 820], fill=(255, 150, 170), outline=INK, width=4)
    for wx in (508, 590):
        d.ellipse([wx - 14, 826, wx + 14, 854], fill=INK)
        d.ellipse([wx - 5, 835, wx + 5, 845], fill=(200, 220, 230))

    # legs mid-stride
    d.line([(hx - 34, hy + 168), (hx - 86, hy + 222)], fill=INK, width=13)
    d.line([(hx + 38, hy + 168), (hx + 78, hy + 208)], fill=INK, width=13)
    d.ellipse([hx - 132, hy + 210, hx - 66, hy + 240], fill=RED, outline=INK, width=6)
    d.ellipse([hx + 52, hy + 196, hx + 120, hy + 226], fill=RED, outline=INK, width=6)

    # body
    draw_egg(d, hx, hy, 238, 308)
    face(d, hx + 8, hy - 34, s=1.35, mood="proud", look=-8)

    # red scarf: flowing tail, wrap, knot
    d.polygon([(hx - 84, hy + 30), (hx - 200, hy - 18), (hx - 182, hy + 34),
               (hx - 214, hy + 58), (hx - 96, hy + 84)],
              fill=RED, outline=INK, width=7)
    d.line([(hx - 192, hy + 6), (hx - 104, hy + 48)], fill=RED_DARK, width=7)
    d.arc([hx - 108, hy + 2, hx + 116, hy + 118], start=8, end=172, fill=RED, width=44)
    d.arc([hx - 108, hy + 2, hx + 116, hy + 118], start=8, end=172, fill=INK, width=5)
    d.ellipse([hx + 66, hy + 52, hx + 122, hy + 104], fill=RED_DARK, outline=INK, width=6)
    d.polygon([(hx + 84, hy + 96), (hx + 118, hy + 96), (hx + 108, hy + 168), (hx + 78, hy + 150)],
              fill=RED, outline=INK, width=6)

    # arm tucking a potted sprout under the left side
    d.line([(hx - 104, hy + 96), (hx - 146, hy + 150)], fill=INK, width=12)
    px, py = hx - 168, hy + 150
    d.polygon([(px - 34, py), (px + 34, py), (px + 24, py + 52), (px - 24, py + 52)],
              fill=(214, 110, 66), outline=INK, width=6)
    d.rectangle([px - 40, py - 14, px + 40, py + 4], fill=(232, 132, 80), outline=INK, width=6)
    d.line([(px, py - 14), (px, py - 46)], fill=(46, 150, 84), width=8)
    d.ellipse([px - 42, py - 76, px - 2, py - 42], fill=(84, 196, 110), outline=INK, width=5)
    d.ellipse([px + 2, py - 84, px + 44, py - 48], fill=(110, 214, 130), outline=INK, width=5)
    d.ellipse([hx - 162, hy + 138, hx - 130, hy + 170], fill=EGG, outline=INK, width=5)
    # pulling hand on the suitcase handle
    d.ellipse([hx + 92, hy + 62, hx + 128, hy + 98], fill=EGG, outline=INK, width=5)

    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        img.save(out, "PNG", optimize=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out))


if __name__ == "__main__":
    main()

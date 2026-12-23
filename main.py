#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

One original wordless cartoon drawn with PIL: a cheerful corgi in a tiny
white spacesuit and glass helmet floats beside a round window over Earth,
slurping ramen noodles that drift up out of a tilted cup in zero gravity.
Broth droplets, a halved egg, a narutomaki slice and green-onion rings
float around it; chopsticks are gripped in one paw.

Writes /output/entry.png (1024x1024). Deterministic fixed geometry,
rendered at 2x and downscaled for smooth edges.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2
W = H = 1024

INK = (34, 30, 52)
WALL = (38, 52, 92)
WALL_D = (28, 40, 74)
WALL_L = (54, 72, 118)
PANEL = (70, 92, 138)
STEEL = (196, 208, 226)
STEEL_D = (132, 148, 176)
SPACE = (10, 14, 38)
EARTH = (58, 132, 220)
EARTH_D = (38, 96, 188)
LAND = (92, 196, 120)
CLOUD = (244, 250, 255)
WHITE = (252, 252, 250)
SUIT_SH = (214, 222, 236)
ORANGE = (238, 138, 44)
CORGI = (242, 162, 72)
CORGI_D = (204, 116, 44)
CREAM = (255, 240, 214)
PINK = (250, 150, 160)
TONGUE = (240, 104, 124)
RED = (222, 64, 64)
RED_D = (176, 40, 48)
NOODLE = (250, 214, 120)
NOODLE_D = (232, 182, 84)
BROTH = (196, 110, 48)
EGG_W = (255, 248, 230)
YOLK = (250, 176, 40)
GREEN = (96, 196, 110)
TEAL = (64, 196, 200)
GOLD = (250, 198, 64)


def b(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Pen:
    def __init__(self, d):
        self.d = d

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=5):
        self.d.ellipse(b(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=w * S if outline else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=5):
        self.d.rounded_rectangle(b(x0, y0, x1, y1), radius=r * S, fill=fill,
                                 outline=outline, width=w * S if outline else 1)

    def rect(self, x0, y0, x1, y1, fill, outline=None, w=4):
        self.d.rectangle(b(x0, y0, x1, y1), fill=fill,
                         outline=outline, width=w * S if outline else 1)

    def poly(self, seq, fill, outline=INK, w=5):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline, width=w * S, joint="curve")

    def line(self, seq, fill=INK, w=6):
        self.d.line(pts(seq), fill=fill, width=w * S, joint="curve")
        for x, y in (seq[0], seq[-1]):
            r = w / 2
            self.d.ellipse(b(x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=6):
        self.d.arc(b(x0, y0, x1, y1), a0, a1, fill=fill, width=w * S)

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=INK, w=5):
        self.d.pieslice(b(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=w * S if outline else 1)

    def wave(self, x0, y0, x1, y1, amp, waves, fill, w=7, phase=0.0):
        seq = []
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t + amp * math.sin(phase + t * waves * 2 * math.pi)
            y = y0 + (y1 - y0) * t
            seq.append((x, y))
        self.line(seq, fill, w)


def star(p, cx, cy, r, fill=CLOUD):
    p.poly([(cx, cy - r), (cx + r * 0.25, cy - r * 0.25), (cx + r, cy),
            (cx + r * 0.25, cy + r * 0.25), (cx, cy + r),
            (cx - r * 0.25, cy + r * 0.25), (cx - r, cy),
            (cx - r * 0.25, cy - r * 0.25)], fill, outline=None)


def cabin(p):
    p.rect(0, 0, W, H, WALL)
    # wall panels + rivets
    for x in (170, 1024):
        p.line([(x, 0), (x, H)], WALL_D, 5)
    p.line([(0, 880), (W, 880)], WALL_D, 5)
    p.rect(0, 880, W, H, WALL_D)
    for i in range(9):  # hazard stripe along the bottom, no lettering
        x = i * 128
        p.poly([(x, H), (x + 64, 880), (x + 128, 880), (x + 64, H)],
               GOLD if i % 2 == 0 else WALL_D, outline=None)
    for x, y in [(40, 40), (130, 40), (40, 840), (130, 840), (980, 840), (980, 560)]:
        p.ell(x - 9, y - 9, x + 9, y + 9, STEEL_D, w=3)
    # control panel, far left, blinking-looking dots and a lever
    p.rrect(28, 300, 150, 560, 18, PANEL, w=6)
    for i, c in enumerate([RED, GOLD, GREEN, TEAL, RED, GREEN]):
        x = 62 + (i % 2) * 52
        y = 345 + (i // 2) * 52
        p.ell(x - 15, y - 15, x + 15, y + 15, c, w=4)
    p.line([(88, 540), (118, 478)], STEEL, 12)
    p.ell(100, 452, 138, 490, RED, w=4)
    # small porthole top-left with stars
    p.ell(36, 64, 196, 224, SPACE, w=10)
    p.ell(36, 64, 196, 224, None, STEEL, 10)
    for x, y, r in [(84, 110, 5), (140, 92, 4), (112, 168, 4), (158, 150, 5)]:
        star(p, x, y, r * 2.2)


def window_earth(p):
    # big round window, right side, Earth filling the lower half
    p.ell(548, 52, 992, 496, SPACE, w=8)
    # clip Earth to the window by drawing on its own layer
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    q = Pen(ImageDraw.Draw(layer))
    q.ell(500, 300, 1040, 760, EARTH, outline=None)
    q.ell(560, 380, 740, 500, LAND, outline=None)
    q.ell(760, 340, 930, 470, LAND, outline=None)
    q.ell(660, 470, 850, 570, LAND, outline=None)
    for x, y, rx, ry in [(650, 368, 58, 17), (845, 428, 72, 19),
                         (725, 505, 64, 16), (895, 338, 46, 14), (770, 378, 40, 12)]:
        q.ell(x - rx, y - ry, x + rx, y + ry, CLOUD, outline=None)
    q.arc(500, 300, 1040, 760, 180, 360, CLOUD, 10)
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).ellipse(b(548, 52, 992, 496), fill=255)
    layer.putalpha(mask)
    p.d._image.paste(Image.alpha_composite(
        Image.new("RGBA", layer.size, (0, 0, 0, 0)), layer), (0, 0), layer)
    for x, y, r in [(620, 130, 6), (720, 92, 5), (850, 120, 7),
                    (930, 210, 5), (660, 220, 4), (790, 180, 4)]:
        star(p, x, y, r * 2.4)
    p.ell(548, 52, 992, 496, None, STEEL, 22)
    p.ell(548, 52, 992, 496, None, INK, 5)
    for i in range(8):  # bolts around the frame
        a = i * math.pi / 4 + 0.39
        x, y = 770 + 222 * math.cos(a), 274 + 222 * math.sin(a)
        p.ell(x - 10, y - 10, x + 10, y + 10, STEEL_D, w=3)


def floating_food(p):
    # broth droplets drifting as perfect spheres
    for x, y, r in [(205, 715, 13), (905, 600, 16),
                    (620, 150, 12), (955, 720, 12), (120, 790, 11)]:
        p.ell(x - r, y - r, x + r, y + r, BROTH, w=4)
        p.ell(x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15, CLOUD, outline=None)
    # halved egg floating top-left of the cup
    p.ell(64, 592, 154, 664, EGG_W, w=5)
    p.ell(94, 610, 130, 646, YOLK, w=4)
    # narutomaki slice with its pink swirl
    p.ell(880, 500, 950, 570, EGG_W, w=5)
    p.arc(898, 516, 934, 552, 0, 300, PINK, 9)
    p.ell(908, 526, 924, 542, PINK, outline=None)
    # green-onion rings
    for x, y in [(240, 600), (700, 430), (930, 640), (560, 820)]:
        p.ell(x - 17, y - 17, x + 17, y + 17, None, GREEN, 9)


def ramen_cup(p):
    # tilted instant-ramen cup, lower right, noodles mounding out
    p.poly([(672, 648), (912, 612), (872, 842), (700, 862)], RED, w=7)
    p.poly([(672, 648), (912, 612), (904, 672), (680, 706)], CREAM, w=5)
    p.poly([(692, 760), (888, 730), (880, 786), (696, 812)], GOLD, outline=None)
    # plain round label patch, no lettering
    p.ell(748, 700, 838, 786, CREAM, w=5)
    p.arc(762, 714, 824, 772, 200, 340, RED, 8)
    p.ell(782, 726, 804, 748, RED, outline=None)
    # broth surface + noodle mound
    p.ell(664, 596, 920, 676, BROTH, w=7)
    p.ell(700, 584, 884, 656, NOODLE, w=5)
    for i in range(5):
        y = 602 + i * 12
        p.wave(716, y, 868, y - 6, 7, 3, NOODLE_D if i % 2 else NOODLE, 8, phase=i)
    # steam curls that have given up on rising and just float
    p.wave(730, 560, 716, 492, 14, 1.6, CLOUD, 9)
    p.wave(842, 548, 856, 484, 14, 1.6, CLOUD, 9, phase=2.0)


def noodles_to_mouth(p):
    # the slurp: several strands from the cup mound up into the mouth,
    # plus the bundle pinched in the chopsticks
    for dx, amp, ph in [(-20, 9, 0.0), (0, 12, 1.6), (20, 9, 3.2)]:
        p.wave(742 + dx, 612, 452 + dx // 2, 470, amp, 1.7,
               NOODLE if dx == 0 else NOODLE_D, 10, phase=ph)
    # chopsticks from the paw to the bundle
    p.line([(648, 612), (806, 512)], (146, 92, 52), 13)
    p.line([(662, 640), (820, 548)], (120, 72, 40), 13)
    # noodle bundle hanging off the chopstick tips
    for dx in (-14, 0, 14):
        p.wave(806 + dx, 528, 796 + dx, 606, 6, 1.4, NOODLE, 9, phase=dx)


def corgi(p):
    # backpack + tether cord curling away
    p.rrect(196, 520, 330, 780, 34, STEEL, w=7)
    p.rrect(222, 556, 304, 640, 16, TEAL, w=5)
    p.ell(242, 668, 284, 710, GOLD, w=4)
    p.wave(220, 780, 120, 900, 42, 1.6, STEEL_D, 11)
    # fluffy tail nub poking out of the suit, left
    p.ell(224, 748, 316, 832, CREAM, w=6)
    # short legs paddling, orange boots with paw pads
    p.line([(360, 800), (300, 892)], WHITE, 74)
    p.line([(500, 800), (566, 886)], WHITE, 74)
    p.ell(228, 858, 368, 946, ORANGE, w=7)
    p.ell(506, 850, 646, 938, ORANGE, w=7)
    for cx, cy in [(298, 902), (576, 894)]:
        p.ell(cx - 26, cy - 16, cx + 26, cy + 20, CREAM, w=4)
        for dx in (-34, 0, 34):
            p.ell(cx + dx - 11, cy - 40, cx + dx + 11, cy - 18, CREAM, w=3)
    # suit torso
    p.ell(258, 492, 588, 856, WHITE, w=8)
    p.ell(330, 600, 520, 820, SUIT_SH, outline=None)
    # chest control panel: coloured buttons, a gauge, no lettering
    p.rrect(356, 622, 500, 726, 18, STEEL, w=6)
    for i, c in enumerate([RED, GOLD, GREEN]):
        x = 392 + i * 44
        p.ell(x - 15, 640, x + 15, 670, c, w=4)
    p.ell(452, 680, 492, 720, CREAM, w=4)
    p.line([(472, 700), (486, 688)], RED, 6)
    p.rrect(372, 688, 432, 710, 8, TEAL, w=4)
    # belt + mission patch (plain shapes only)
    p.arc(286, 640, 562, 880, 25, 155, ORANGE, 30)
    p.rrect(398, 736, 452, 782, 10, GOLD, w=5)
    p.ell(288, 540, 344, 596, RED, w=5)
    star(p, 316, 568, 17, CLOUD)
    # left arm floating up in a wave
    p.line([(300, 580), (196, 478)], WHITE, 68)
    p.ell(150, 420, 244, 514, CORGI, w=7)
    for dx in (-26, 0, 26):
        p.ell(197 + dx - 12, 436, 197 + dx + 12, 462, CREAM, w=3)
    p.ell(178, 466, 216, 500, PINK, w=3)
    # right arm reaching to the chopsticks
    p.line([(540, 610), (648, 624)], WHITE, 68)
    p.ell(612, 584, 700, 668, CORGI, w=7)
    for x in (636, 660, 682):
        p.arc(x - 13, 592, x + 13, 628, 300, 70, INK, 4)
    # head: big pointed corgi ears inside the helmet
    p.poly([(276, 330), (288, 152), (396, 240)], CORGI, w=7)
    p.poly([(496, 240), (584, 152), (592, 336)], CORGI, w=7)
    p.poly([(300, 300), (306, 202), (368, 254)], PINK, outline=None)
    p.poly([(514, 254), (562, 202), (570, 302)], PINK, outline=None)
    p.ell(252, 226, 612, 560, CORGI, w=8)
    # white blaze + muzzle
    p.poly([(396, 238), (468, 238), (492, 430), (372, 430)], CREAM, outline=None)
    p.ell(348, 386, 536, 540, CREAM, w=5)
    # nose
    p.ell(404, 396, 476, 448, INK, outline=None)
    p.ell(420, 404, 448, 422, CLOUD, outline=None)
    # open slurping mouth around the noodle strands, tongue out
    p.ell(402, 452, 486, 532, (120, 44, 52), w=6)
    p.rrect(420, 496, 472, 556, 22, TONGUE, w=5)
    p.line([(446, 514), (446, 542)], (204, 76, 96), 5)
    # happy eyes squeezed toward the noodles, raised brows
    p.arc(306, 330, 386, 398, 195, 345, INK, 11)
    p.arc(486, 330, 566, 398, 195, 345, INK, 11)
    p.arc(302, 300, 390, 356, 205, 335, CORGI_D, 9)
    p.arc(482, 300, 570, 356, 205, 335, CORGI_D, 9)
    # rosy cheeks + forehead freckles
    p.ell(282, 420, 348, 466, PINK, outline=None)
    p.ell(524, 420, 590, 466, PINK, outline=None)
    for x, y in [(410, 300), (440, 288), (466, 302)]:
        p.ell(x - 6, y - 6, x + 6, y + 6, CORGI_D, outline=None)
    # helmet bubble over the head, with a glass highlight
    p.ell(196, 84, 668, 584, None, STEEL, 14)
    p.arc(236, 118, 628, 540, 150, 235, CLOUD, 16)
    p.arc(252, 140, 600, 520, 158, 205, CLOUD, 9)
    # helmet collar ring where bubble meets suit
    p.arc(268, 430, 596, 640, 20, 160, STEEL_D, 26)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))
    cabin(p)
    window_earth(p)
    floating_food(p)
    corgi(p)
    ramen_cup(p)
    noodles_to_mouth(p)
    # redraw the gripping paw over the chopstick handles
    p.ell(612, 584, 700, 668, CORGI, w=7)
    for x in (636, 660, 682):
        p.arc(x - 13, 592, x + 13, 628, 300, 70, INK, 4)
    star(p, 150, 250, 18, GOLD)
    star(p, 940, 820, 16, GOLD)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    draw().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()

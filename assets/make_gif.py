"""Draws assets/job-buddy.gif: a bunny types, and the application flies off as a paper plane.
Run: uv run --with pillow assets/make_gif.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, S, N, MS = 360, 200, 4, 64, 60  # size, supersampling, frames, ms per frame
BG, DESK, INK, FUR, PINK, ROSE = "#FFF1F4", "#F3D3B3", "#5A4658", "#FFFFFF", "#FFC2D1", "#FF8FAB"
SKY, MINT = "#A9C9FF", "#5CC79B"

def span(f, a, b):
    t = min(max((f - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)

class Pen:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), BG); self.d = ImageDraw.Draw(self.im)
    def shape(self, pts, c, w=2.5):
        pts = [(x * S, y * S) for x, y in pts]
        self.d.polygon(pts, fill=c)
        if w: self.d.line(pts + pts[:2], fill=INK, width=int(w * S), joint="curve")
    def oval(self, x, y, rx, ry, c, w=0, turn=0):
        a, b = math.cos(turn), math.sin(turn)
        ring = [(rx * math.cos(i * math.pi / 45), ry * math.sin(i * math.pi / 45)) for i in range(90)]
        self.shape([(x + u * a - v * b, y + u * b + v * a) for u, v in ring], c, w)
    def line(self, pts, c=INK, w=2.5):
        self.d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint="curve")
        for x, y in (pts[0], pts[-1]): self.oval(x, y, w / 2, w / 2, c)
    def box(self, x0, y0, x1, y1, c, r, w=2.5):
        self.d.rounded_rectangle([v * S for v in (x0, y0, x1, y1)], r * S, fill=c, outline=INK if w else None, width=int(w * S))
    def heart(self, x, y, k, c):
        self.shape([(x + k * 16 * math.sin(t) ** 3 / 16, y - k * (13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)) / 16)
                    for t in (i * math.pi / 30 for i in range(60))], c, 0)
    def text(self, x, y, s, size):
        self.d.text((x * S, y * S), s, font=ImageFont.load_default(size * S), fill=INK, anchor="mm", stroke_width=S // 3, stroke_fill=INK)

def route(t):
    """Up from the laptop, one loop, then away to the top right."""
    a = 2 * math.pi * min(max((t - .3) / .4, 0), 1)
    return 226 + 170 * t + 24 * math.sin(a), 112 - 88 * t - 24 * (1 - math.cos(a)) * .8

def plane(p, t):
    for i in range(1, 9):
        if t - i * .035 > 0: x, y = route(t - i * .035); p.oval(x, y, 1.6, 1.6, SKY)
    (x, y), (x2, y2) = route(t), route(t + .01)
    a = math.atan2(y2 - y, x2 - x); c, s = math.cos(a), math.sin(a)
    at = lambda pts: [(x + u * c - v * s, y + u * s + v * c) for u, v in pts]
    p.shape(at([(16, 0), (-12, -11), (-6, 0)]), "white", 2)
    p.shape(at([(16, 0), (-6, 0), (-12, 9)]), "#DCE9FF", 2)

def bunny(p, f, happy):
    cx, hop = 180, abs(math.sin((f - 34) * math.pi / 7)) * 9 if happy else 0
    y = 98 - hop + (0 if happy else math.sin(f * math.pi / 4) * 1.2)
    perk = span(f, 28, 34) * (1 - span(f, 58, 63))
    for side in (-1, 1):  # ears: one flops over until the plane takes off
        lean = side * (.16 + (0 if side < 0 else .75 * (1 - perk))) + math.sin(f * math.pi / 8) * .05
        bx, by = cx + side * 20, y - 27
        ex, ey = bx + 25 * math.sin(lean), by - 25 * math.cos(lean)
        p.oval(ex, ey, 11, 30, FUR, 2.5, lean); p.oval(ex, ey + 2, 5, 20, PINK, 0, lean)
    p.oval(cx, y + 52, 36, 30, FUR, 2.5)
    p.oval(cx, y, 49, 38, FUR, 2.5)
    for side in (-1, 1):
        ex = cx + side * 20
        if happy: p.line([(ex + 7 * math.cos(q), y + 7 - 7 * math.sin(q)) for q in (i * math.pi / 8 for i in range(9))], w=3)
        elif f in (14, 15): p.line([(ex - 6, y + 5), (ex + 6, y + 5)], w=3)
        else:
            p.oval(ex, y + 4, 6.5, 8, INK); p.oval(ex + 2, y + 1, 2.6, 2.8, "white"); p.oval(ex - 2, y + 7.5, 1.4, 1.4, "white")
        p.oval(cx + side * 34, y + 15, 7, 4.5, PINK)
    p.oval(cx, y + 11, 3, 2.2, ROSE)
    if happy: p.oval(cx, y + 18, 4.5, 4.5, ROSE, 2)
    else:
        for side in (-1, 1): p.line([(cx + side * (4 - 4 * math.cos(q)), y + 14 + 4 * math.sin(q)) for q in (i * math.pi / 6 for i in range(7))], w=2)
    return y

def frame(f):
    p, happy = Pen(), 34 <= f < 58
    for i, (x, y) in enumerate(((38, 34), (318, 118), (84, 112), (300, 40), (128, 22))):
        r = 1.6 + .9 * math.sin(f * math.pi / 16 + i * 1.7); p.oval(x, y, r, r, "#FFD6E0")
    y = bunny(p, f, happy)
    p.d.rectangle([0, 166 * S, W * S, H * S], fill=DESK); p.line([(-5, 166), (W + 5, 166)])
    p.box(146, 124, 214, 166, "#C9D8FF", 7); p.box(136, 163, 224, 171, "#B3C6FA", 4)
    p.heart(180, 145, 8 + (2 * math.sin(math.pi * span(f, 24, 32))), ROSE)
    for side in (-1, 1):
        tap = 4 * max(0, side * math.sin(f * math.pi / 2 + .4)) if f < 28 or f >= 60 else 0
        if happy: p.oval(180 + side * 53, y + 26, 9, 11, FUR, 2.5, side * .6)
        else: p.oval(180 + side * 45, 160 - tap, 10, 8, FUR, 2.5)
    p.oval(68, 168, 17, 4, "#E2BB95"); p.box(56, 146, 80, 169, "#BFE8D4", 5)  # mug
    p.line([(56, 152), (49, 154), (49, 161), (56, 163)])
    for i in (0, 1): p.line([(64 + i * 8 + 2 * math.sin(k + f * math.pi / 8), 141 - k * 3) for k in range(4)], "#F2C9D3", 2)
    if 28 <= f < 52: plane(p, (f - 28) / 23)
    if happy:
        for i, (hx, d) in enumerate(((116, 0), (244, 3), (102, 8), (256, 11))):
            t = (f - 35 - d) / 12
            if 0 < t < 1: p.heart(hx + 3 * math.sin(t * 6), 84 - 40 * t, 8 * math.sin(math.pi * t), (ROSE, PINK)[i % 2])
    k = span(f, 38, 42) * (1 - span(f, 58, 61))
    if k > .05:
        w, h = 39 * k, 14 * k
        p.box(62 - w, 70 - h, 62 + w, 70 + h, "white", h)
        if k > .9:
            p.oval(38, 70, 8, 8, MINT); p.line([(34.5, 70), (37, 73), (42, 67)], "white", 2.2); p.text(71, 70, "Sent!", 14)
    return p.im.resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    ims = [frame(f) for f in range(N)]
    # one shared palette, so colours don't flicker between frames
    sheet = Image.new("RGB", (W, H * 4))
    for i, f in enumerate((5, 32, 41, 48)): sheet.paste(ims[f], (0, H * i))
    pal = sheet.quantize(128, dither=Image.Dither.NONE)
    out = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in ims]
    dest = Path(__file__).with_name("job-buddy.gif")
    out[0].save(dest, save_all=True, append_images=out[1:], duration=MS, loop=0, optimize=True)
    print(dest.name, dest.stat().st_size // 1024, "KB")

"""Draws assets/job-buddy.gif. Run: uv run --with pillow assets/make_gif.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, S, N, MS = 640, 300, 3, 72, 50  # size, supersampling, frames, ms per frame
SKY, GROUND, INK = "#EAF4FF", "#BFE3C6", "#26324A"
BODY, BELLY, CHEEK = "#6C7BFF", "#DDE1FF", "#FF9DB5"
FLOOR = 238

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def span(f, a, b): return ease((f - a) / (b - a))
def font(size):
    try: return ImageFont.load_default(size * S)
    except TypeError: return ImageFont.load_default()

class Pen:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), SKY); self.d = ImageDraw.Draw(self.im)
    def _s(self, pts): return [v * S for v in pts]
    def oval(self, x, y, rx, ry, c, line=0): self.d.ellipse(self._s((x-rx, y-ry, x+rx, y+ry)), fill=c, outline=INK if line else None, width=line * S)
    def box(self, x0, y0, x1, y1, c, r=0, line=3): self.d.rounded_rectangle(self._s((x0, y0, x1, y1)), r * S, fill=c, outline=INK if line else None, width=line * S)
    def path(self, pts, c=INK, w=3):
        self.d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint="curve")
        for x, y in (pts[0], pts[-1]): self.oval(x, y, w / 2, w / 2, c)
    def poly(self, pts, c): self.d.polygon([(x * S, y * S) for x, y in pts], fill=c)
    def text(self, x, y, s, size, c=INK): self.d.text((x * S, y * S), s, font=font(size), fill=c, anchor="mm", stroke_width=S // 2, stroke_fill=c)

def letter(p, x, y, k=1.0):
    w, h = 27 * k, 18 * k
    p.box(x-w, y-h, x+w, y+h, "white", 4)
    p.path([(x-w+3, y-h+3), (x, y+3*k), (x+w-3, y-h+3)], w=2.5)
    p.oval(x, y+3*k, 5*k, 5*k, CHEEK)

def buddy(p, x, hop, squash, arm, happy, blink, step):
    """A round little creature with an antenna. x, hop: position. arm: 0 holding, 1 reaching out."""
    rx, ry = 40 * (1 + squash), 40 * (1 - squash)
    y = FLOOR - 8 - ry - hop
    p.oval(x, FLOOR + 3, 36 - hop * .3, 6, "#9FCFAA")
    for side in (-1, 1): p.oval(x + side * 17 + side * step * 5, FLOOR - 5 - hop - max(0, side * step) * 5, 11, 7, INK)
    sway = 5 * math.sin(step * 2)
    p.path([(x, y - ry + 4), (x + sway / 2, y - ry - 10), (x + sway, y - ry - 19)])
    p.oval(x + sway, y - ry - 21, 7, 7, "#FFC94D", 3)
    p.path([(x - rx + 5, y + 4), (x - rx - 9, y + (-16 if happy else 16))], BODY, 11)
    p.oval(x, y, rx, ry, BODY, 3)
    p.oval(x + 5, y + 13, rx * .62, ry * .5, BELLY)
    for ex in (x - 5, x + 20):
        if happy: p.path([(ex - 6, y - 7), (ex - 3, y - 12), (ex + 3, y - 12), (ex + 6, y - 7)])
        elif blink: p.path([(ex - 5, y - 9), (ex + 5, y - 9)])
        else: p.oval(ex, y - 9, 5, 7, INK); p.oval(ex + 1.5, y - 12, 2, 2, "white")
    for cx in (x - 15, x + 30): p.oval(cx, y + 2, 5, 3.5, CHEEK)
    p.path([(x + 3, y + 2), (x + 6, y + 6), (x + 10, y + 6), (x + 13, y + 2)], w=2.5)
    hand = (x + rx + 6 + 16 * arm, y + 12 - 14 * arm - (22 if happy else 0))
    p.path([(x + rx - 8, y + 9), hand], BODY, 11)
    return hand

def mailbox(p, flag, gulp):
    x, top = 520, 132 - gulp * 4
    p.box(x - 7, 190, x + 7, FLOOR + 2, "#B98A5E", 2)
    p.box(x - 48 - gulp * 4, top, x + 52 + gulp * 4, 196, "#FF7A6B", 26)
    p.box(x - 40, top + 22, x - 2, top + 31, INK, 4, 0)
    p.text(x + 24, top + 42, "JOBS", 13, "white")
    fy = top + 12 - 30 * flag
    p.path([(x + 45, top + 20), (x + 45, fy)], w=4)
    p.poly([(x + 45, fy - 2), (x + 66, fy + 6), (x + 45, fy + 14)], "#FFC94D")

def frame(f):
    p = Pen()
    for cx, cy, k in ((110 + f * .35, 60, 1), (350 + f * .2, 40, .75)):
        for dx, r in ((-20, 13), (0, 19), (21, 14)): p.oval(cx + dx * k, cy, r * k * 1.25, r * k, "white")
    p.d.rectangle([0, (FLOOR - 8) * S, W * S, H * S], fill=GROUND)
    for gx in range(24, W, 78): p.path([(gx, 268), (gx + 4, 259), (gx + 8, 268)], "#8CC79A", 2.5)

    walk, reach, fly = span(f, 0, 30), span(f, 30, 36), span(f, 36, 46)
    sent = f >= 46
    x = -60 + 430 * walk
    moving = f < 30
    step = math.sin(f * .85) if moving else 0
    hop = abs(math.sin(f * .85)) * 9 if moving else (abs(math.sin((f - 46) * math.pi / 8)) * 26 if 46 <= f < 62 else 0)
    squash = 0 if hop > 3 else .05
    gulp = math.sin(math.pi * min((f - 46) / 5, 1)) if sent else 0
    mailbox(p, span(f, 47, 52), gulp)
    if 36 <= f < 46:  # letter arcs over and shrinks into the slot
        letter(p, 440 + 59 * fly, 176 - 18 * fly - 60 * math.sin(math.pi * fly), 1 - .8 * fly)
    hand = buddy(p, x, hop, squash, reach * (0 if sent else 1), sent, f in (12, 13, 33), step)
    if f < 36: letter(p, hand[0] + 12, hand[1] - 4)
    if sent:
        up = span(f, 46, 54)
        for i, (dx, dy) in enumerate(((-62, -30), (-34, -62), (72, -44), (84, -8), (-74, 4))):
            r = 5 * math.sin(math.pi * min((f - 45) / 18, 1))
            if r > .5: p.oval(520 + dx * up, 150 + dy * up, r, r, ("#FFC94D", CHEEK, BODY)[i % 3])
        k = up * (1 - span(f, 67, 71))
        if k > .15:
            y = 78 - 14 * up
            p.box(446, y - 19, 594, y + 19, "white", 19)
            p.oval(468, y, 11, 11, "#35B77A"); p.path([(463, y), (467, y + 4), (474, y - 5)], "white", 3)
            p.text(536, y, "Sent!", 19)
    return p.im.resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    ims = [frame(f) for f in range(N)]
    # one shared palette, so colours don't flicker between frames
    sheet = Image.new("RGB", (W, H * 4))
    for i, f in enumerate((5, 33, 41, 56)): sheet.paste(ims[f], (0, H * i))
    pal = sheet.quantize(96, dither=Image.Dither.NONE)
    out = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in ims]
    times = [MS] * N; times[60] = 700
    dest = Path(__file__).with_name("job-buddy.gif")
    out[0].save(dest, save_all=True, append_images=out[1:], duration=times, loop=0, optimize=True)
    print(dest, dest.stat().st_size // 1024, "KB")

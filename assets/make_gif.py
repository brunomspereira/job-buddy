"""Draws assets/job-buddy.gif: one line becomes a CV, a paper plane, then a tick.
Run: uv run --with pillow assets/make_gif.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

W, H, S, MS, M = 420, 170, 4, 40, 420  # size, supersampling, ms per frame, points in the line
PAPER, INK = (246, 245, 241), (31, 42, 48)
SAGE, BLUE, SAND = (190, 214, 200), (188, 207, 228), (233, 214, 180)

def ease(t): t = min(max(t, 0), 1); return t * t * t * (t * (6 * t - 15) + 10)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

def curve(pts, n=24):
    """Smooth line through pts (Catmull-Rom)."""
    q, out = [pts[0]] + pts + [pts[-1]], []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in (i / n for i in range(n)):
            out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (3*b[k]-a[k]-3*c[k]+d[k])*t**3) for k in (0, 1)))
    return out + [pts[-1]]

def even(pts, n=M):
    """n points spaced evenly along pts, so every shape can morph into every other."""
    d = [0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        want = d[-1] * i / (n - 1)
        while j < len(d) - 2 and d[j + 1] < want: j += 1
        out.append(mix(pts[j], pts[j + 1], (want - d[j]) / ((d[j + 1] - d[j]) or 1)))
    return out

def rounded(corners, r=5):
    out = []
    for a, b, c in zip(corners, corners[1:], corners[2:]):
        p, q = mix(b, a, min(r / math.dist(a, b), .5)), mix(b, c, min(r / math.dist(b, c), .5))
        out += [mix(mix(p, b, t), mix(b, q, t), t) for t in (i / 8 for i in range(9))]
    return [corners[0]] + out + [corners[-1]]

def wave():
    return even(curve([(-30, 96), (40, 78), (110, 98), (172, 92), (222, 62), (206, 42), (186, 62), (222, 96), (290, 84), (360, 98), (450, 80)]))
def page():
    text = curve([(190, 62), (212, 60), (230, 63), (232, 71), (212, 73), (192, 74), (190, 82), (208, 86), (228, 84), (233, 92), (214, 97), (194, 98), (196, 110), (222, 112)])
    return even(text + rounded([(222, 112), (246, 112), (246, 130), (174, 130), (174, 36), (228, 36), (246, 54), (246, 112)]))
def plane(bob):
    x, y = 292, 62 + bob
    body = [(-44, 6), (44, -28), (6, 40), (-12, 16), (44, -28), (-12, 16), (-10, 38), (0, 28)]
    trail = curve([(-30, 112), (40, 128), (104, 112), (138, 82), (118, 62), (102, 84), (136, 118), (192, 112), (x - 44, y + 6)])
    return even(trail, M * 45 // 100) + even(rounded([(x + u, y + v) for u, v in body], 2), M - M * 45 // 100)
def tick():
    cx, cy, r = 210, 84, 44
    ring = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in (-.86 + i * 2 * math.pi / 120 for i in range(121))]
    return even(rounded([(190, 85), (204, 99), ring[0]], 3) + ring)

# frame each morph starts, frame it ends, shape, blob centre, blob size, blob colour
KEYS = [(0, 26, page, (218, 88), 58, SAGE), (38, 64, plane, (292, 74), 50, BLUE), (78, 104, tick, (206, 90), 56, SAND), (120, 146, wave, (210, 86), 40, SAGE)]
N = KEYS[-1][1]

def shape(k, f): return plane(3 * math.sin((f - 38) * math.pi / 20)) if k is plane else k()

def frame(f):
    i = max(n for n, k in enumerate(KEYS) if k[0] <= f)
    a, b = KEYS[i - 1], KEYS[i]
    t = (f - b[0]) / (b[1] - b[0])
    # the front of the line leads and the rest follows, which is what makes it flow
    line = [mix(p, q, ease(t * 1.45 - .45 * n / M)) for n, (p, q) in enumerate(zip(shape(a[2], f), shape(b[2], f)))]
    im = Image.new("RGB", (W * S, H * S), PAPER); d = ImageDraw.Draw(im)
    e, spin = ease(t), 2 * math.pi * f / N
    (cx, cy), r, col = mix(a[3], b[3], e), a[4] + (b[4] - a[4]) * e, tuple(round(v) for v in mix(a[5], b[5], e))
    blob = []
    for q in (j * math.pi / 90 for j in range(180)):
        rr = r * (1 + .10 * math.sin(2 * q + spin) + .06 * math.sin(3 * q - 2 * spin))
        blob.append(((cx + rr * 1.12 * math.cos(q)) * S, (cy + rr * .92 * math.sin(q)) * S))
    d.polygon(blob, fill=col)
    w = 1.45 * S
    d.line([(x * S, y * S) for x, y in line], fill=INK, width=round(2 * w), joint="curve")
    for x, y in line: d.ellipse([x * S - w, y * S - w, x * S + w, y * S + w], fill=INK)
    return im.resize((W, H), Image.LANCZOS)

if __name__ == "__main__":
    ims = [frame(f) for f in range(N)]
    # one shared palette, so colours don't flicker between frames
    pick = range(0, N, 12); sheet = Image.new("RGB", (W, H * len(pick)))
    for i, f in enumerate(pick): sheet.paste(ims[f], (0, H * i))
    pal = sheet.quantize(64, dither=Image.Dither.NONE)
    out = [i.quantize(palette=pal, dither=Image.Dither.NONE) for i in ims]
    dest = Path(__file__).with_name("job-buddy.gif")
    out[0].save(dest, save_all=True, append_images=out[1:], duration=MS, loop=0, optimize=True)
    print(dest.name, dest.stat().st_size // 1024, "KB", N, "frames")

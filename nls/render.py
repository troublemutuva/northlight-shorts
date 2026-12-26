"""Render a vertical Northlight Brief Short (1080x1920, 30 fps) from a script JSON."""
import math
import os
import random
import subprocess
from datetime import datetime

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import tts

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = {k: os.path.join(ROOT, "assets", "fonts", f"Poppins-{k}.ttf") for k in ("Bold", "Medium")}
LOGO = os.path.join(ROOT, "assets", "logo.png")
LEAD, TAIL = 0.25, 0.45


def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


TEAL, BLUE, PURP, PINK, GOLD = map(hexc, ("#00F5C4", "#00D1FF", "#B14DFF", "#FF3D9A", "#FFB800"))
RED, WHITE, SOFT = hexc("#FF3B3B"), (255, 255, 255), (210, 215, 255)
GRAD = [(0, TEAL), (0.45, BLUE), (0.75, PURP), (1, PINK)]
SKY = [(0, hexc("#0B0530")), (0.55, hexc("#1A0B4F")), (1, hexc("#3B0F6B"))]
ACCENTS = [PINK, GOLD, BLUE, PURP, TEAL]
_fc = {}


def F(kind, size):
    key = (kind, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FONT[kind], size)
    return _fc[key]


# ---------------- drawing helpers ----------------
def grad(w, h, stops, vertical=True):
    t = np.linspace(0, 1, h if vertical else w)
    cols = np.zeros((len(t), 3))
    for i in range(len(stops) - 1):
        (p0, c0), (p1, c1) = stops[i], stops[i + 1]
        m = (t >= p0) & (t <= p1)
        u = ((t[m] - p0) / (p1 - p0))[:, None]
        cols[m] = np.array(c0) * (1 - u) + np.array(c1) * u
    arr = cols[:, None, :].repeat(w, 1) if vertical else cols[None, :, :].repeat(h, 0)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def text_w(text, font):
    b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def fit(text, size, max_w=960, kind="Bold", min_size=36):
    while size > min_size and text_w(text, F(kind, size)) > max_w:
        size -= 4
    return F(kind, size)


def text_sprite(text, font, fill=WHITE, glow=None, glow_r=14, gradient=None):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=font)
    pad = 40
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - x0, pad - y0), text, font=font, fill=255)
    if glow:
        g = Image.new("RGBA", (w, h), glow + (0,))
        g.putalpha(mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(glow_r)).point(lambda v: int(v * 0.85)))
        img.alpha_composite(g)
    fill_img = grad(w, h, gradient, vertical=False) if gradient else Image.new("RGBA", (w, h), fill + (255,))
    fill_img.putalpha(mask)
    img.alpha_composite(fill_img)
    return img


def pill(text, font, bg, fg=WHITE, padx=34, pady=16, outline=None, glow=True):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=font)
    pad = 30
    w, h = x1 - x0 + 2 * padx + 2 * pad, y1 - y0 + 2 * pady + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    box, r = (pad, pad, w - pad, h - pad), (h - 2 * pad) // 2
    if glow and bg is not None:
        g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle(box, radius=r, fill=bg + (200,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=r, fill=(bg + (255,)) if bg else None, outline=outline, width=4 if outline else 0)
    d.text((pad + padx - x0, pad + pady - y0), text, font=font, fill=fg)
    return img


def card(lines, width=820, accent=TEAL, badge=None):
    pad = 36
    dd = ImageDraw.Draw(Image.new("L", (1, 1)))
    hs = [(dd.textbbox((0, 0), t, font=f)[3] - dd.textbbox((0, 0), t, font=f)[1], dd.textbbox((0, 0), t, font=f)[1]) for t, f, _ in lines]
    inner = sum(h for h, _ in hs) + 18 * (len(lines) - 1)
    w, h = width + 2 * pad, inner + 88 + 2 * pad
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((pad, pad, w - pad, h - pad), 34, fill=accent + (110,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((pad, pad, w - pad, h - pad), 34, fill=(18, 10, 52, 235), outline=accent + (255,), width=3)
    d.rounded_rectangle((pad + 22, pad + 30, pad + 32, h - pad - 30), 5, fill=accent + (255,))
    x = pad + 64
    if badge:
        r = 46
        cy = h // 2
        d.ellipse((x, cy - r, x + 2 * r, cy + r), fill=accent + (255,))
        d.text((x + r, cy + 2), badge, font=F("Bold", 52), fill=(20, 10, 50), anchor="mm")
        x += 2 * r + 28
    y = pad + 44
    for (t, f, c), (hh, off) in zip(lines, hs):
        d.text((x, y - off), t, font=f, fill=c); y += hh + 18
    return img


def round_logo(size):
    logo = Image.open(LOGO).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    logo.putalpha(Image.fromarray(np.minimum(np.array(logo.split()[3]), np.array(m))))
    return logo


# ---------------- background / overlays ----------------
def make_bg():
    bh = H + 400
    bg = grad(W, bh, SKY)
    d = ImageDraw.Draw(bg); rnd = random.Random(11)
    for _ in range(260):
        x, y, r = rnd.random() * W, rnd.random() * bh, rnd.uniform(0.6, 2.6)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(120, 255)))
    layer = Image.new("RGBA", (W // 4, bh // 4), (0, 0, 0, 0))
    for (yf, af, tf, col, ph, fr) in [(0.16, 0.035, 0.07, TEAL, 0.3, 0.8), (0.24, 0.03, 0.05, BLUE, 1.6, 1.1),
                                      (0.33, 0.04, 0.06, PURP, 2.4, 0.7), (0.80, 0.03, 0.06, PINK, 4.0, 0.9),
                                      (0.88, 0.025, 0.05, PURP, 5.2, 1.2)]:
        lw, lh = layer.size
        top, bot = [], []
        for x in range(0, lw + 5, 3):
            u = x / lw
            y = lh * (yf + af * math.sin(2 * math.pi * fr * u + ph))
            th = lh * tf * (0.6 + 0.4 * math.sin(2 * math.pi * 1.4 * u + ph))
            top.append((x, y - th / 2)); bot.append((x, y + th / 2))
        band = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        ImageDraw.Draw(band).polygon(top + bot[::-1], fill=col + (140,))
        layer.alpha_composite(band.filter(ImageFilter.GaussianBlur(15)))
    bg.alpha_composite(layer.resize((W, bh), Image.BILINEAR))
    v = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
    ImageDraw.Draw(v).rectangle((0, int(bh * 0.3), W, int(bh * 0.72)), fill=(8, 4, 30, 120))
    bg.alpha_composite(v.filter(ImageFilter.GaussianBlur(120)))
    return np.array(bg.convert("RGB"))


def make_overlay(category, date_label, sources, breaking):
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(o)
    o.alpha_composite(round_logo(92), (60, 120))
    d.text((170, 132), "NORTHLIGHT BRIEF", font=F("Bold", 40), fill=WHITE)
    d.text((171, 178), f"{category}  •  {date_label}"[:34], font=F("Medium", 26), fill=(190, 200, 255))
    tag = pill("BREAKING" if breaking else "TODAY", F("Bold", 30), RED if breaking else PURP, padx=26, pady=10)
    o.alpha_composite(tag, (W - tag.size[0] - 30, 112))
    src = "Sources: " + ", ".join(sources[:3])
    d.text((W // 2, 1868), src, font=fit(src, 24, 1000, "Medium", 16), fill=(180, 185, 230), anchor="mm")
    return o


def _glow(col, cx):
    g = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((cx // 4 - 130, -110, cx // 4 + 130, 150), fill=col + (230,))
    return g.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR)


class FX:
    def __init__(self, breaking, festive):
        self.breaking, self.festive = breaking, festive
        if breaking:
            self.r, self.b = _glow((255, 30, 40), 60), _glow((40, 110, 255), W - 60)
        rnd = random.Random(7)
        self.snow = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 6), rnd.uniform(60, 160)) for _ in range(140)]

    def draw(self, img, t, strobe=True):
        d = ImageDraw.Draw(img)
        if self.breaking and strobe:
            k = int(t * 8)
            img.alpha_composite(self.b if k % 2 else self.r)
            if k % 4 == 0:
                img.alpha_composite(self.b)
        if self.festive:
            for (x, y, r, sp) in self.snow:
                yy = (y + sp * t) % H; xx = x + 18 * math.sin(t * 1.3 + y)
                d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 170))
            pts = [(x, 255 + 22 * math.sin(x / W * math.pi * 3)) for x in range(0, W + 1, 12)]
            d.line(pts, fill=(30, 60, 40, 255), width=4)
            bulbs = [RED, GOLD, TEAL, BLUE, PINK]
            for k, x in enumerate(range(30, W, 70)):
                y = 269 + 22 * math.sin(x / W * math.pi * 3)
                c = bulbs[k % 5]; lit = (k + int(t * 4)) % 3 != 0
                if lit:
                    d.ellipse((x - 16, y - 12, x + 16, y + 22), fill=c + (90,))
                d.ellipse((x - 9, y - 4, x + 9, y + 16), fill=c + (255 if lit else 120,))


# ---------------- animation ----------------
def ease_out(u):
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


def ease_back(u):
    u = max(0.0, min(1.0, u)); c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


class El:
    def __init__(self, spr, cx, cy, t0, mode="up", dur=0.45, bumps=()):
        self.spr, self.cx, self.cy, self.t0, self.mode, self.dur, self.bumps = spr, cx, cy, t0, mode, dur, bumps

    def draw(self, img, t):
        u = (t - self.t0) / self.dur
        if u < 0:
            return
        e, s, dx, dy, a, sc = ease_out(u), self.spr, 0, 0, min(1, u * 1.6), 1.0
        if self.mode == "up":
            dy = (1 - e) * 70
        elif self.mode == "right":
            dx = (1 - e) * 900
        elif self.mode == "pop":
            sc = max(0.05, ease_back(u))
        elif self.mode == "stamp":
            sc = 1 + 1.4 * (1 - e)
        elif self.mode == "punch":
            a = 1
            for b in self.bumps:
                v = t - b
                if 0 <= v < 0.35:
                    sc = max(sc, 1 + 0.14 * (1 - ease_out(v / 0.35)))
            if t < 0.3:
                sc = max(sc, 1.1 - 0.1 * ease_out(t / 0.3))
        if abs(sc - 1) > 0.005:
            s = s.resize((max(1, int(s.size[0] * sc)), max(1, int(s.size[1] * sc))), Image.BILINEAR)
        if a < 0.999:
            arr = np.array(s); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); s = Image.fromarray(arr)
        img.alpha_composite(s, (int(self.cx - s.size[0] / 2 + dx), int(self.cy - s.size[1] / 2 + dy)))


# ---------------- scenes ----------------
def hook_elements(hook, breaking):
    E = []
    lines = (hook.get("lines") or ["", "", ""])[:3] + [""] * 3
    banner = hook.get("banner", "TODAY").upper()
    E.append(El(pill(banner, fit(banner, 112, 860), RED if breaking else PURP, padx=34, pady=18), W // 2, 430, -1, "punch", bumps=[0.0, 0.6]))
    ys, sizes = [760, 960, 1160], [120, 190, 112]
    styles = [dict(glow=BLUE), dict(gradient=GRAD, glow=PURP, glow_r=26), dict(glow=PINK)]
    for k in range(3):
        if lines[k]:
            E.append(El(text_sprite(lines[k], fit(lines[k], sizes[k]), **styles[k]), W // 2, ys[k], -1, "punch", bumps=[LEAD + 0.05 + 1.3 * k]))
    return E


def scene_elements(sc, dur):
    """Return elements for a scene; times are spread over the narration duration."""
    T = lambda f: LEAD + f * dur
    typ, E = sc.get("type"), []
    kicker = (sc.get("kicker") or "").upper()
    if typ == "headline":
        if kicker:
            E.append(El(pill(kicker, fit(kicker, 40, 800), None, fg=TEAL, outline=TEAL + (255,), glow=False), W // 2, 420, 0, "up"))
        E.append(El(text_sprite(sc.get("big", ""), fit(sc.get("big", ""), 190), gradient=GRAD, glow=BLUE, glow_r=24), W // 2, 640, T(0.02), "pop"))
        if sc.get("sub"):
            E.append(El(text_sprite(sc["sub"], fit(sc["sub"], 110), glow=PURP), W // 2, 840, T(0.2), "up"))
        if sc.get("tag"):
            E.append(El(pill(sc["tag"].upper(), fit(sc["tag"].upper(), 44, 860), PURP), W // 2, 1080, T(0.55), "pop"))
    elif typ == "person":
        if kicker:
            E.append(El(text_sprite(kicker, F("Bold", 52), fill=TEAL, glow=TEAL, glow_r=10), W // 2, 460, 0, "up"))
        E.append(El(text_sprite(sc.get("big", ""), fit(sc.get("big", ""), 118), glow=BLUE), W // 2, 640, T(0.05), "up"))
        if sc.get("sub"):
            E.append(El(text_sprite(sc["sub"], fit(sc["sub"], 64, kind="Medium"), fill=SOFT), W // 2, 790, T(0.2), "up"))
        if sc.get("tag"):
            E.append(El(pill(sc["tag"].upper(), fit(sc["tag"].upper(), 52, 860), RED), W // 2, 1050, T(0.5), "pop"))
    elif typ == "number":
        if kicker:
            E.append(El(text_sprite(kicker, fit(kicker, 56), fill=TEAL, glow=TEAL, glow_r=10), W // 2, 460, 0, "up"))
        E.append(El(text_sprite(sc.get("value", ""), fit(sc.get("value", ""), 280), gradient=GRAD, glow=PINK, glow_r=26), W // 2, 720, T(0.1), "pop", 0.5))
        if sc.get("unit"):
            E.append(El(text_sprite(sc["unit"].upper(), fit(sc["unit"].upper(), 80), glow=PURP), W // 2, 920, T(0.25), "up"))
        if sc.get("sub"):
            E.append(El(text_sprite(sc["sub"], fit(sc["sub"], 54, kind="Medium"), fill=SOFT), W // 2, 1050, T(0.4), "up"))
    elif typ == "cards":
        if kicker:
            E.append(El(text_sprite(kicker, fit(kicker, 80), gradient=GRAD, glow=PURP), W // 2, 400, 0, "up"))
        items = (sc.get("items") or [])[:4]
        step = 230 if len(items) <= 3 else 200
        for k, it in enumerate(items):
            main = it.get("main", "") if isinstance(it, dict) else str(it)
            sub = it.get("sub", "") if isinstance(it, dict) else ""
            lines = [(main, fit(main, 52, 640), WHITE)] + ([(sub, fit(sub, 38, 640, "Medium"), SOFT)] if sub else [])
            E.append(El(card(lines, 820, ACCENTS[k % 5], str(k + 1)), W // 2, 600 + k * step, T(0.05 + k * 0.8 / max(1, len(items))), "right"))
    elif typ == "list":
        if kicker:
            E.append(El(text_sprite(kicker, fit(kicker, 92), gradient=GRAD, glow=PURP), W // 2, 400, 0, "up"))
        items = (sc.get("items") or [])[:5]
        for k, it in enumerate(items):
            E.append(El(card([(str(it), fit(str(it), 48, 700), WHITE)], 820, ACCENTS[k % 5]), W // 2, 570 + k * 155, T(0.05 + k * 0.7 / max(1, len(items))), "right"))
        if sc.get("note"):
            n = sc["note"].upper()
            E.append(El(pill(n, fit(n, 38, 880), (40, 25, 90), outline=WHITE + (255,)), W // 2, 600 + len(items) * 155, T(0.8), "pop"))
    return E


def outro_elements():
    return [El(round_logo(380), W // 2, 640, 0, "pop", 0.5),
            El(text_sprite("NORTHLIGHT BRIEF", F("Bold", 92), gradient=GRAD, glow=BLUE), W // 2, 940, 0.4),
            El(text_sprite("Today's biggest stories in 60 seconds", F("Medium", 44), fill=SOFT), W // 2, 1040, 0.8),
            El(pill("SUBSCRIBE", F("Bold", 70), RED, padx=60, pady=22), W // 2, 1230, 1.2, "pop", 0.5)]


def chunks(line, n=4, maxc=24):
    out, cur = [], []
    for w in line.split():
        if cur and (len(cur) >= n or len(" ".join(cur + [w])) > maxc):
            out.append(" ".join(cur)); cur = []
        cur.append(w)
    if cur:
        out.append(" ".join(cur))
    return out or [""]


def cap_sprite(txt):
    spr = text_sprite(txt, fit(txt, 54, 940))
    bw, bh = spr.size[0] + 10, spr.size[1] - 30
    box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((20, 0, bw - 20, bh), 26, fill=(8, 4, 28, 190))
    box.alpha_composite(spr, (5, -15))
    return box


# ---------------- audio ----------------
def build_audio(voice_files, starts, total, breaking, out):
    SR = 24000
    N = int(total * SR) + SR
    voice = np.zeros(N)
    for f, s in zip(voice_files, starts):
        a, _ = sf.read(f)
        if a.ndim > 1:
            a = a.mean(1)
        i = int((s + LEAD) * SR); voice[i:i + len(a)] += a[: N - i]
    t = np.arange(N) / SR
    bed = sum(amp * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.1 * t)) for f, amp in [(55, .5), (82.4, .3), (110, .25), (130.8, .12)])
    ph = (t % 0.5) / 0.5
    kick = np.sin(2 * np.pi * (50 + 80 * np.exp(-ph * 30)) * ph * 0.5) * np.exp(-ph * 9)
    notes = np.array([220, 261.6, 329.6, 261.6, 196, 246.9, 293.7, 246.9])
    fr = notes[(t // 0.25).astype(int) % 8]
    arp = np.sin(2 * np.pi * fr * t) * np.exp(-((t % 0.25) / 0.25) * 5) * 0.25
    music = 0.18 * bed + 0.55 * kick + arp
    music /= np.abs(music).max()
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same")
    duck = np.convolve(np.where(env > 0.01, 0.35, 1.0), np.ones(4800) / 4800, "same")
    mix = voice + 0.32 * music * duck
    rng = np.random.default_rng(5)
    for s in starts[1:]:
        L = int(0.45 * SR); n = np.convolve(rng.normal(0, 1, L), np.ones(8) / 8, "same")
        a = int(max(0, s - 0.2) * SR); seg = n * np.sin(np.pi * np.arange(L) / L) ** 2 * 0.25
        mix[a:a + L] += seg[: N - a]
    if breaking:
        sl = int(2.6 * SR); ts = np.arange(sl) / SR
        fs = np.where((ts * 2.5) % 1 < 0.5, 960, 770); p = 2 * np.pi * np.cumsum(fs) / SR
        mix[:sl] += (np.sin(p) + 0.3 * np.sin(2 * p)) * np.minimum(1, ts / 0.05) * np.linspace(1, 0, sl) ** 1.5 * 0.22
    mix = mix[: int(total * SR)]
    mix[-SR:] *= np.linspace(1, 0, SR)
    mix /= max(1, np.abs(mix).max() / 0.95)
    sf.write(out, mix, SR)


# ---------------- main render ----------------
def render(script, workdir, out_path, festive=None):
    os.makedirs(workdir, exist_ok=True)
    breaking = bool(script.get("breaking"))
    if festive is None:
        festive = datetime.utcnow().month == 12
    segs = [("hook", script["hook"])] + [("scene", s) for s in script["scenes"]] + [("outro", {"narration": script["outro_narration"]})]
    durs, vfiles = [], []
    for i, (_, s) in enumerate(segs):
        f = os.path.join(workdir, f"v{i}.wav")
        d, _ = tts.say(s["narration"], f)
        durs.append(d); vfiles.append(f)
    frames = [int(round((LEAD + d + TAIL) * FPS)) for d in durs]
    starts = list(np.cumsum([0] + frames[:-1]) / FPS)
    total = sum(frames) / FPS

    bg = make_bg()
    over = make_overlay(script.get("category", "NEWS"), script.get("date_label", ""), script.get("source_names", []), breaking)
    fx = FX(breaking, festive)
    parts = []
    for i, ((kind, s), d, n) in enumerate(zip(segs, durs, frames)):
        els = hook_elements(s, breaking) if kind == "hook" else outro_elements() if kind == "outro" else scene_elements(s, d)
        caps = [cap_sprite(c) for c in chunks(s["narration"])]
        lens = np.cumsum([len(c) + 1 for c in chunks(s["narration"])]); lens = lens / lens[-1]
        path = os.path.join(workdir, f"s{i}.mp4"); tmp = path + ".tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for fnum in range(n):
            t = fnum / FPS; tg = starts[i] + t
            off = int(200 + 160 * math.sin(tg * 0.25))
            img = Image.fromarray(bg[off:off + H]).convert("RGBA")
            if kind == "hook":
                fx.draw(img, t)
            elif kind == "outro":
                fx.draw(img, t, strobe=False)
            for e in els:
                e.draw(img, t)
            img.alpha_composite(over)
            if kind != "outro":
                vt = (t - LEAD) / d
                if 0 <= vt <= 1.05:
                    k = min(int(np.searchsorted(lens, min(vt, 0.999), side="right")), len(caps) - 1)
                    img.alpha_composite(caps[k], ((W - caps[k].size[0]) // 2, 1500))
            if fnum < 6 and i > 0:
                img.alpha_composite(Image.new("RGBA", (W, H), (200, 255, 245, int(150 * (1 - fnum / 6)))))
            p.stdin.write(img.convert("RGB").tobytes())
        p.stdin.close(); p.wait()
        if p.returncode != 0:
            raise RuntimeError(f"ffmpeg failed on scene {i}")
        os.replace(tmp, path); parts.append(path)

    lst = os.path.join(workdir, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(x)}'\n" for x in parts)
    vid = os.path.join(workdir, "v.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    wav = os.path.join(workdir, "mix.wav")
    build_audio(vfiles, starts, total, breaking, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    return total

"""Kiddie-Nursery Rhymes: three toddler Short formats, rendered without any LLM (safe, fixed content).

Formats: animals (guess the hidden animal), count (count objects), colors (name the colour).
"""
import math
import os
import random
import subprocess

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

from nls import tts
from . import engine as E
from . import sprites2, sprites3  # noqa: F401  (register more sprites)

W, H, FPS = 1080, 1920, 30
LEAD, TAIL = 0.2, 0.5
VOICE, SPEED = "af_heart", 0.92

ANIMALS = {"cow": "Moo, moo!", "dog": "Woof, woof!", "cat": "Meow!", "sheep": "Baa, baa!", "horse": "Neigh!",
           "lion": "Roar!", "owl": "Hoo, hoo!", "duck": "Quack, quack!", "pig": "Oink, oink!", "frog": "Ribbit, ribbit!"}
COUNTABLE = {"apple": "apples", "star": "stars", "fish": "fish", "flower": "flowers", "duck": "ducks", "cupcake": "cupcakes",
             "heart": "hearts", "orange": "oranges", "ball": "balls", "balloon": "balloons"}
COLORS = {"red": ("#FF4D4D", "#D62828"), "blue": ("#3B8BFF", "#1F64D6"), "yellow": ("#FFD23F", "#E0A800"),
          "green": ("#4CD964", "#2A9D3F"), "purple": ("#A66BFF", "#7A3FE0"), "orange": ("#FF9F1C", "#E07B00"),
          "pink": ("#FF7EB6", "#E0458A")}
NUMBERS = ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]
GRADS = {"animals": ("#5EC8FF", "#B8F5D0"), "count": ("#FFD86B", "#FFB3C7"), "colors": ("#FF9AD5", "#B9A6FF")}
TITLES = {"animals": "GUESS THE ANIMAL!", "count": "LET'S COUNT!", "colors": "WHAT COLOR?"}


# ---------------- planning ----------------
def plan(fmt, rnd):
    """Return (segments, meta). A segment = dict(clips=[(offset, text)], tail, draw=(kind, args), caption)."""
    S = []
    if fmt == "animals":
        picks = rnd.sample(list(ANIMALS), 3)
        S.append(dict(clips=[(0, "Can you guess the animal? Let's play!")], draw=("title", {}), caption="Guess the animal!"))
        for a in picks:
            S.append(dict(clips=[(0, "Who is hiding? Three, two, one!")], tail=0.4, draw=("silhouette", {"name": a}), caption="Who is hiding?"))
            S.append(dict(clips=[(0, f"It's a {a}! The {a} says {ANIMALS[a].lower()}")], draw=("reveal", {"name": a}),
                          caption=f"{a.upper()}!", pop=[0.05]))
        meta = dict(title=f"Guess the Animal! {', '.join(p.title() for p in picks)} | Kiddie Shorts",
                    key="animals:" + ",".join(sorted(picks)), items=picks)
    elif fmt == "count":
        objs = rnd.sample(list(COUNTABLE), 2)
        S.append(dict(clips=[(0, "Let's count together!")], draw=("title", {}), caption="Let's count!"))
        for o in objs:
            n = rnd.randint(3, 8)
            clips = [(0, f"Let's count the {COUNTABLE[o]}!")]
            t0 = 1.9
            for k in range(1, n + 1):
                clips.append((t0 + (k - 1) * 0.95, NUMBERS[k] + "!"))
            end = t0 + n * 0.95 + 0.3
            clips.append((end, f"{NUMBERS[n]} {COUNTABLE[o] if n > 1 else o}! Yay!"))
            S.append(dict(clips=clips, draw=("count", {"name": o, "n": n, "t0": t0}), caption="",
                          pop=[t0 + (k - 1) * 0.95 for k in range(1, n + 1)], countdata=(n, t0, end, o)))
        meta = dict(title=f"Let's Count {COUNTABLE[objs[0]].title()} and {COUNTABLE[objs[1]].title()}! | Kiddie Shorts",
                    key="count:" + ",".join(sorted(objs)), items=objs)
    else:
        cols = rnd.sample(list(COLORS), 4)
        S.append(dict(clips=[(0, "What color is it? Let's find out!")], draw=("title", {}), caption="What color?"))
        for c in cols:
            obj = rnd.choice(["balloon", "heart"])
            S.append(dict(clips=[(0, f"What color is this {obj}?"), (2.6, f"{c.title()}! It's a {c} {obj}!")],
                          draw=("color", {"name": obj, "color": c, "reveal_at": 2.6}), caption="", pop=[2.6]))
        meta = dict(title=f"What Color Is It? {', '.join(c.title() for c in cols)} | Kiddie Shorts",
                    key="colors:" + ",".join(sorted(cols)), items=cols)
    S.append(dict(clips=[(0, "Great job! Subscribe for more fun!")], draw=("outro", {}), caption="Great job!", pop=[0.1]))
    return S, meta


# ---------------- drawing ----------------
def background(fmt, seed):
    top, bot = GRADS[fmt]
    t, b = np.array(E.hexc(top)[:3], float), np.array(E.hexc(bot)[:3], float)
    y = np.linspace(0, 1, H)[:, None]
    im = Image.fromarray((t * (1 - y) + b * y)[:, None, :].repeat(W, 1).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA"); rnd = random.Random(seed)
    for _ in range(40):
        x, yy, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(12, 55)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, 70))
    d.ellipse((-500, 1700, 900, 2500), fill=E.hexc("#A8E28A")); d.ellipse((300, 1680, 1700, 2500), fill=E.hexc("#8BD86B"))
    return im


_burst = None


def burst(img, t, cy=880):
    global _burst
    if _burst is None:
        S = 1500; b = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        for i in range(16):
            a0 = i * 2 * math.pi / 16
            d.polygon([(S / 2, S / 2)] + [(S / 2 + S * math.cos(a0 + da), S / 2 + S * math.sin(a0 + da)) for da in (0, math.pi / 16)],
                      fill=(255, 255, 255, 70))
        _burst = b
    r = _burst.rotate(t * 12, resample=Image.BILINEAR)
    img.alpha_composite(r, (W // 2 - 750, cy - 750))


def silhouette(im):
    a = im.split()[3]
    s = Image.new("RGBA", im.size, (45, 40, 90, 255)); s.putalpha(a)
    return s


def bob(t, amp=18, sp=2.2):
    return amp * math.sin(t * sp * math.pi)


def colored(name, color):
    c, dk = COLORS[color]
    return E.sprite(name, 640, color=c, dark=dk)


def count_positions(n):
    cols = 3 if n > 4 else 2
    rows = math.ceil(n / cols)
    size = 340 if n <= 4 else 260
    pts = []
    for k in range(n):
        r, c = divmod(k, cols)
        in_row = min(cols, n - r * cols)
        x = W / 2 + (c - (in_row - 1) / 2) * (size + 20)
        y = 880 + (r - (rows - 1) / 2) * (size + 20)
        pts.append((x, y))
    return pts, size


def draw_segment(img, seg, t, title_img):
    kind, a = seg["draw"]
    if kind in ("title", "reveal", "outro", "color"):
        burst(img, t)
    if kind == "title":
        icons = ["duck", "star", "balloon"]
        for k, nm in enumerate(icons):
            sc = E.ease_back(min(1, (t - 0.15 * k) / 0.5)) if t > 0.15 * k else 0
            E.paste_scaled(img, E.sprite(nm, 340), 250 + k * 290, 900 + bob(t + k * 0.3), sc)
    elif kind == "silhouette":
        sp = silhouette(E.sprite(a["name"], 640))
        wig = 8 * math.sin(t * 20) if t > 1.0 else 0
        E.paste_scaled(img, sp, W / 2 + wig, 880, E.ease_back(min(1, t / 0.4)))
        q = E.text_img("?", 260, "#FF4D6D", stroke=14)
        img.alpha_composite(q, (W - 300, 520 + int(bob(t, 20))))
        # 3-2-1 countdown synced roughly with "Three, two, one"
        for k, num in enumerate(["3", "2", "1"]):
            ts = 1.15 + k * 0.55
            if ts <= t < ts + 0.55:
                ni = E.text_img(num, 200, "#FFFFFF", stroke=14, stroke_fill="#FF4D6D")
                E.paste_scaled(img, ni, 180, 560, E.ease_back((t - ts) / 0.3))
    elif kind == "reveal":
        E.paste_scaled(img, E.sprite(a["name"], 640), W / 2, 880 + bob(t), E.ease_back(min(1, t / 0.45)))
    elif kind == "count":
        n, t0 = a["n"], a["t0"]
        pts, size = count_positions(n)
        spr = E.sprite(a["name"], size)
        for k, (x, y) in enumerate(pts):
            tk = t0 + k * 0.95
            if t >= tk:
                E.paste_scaled(img, spr, x, y + bob(t + k * 0.2, 8), E.ease_back((t - tk) / 0.35))
                num = E.text_img(str(k + 1), 90, "#FF4D6D", stroke=10)
                img.alpha_composite(num, (int(x + size / 2 - 80), int(y - size / 2 - 30)))
    elif kind == "color":
        ra = a["reveal_at"]
        E.paste_scaled(img, colored(a["name"], a["color"]), W / 2, 880 + bob(t), E.ease_back(min(1, t / 0.45)))
        if t < ra:
            q = E.text_img("?", 220, "#FFFFFF", stroke=14, stroke_fill="#7A3FE0")
            img.alpha_composite(q, (W - 290, 520 + int(bob(t, 20))))
    elif kind == "outro":
        E.paste_scaled(img, E.sprite("duck", 520), W / 2, 800 + bob(t), E.ease_back(min(1, t / 0.4)))
        sub = E.pill("SUBSCRIBE", 110, fg="#FFFFFF", bg="#FF3B3B", padx=70, pady=30)
        E.paste_scaled(img, sub, W / 2, 1190, E.ease_back(min(1, (t - 0.5) / 0.45)) if t > 0.5 else 0)
    img.alpha_composite(title_img, ((W - title_img.width) // 2, 200))


def caption_for(seg, t):
    kind, a = seg["draw"]
    if kind == "count":
        n, t0, end, o = seg["countdata"]
        if t >= end:
            return f"{n} {COUNTABLE[o].upper() if n > 1 else o.upper()}!"
        k = int((t - t0) // 0.95) + 1 if t >= t0 else 0
        return str(min(k, n)) if k > 0 else f"Count the {COUNTABLE[o]}!"
    if kind == "color":
        return f"{a['color'].upper()}!" if t >= a["reveal_at"] else "What color?"
    return seg["caption"]


_capc = {}


def caption_img(txt, kind):
    key = (txt, kind)
    if key not in _capc:
        fill = COLORS[txt.rstrip("!").lower()][0] if txt.rstrip("!").lower() in COLORS else "#FF4D6D"
        size = 150 if len(txt) <= 8 else 110 if len(txt) <= 14 else 84
        _capc[key] = E.text_img(txt, size, fill, stroke=16)
    return _capc[key]


# ---------------- audio ----------------
def kids_music(N, SR):
    t = np.arange(N) / SR
    chords = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
    out = np.zeros(N)
    beat = 0.3
    for i in range(int(N / SR / beat)):
        ch = chords[(i // 8) % 4]
        f = 440 * 2 ** ((ch[i % 3] + (12 if i % 4 == 3 else 0) - 69) / 12)
        s = int(i * beat * SR); L = int(0.28 * SR)
        tt = np.arange(L) / SR
        out[s:s + L] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7)[: N - s][:L] if s + L <= N else 0
    return out / max(1e-6, np.abs(out).max())


def pop_sfx(SR):
    L = int(0.12 * SR); tt = np.arange(L) / SR
    return np.sin(2 * np.pi * (500 + 2500 * tt) * tt) * np.exp(-tt * 35) * 0.5


# ---------------- render ----------------
def render(fmt, out_path, workdir, seed=None):
    rnd = random.Random(seed)
    segs, meta = plan(fmt, rnd)
    os.makedirs(workdir, exist_ok=True)
    SR = 24000
    # voice clips
    seg_lens, clips_all = [], []
    for i, s in enumerate(segs):
        end = 0
        for j, (off, txt) in enumerate(s["clips"]):
            f = os.path.join(workdir, f"k{i}_{j}.wav")
            d, _ = tts.say(txt, f, voice=VOICE, speed=SPEED)
            clips_all.append((i, off, f)); end = max(end, off + d)
        seg_lens.append(LEAD + end + s.get("tail", TAIL))
    frames = [int(round(L * FPS)) for L in seg_lens]
    starts = np.cumsum([0] + frames[:-1]) / FPS
    total = sum(frames) / FPS

    bg = background(fmt, rnd.randint(0, 999))
    size = 110
    title = E.text_img(TITLES[fmt], size, "#FFFFFF", stroke=14, stroke_fill="#FF4D6D")
    while title.width > 1000 and size > 60:
        size -= 6; title = E.text_img(TITLES[fmt], size, "#FFFFFF", stroke=14, stroke_fill="#FF4D6D")
    parts = []
    for i, (s, n) in enumerate(zip(segs, frames)):
        path = os.path.join(workdir, f"ks{i}.mp4"); tmp = path + ".tmp.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                              "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(n):
            t = f / FPS
            img = bg.copy()
            draw_segment(img, s, t - LEAD if s["draw"][0] in ("count", "color") else t, title)
            cap = caption_for(s, t - LEAD)
            if cap:
                ci = caption_img(cap, s["draw"][0])
                img.alpha_composite(ci, ((W - ci.width) // 2, 1420))
            if f < 5 and i > 0:
                img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - f / 5)))))
            p.stdin.write(img.convert("RGB").tobytes())
        p.stdin.close(); p.wait()
        if p.returncode:
            raise RuntimeError("ffmpeg failed")
        os.replace(tmp, path); parts.append(path)

    # audio
    N = int(total * SR) + SR
    voice = np.zeros(N)
    for (i, off, f) in clips_all:
        a, _ = sf.read(f); k = int((starts[i] + LEAD + off) * SR); voice[k:k + len(a)] += a[: N - k]
    sfx = np.zeros(N); pop = pop_sfx(SR)
    for i, s in enumerate(segs):
        for pt in s.get("pop", []):
            k = int((starts[i] + LEAD + pt) * SR); sfx[k:k + len(pop)] += pop[: N - k]
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same")
    duck = np.convolve(np.where(env > 0.01, 0.4, 1.0), np.ones(4800) / 4800, "same")
    mix = voice + 0.22 * kids_music(N, SR) * duck + sfx
    mix = mix[: int(total * SR)]; mix[-SR:] *= np.linspace(1, 0, SR)
    mix /= max(1, np.abs(mix).max() / 0.95)
    wav = os.path.join(workdir, "kmix.wav"); sf.write(wav, mix, SR)
    lst = os.path.join(workdir, "klist.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(x)}'\n" for x in parts)
    vid = os.path.join(workdir, "kv.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    meta["duration"] = total
    return meta

import math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
SR = 44100
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts", "ComicRelief-Bold.ttf")

def font(sz): return ImageFont.truetype(FONT, sz)

def ease_back(x):
    x = min(max(x, 0.0), 1.0)
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def hexc(h, a=255):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

# ---------------------------------------------------------------- sprites
S = 1000  # draw canvas, downsampled later

def face(d, cx, cy, s, cheeks=True):
    for sx in (-1, 1):
        ex, ey = cx + sx * 0.35 * s, cy - 0.1 * s
        r = 0.13 * s
        d.ellipse((ex - r, ey - r * 1.15, ex + r, ey + r * 1.15), fill=hexc('#2B2B2B'))
        g = 0.05 * s
        d.ellipse((ex - g + 0.04 * s, ey - g - 0.05 * s, ex + g + 0.04 * s, ey + g - 0.05 * s), fill=(255, 255, 255, 255))
        if cheeks:
            ch = 0.12 * s
            d.ellipse((cx + sx * 0.6 * s - ch, cy + 0.18 * s - ch * 0.7, cx + sx * 0.6 * s + ch, cy + 0.18 * s + ch * 0.7), fill=hexc('#FF7A9A', 170))
    d.arc((cx - 0.28 * s, cy - 0.02 * s, cx + 0.28 * s, cy + 0.38 * s), 20, 160, fill=hexc('#2B2B2B'), width=max(2, int(0.07 * s)))

def glint(d, box):
    d.ellipse(box, fill=(255, 255, 255, 150))

def star_poly(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for k in range(2 * n):
        r = ro if k % 2 == 0 else ri
        a = math.radians(rot + k * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

OL = 14  # outline width

def spr_sun(d, **k):
    for i in range(12):
        a = math.radians(i * 30)
        a1, a2 = a - 0.13, a + 0.13
        pts = [(500 + 330 * math.cos(a1), 500 + 330 * math.sin(a1)), (500 + 480 * math.cos(a), 500 + 480 * math.sin(a)),
               (500 + 330 * math.cos(a2), 500 + 330 * math.sin(a2))]
        d.polygon(pts, fill=hexc('#FFB020'))
    d.ellipse((200, 200, 800, 800), fill=hexc('#FFD93B'), outline=hexc('#F4A300'), width=OL)
    glint(d, (300, 290, 380, 400))
    face(d, 500, 520, 230)

def spr_apple(d, **k):
    d.line((500, 300, 535, 150), fill=hexc('#7A4A1E'), width=34)
    d.ellipse((540, 130, 720, 230), fill=hexc('#46C35B'), outline=hexc('#2E9A42'), width=10)
    d.ellipse((170, 270, 830, 900), fill=hexc('#E8343A'), outline=hexc('#B71C24'), width=OL)
    glint(d, (280, 380, 360, 520))
    face(d, 500, 610, 200)

def spr_duck(d, **k):
    d.polygon([(200, 600), (80, 470), (260, 520)], fill=hexc('#FFD43B'), outline=hexc('#E0A800'))
    d.ellipse((150, 460, 820, 880), fill=hexc('#FFD43B'), outline=hexc('#E0A800'), width=OL)
    d.ellipse((290, 580, 590, 780), fill=hexc('#F7C21B'), outline=hexc('#E0A800'), width=8)
    d.ellipse((730, 330, 930, 450), fill=hexc('#FF8A1F'), outline=hexc('#D9650A'), width=10)
    d.ellipse((420, 160, 800, 540), fill=hexc('#FFD43B'), outline=hexc('#E0A800'), width=OL)
    d.ellipse((620, 270, 700, 370), fill=hexc('#2B2B2B'))
    d.ellipse((650, 285, 680, 315), fill=(255, 255, 255, 255))
    d.ellipse((540, 380, 640, 440), fill=hexc('#FF7A9A', 170))
    glint(d, (490, 220, 550, 290))

def spr_balloon(d, color='#3B8BFF', dark='#1F64D6', **k):
    pts = [(500 + 14 * math.sin(i / 8.0), 730 + i * 13) for i in range(21)]
    d.line(pts, fill=hexc('#666666'), width=8)
    d.polygon([(465, 745), (535, 745), (500, 690)], fill=hexc(dark))
    d.ellipse((230, 60, 770, 720), fill=hexc(color), outline=hexc(dark), width=OL)
    glint(d, (320, 170, 400, 320))
    face(d, 500, 420, 190)

def spr_star(d, **k):
    d.polygon(star_poly(500, 530, 470, 210), fill=hexc('#A259FF'), outline=hexc('#7B2FE0'), width=OL)
    glint(d, (420, 260, 470, 340))
    face(d, 500, 560, 140)

def spr_fish(d, **k):
    d.polygon([(250, 500), (50, 300), (90, 500), (50, 700)], fill=hexc('#FF8C1A'), outline=hexc('#D9650A'), width=10)
    d.polygon([(380, 330), (520, 170), (640, 330)], fill=hexc('#FFB04D'), outline=hexc('#D9650A'), width=10)
    d.ellipse((190, 280, 830, 730), fill=hexc('#FF8C1A'), outline=hexc('#D9650A'), width=OL)
    for x in (380, 470):
        d.arc((x - 60, 330, x + 60, 680), 100, 260, fill=hexc('#FFC27A'), width=22)
    d.ellipse((610, 400, 710, 510), fill=(255, 255, 255, 255))
    d.ellipse((640, 425, 700, 495), fill=hexc('#2B2B2B'))
    d.ellipse((662, 435, 684, 457), fill=(255, 255, 255, 255))
    d.arc((620, 500, 780, 620), 20, 150, fill=hexc('#2B2B2B'), width=14)
    for (x, y, r) in ((880, 300, 34), (930, 200, 24), (900, 120, 16)):
        d.ellipse((x - r, y - r, x + r, y + r), outline=hexc('#7FD3FF'), width=7)

def spr_flower(d, **k):
    d.line((500, 560, 500, 990), fill=hexc('#3DAF4F'), width=40)
    d.ellipse((500, 720, 700, 820), fill=hexc('#46C35B'), outline=hexc('#2E9A42'), width=8)
    for i in range(6):
        a = math.radians(-90 + i * 60)
        x, y = 500 + 210 * math.cos(a), 400 + 210 * math.sin(a)
        d.ellipse((x - 150, y - 150, x + 150, y + 150), fill=hexc('#FF6FB5'), outline=hexc('#E0408F'), width=10)
    d.ellipse((350, 250, 650, 550), fill=hexc('#FFD93B'), outline=hexc('#F4A300'), width=10)
    face(d, 500, 410, 110)

def spr_frog(d, **k):
    g, gd = hexc('#4CC95A'), hexc('#2E9A42')
    for ex in (310, 690):
        d.ellipse((ex - 140, 230, ex + 140, 510), fill=g, outline=gd, width=OL)
    d.ellipse((110, 380, 890, 900), fill=g, outline=gd, width=OL)
    d.ellipse((290, 640, 710, 880), fill=hexc('#A6E58A'))
    for ex in (310, 690):
        d.ellipse((ex - 95, 275, ex + 95, 465), fill=(255, 255, 255, 255))
        d.ellipse((ex - 50, 320, ex + 50, 430), fill=hexc('#2B2B2B'))
        d.ellipse((ex - 5, 330, ex + 25, 360), fill=(255, 255, 255, 255))
    d.arc((280, 470, 720, 680), 15, 165, fill=hexc('#1F6B2C'), width=18)
    for ex in (230, 770):
        d.ellipse((ex - 60, 560, ex + 60, 620), fill=hexc('#FF7A9A', 170))

BALL_COLS = ['#FF4D4D', '#FF9F1C', '#FFD23F', '#3BCB6B', '#3B8BFF', '#A259FF', '#FF6FB5', '#00C2C7', '#FF7043']

def spr_ball(d, idx=0, **k):
    c1 = BALL_COLS[idx % len(BALL_COLS)]
    c2 = BALL_COLS[(idx + 3) % len(BALL_COLS)]
    for i in range(6):
        col = c1 if i % 2 == 0 else ('#FFFFFF' if i == 3 else c2)
        d.pieslice((140, 140, 860, 860), i * 60 - 90, i * 60 - 30, fill=hexc(col))
    d.ellipse((140, 140, 860, 860), outline=hexc('#555555'), width=OL)
    d.ellipse((440, 440, 560, 560), fill=(255, 255, 255, 255), outline=hexc('#555555'), width=8)
    glint(d, (250, 260, 340, 380))

def spr_cupcake(d, **k):
    d.polygon([(260, 560), (740, 560), (670, 950), (330, 950)], fill=hexc('#4FC3F7'), outline=hexc('#1E88C8'))
    for x in range(330, 700, 70):
        d.line((x, 570, x + (500 - x) * 0.12, 940), fill=hexc('#1E88C8'), width=10)
    for box in ((200, 410, 800, 650), (280, 290, 720, 520), (380, 190, 620, 380)):
        d.ellipse(box, fill=hexc('#FF8FC7'), outline=hexc('#E85BA5'), width=10)
    d.line((510, 120, 560, 50), fill=hexc('#3DAF4F'), width=12)
    d.ellipse((450, 100, 560, 210), fill=hexc('#E8343A'), outline=hexc('#B71C24'), width=8)
    rnd = random.Random(7)
    for _ in range(18):
        x, y = rnd.randint(280, 720), rnd.randint(320, 600)
        a = rnd.random() * math.pi
        dx, dy = 22 * math.cos(a), 22 * math.sin(a)
        d.line((x - dx, y - dy, x + dx, y + dy), fill=hexc(rnd.choice(BALL_COLS)), width=14)
    face(d, 500, 730, 120)

def spr_cloud(d, **k):
    for (x, y, r) in ((330, 560, 190), (520, 460, 240), (720, 560, 180), (520, 620, 200)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 235))

SPRITES = dict(sun=spr_sun, apple=spr_apple, duck=spr_duck, balloon=spr_balloon, star=spr_star, fish=spr_fish,
               flower=spr_flower, frog=spr_frog, ball=spr_ball, cupcake=spr_cupcake, cloud=spr_cloud)
_cache = {}

def sprite(name, size, **kw):
    key = (name, size, tuple(sorted(kw.items())))
    if key not in _cache:
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        SPRITES[name](ImageDraw.Draw(im), **kw)
        _cache[key] = im.resize((size, size), Image.LANCZOS)
    return _cache[key]

def paste_scaled(base, im, cx, cy, sc):
    if sc <= 0.02: return
    if abs(sc - 1) > 0.01:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def text_img(txt, size, fill, stroke=10, stroke_fill='#FFFFFF', shadow=True):
    f = font(size)
    bb = f.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 30, bb[3] - bb[1] + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((15 - bb[0] + 6, 15 - bb[1] + 8), txt, font=f, fill=(0, 0, 0, 70), stroke_width=stroke, stroke_fill=(0, 0, 0, 70))
    d.text((15 - bb[0], 15 - bb[1]), txt, font=f, fill=hexc(fill) if isinstance(fill, str) else fill,
           stroke_width=stroke, stroke_fill=hexc(stroke_fill))
    return im

def pill(txt, size, fg='#333333', bg='#FFFFFF', padx=50, pady=22):
    f = font(size)
    bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 2 * padx, bb[3] - bb[1] + 2 * pady
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), radius=h // 2, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, w, h), radius=h // 2, fill=hexc(bg), outline=hexc('#FFFFFF'), width=6)
    d.text((padx - bb[0], pady - bb[1]), txt, font=f, fill=hexc(fg))
    return im


import math, random
from .engine import SPRITES, hexc, face, glint, OL, star_poly

T = (0, 0, 0, 0)
DK = '#2B2B2B'

def heart_shape(d, inset, col):
    r = 205 - inset
    d.ellipse((340 - r, 390 - r, 340 + r, 390 + r), fill=col)
    d.ellipse((660 - r, 390 - r, 660 + r, 390 + r), fill=col)
    d.polygon([(148 + inset * 1.2, 470), (852 - inset * 1.2, 470), (500, 900 - inset * 1.6)], fill=col)

def spr_heart(d, color='#FF4D6D', dark='#D61F45', **k):
    heart_shape(d, 0, hexc(dark)); heart_shape(d, 14, hexc(color))
    glint(d, (230, 280, 300, 400))
    face(d, 500, 520, 160)

def spr_orange(d, **k):
    d.line((500, 230, 510, 120), fill=hexc('#7A4A1E'), width=26)
    d.ellipse((510, 110, 690, 200), fill=hexc('#46C35B'), outline=hexc('#2E9A42'), width=10)
    d.ellipse((170, 210, 830, 870), fill=hexc('#FF9F1C'), outline=hexc('#E07B00'), width=OL)
    rnd = random.Random(3)
    for _ in range(30):
        x, y = rnd.randint(260, 740), rnd.randint(300, 800)
        if (x - 500) ** 2 + (y - 540) ** 2 < 290 ** 2:
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=hexc('#F08A00'))
    glint(d, (280, 320, 350, 450))
    face(d, 500, 560, 190)

def spr_leaf(d, **k):
    pts = []
    for i in range(41):
        u = i / 40; y = 120 + u * 760; w = 330 * math.sin(math.pi * u) ** 0.8
        pts.append((500 + w, y))
    for i in range(40, -1, -1):
        u = i / 40; y = 120 + u * 760; w = 330 * math.sin(math.pi * u) ** 0.8
        pts.append((500 - w, y))
    d.polygon(pts, fill=hexc('#46C35B'), outline=hexc('#2E9A42'), width=OL)
    d.line((500, 140, 500, 960), fill=hexc('#2E9A42'), width=16)
    for y in (330, 470, 610):
        d.line((500, y, 690, y - 110), fill=hexc('#2E9A42'), width=10)
        d.line((500, y, 310, y - 110), fill=hexc('#2E9A42'), width=10)
    face(d, 500, 560, 120)

def spr_tree(d, **k):
    d.rounded_rectangle((430, 560, 570, 960), radius=30, fill=hexc('#9C6B3F'), outline=hexc('#7A4A1E'), width=10)
    for (x, y, r) in ((320, 470, 190), (680, 470, 190), (500, 330, 250), (500, 520, 220)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=hexc('#3BB54A'))
    for (x, y) in ((330, 360), (700, 400), (420, 600), (620, 610)):
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=hexc('#E8343A'))
    face(d, 500, 440, 140)

def spr_grapes(d, color='#8E44D9', dark='#6A22B0', **k):
    d.line((500, 230, 520, 90), fill=hexc('#7A4A1E'), width=26)
    d.ellipse((530, 80, 720, 180), fill=hexc('#46C35B'), outline=hexc('#2E9A42'), width=10)
    rows = [4, 3, 3, 2, 1]
    r = 88
    for ri, n in enumerate(rows):
        y = 300 + ri * 140
        for j in range(n):
            x = 500 + (j - (n - 1) / 2) * 175
            d.ellipse((x - r, y - r, x + r, y + r), fill=hexc(color), outline=hexc(dark), width=10)
            d.ellipse((x - 45, y - 50, x - 15, y - 15), fill=(255, 255, 255, 130))
    face(d, 500, 450, 110, cheeks=False)

def spr_pig(d, **k):
    p, pd = hexc('#FFB3C7'), hexc('#E88AA5')
    d.polygon([(210, 330), (260, 110), (420, 230)], fill=p, outline=pd, width=10)
    d.polygon([(790, 330), (740, 110), (580, 230)], fill=p, outline=pd, width=10)
    d.ellipse((160, 190, 840, 880), fill=p, outline=pd, width=OL)
    d.ellipse((370, 560, 630, 760), fill=hexc('#FF8FB0'), outline=pd, width=10)
    for x in (450, 550):
        d.ellipse((x - 22, 630, x + 22, 690), fill=hexc('#C2577A'))
    for sx in (-1, 1):
        ex = 500 + sx * 130
        d.ellipse((ex - 38, 400, ex + 38, 490), fill=hexc(DK))
        d.ellipse((ex - 10, 412, ex + 12, 436), fill=(255, 255, 255, 255))
        d.ellipse((500 + sx * 250 - 45, 560, 500 + sx * 250 + 45, 610), fill=hexc('#FF7A9A', 170))

def spr_bear(d, **k):
    b, bd, bl = hexc('#A0673A'), hexc('#7A4A1E'), hexc('#D9A876')
    for x in (250, 750):
        d.ellipse((x - 120, 90, x + 120, 330), fill=b, outline=bd, width=OL)
        d.ellipse((x - 60, 150, x + 60, 270), fill=bl)
    d.ellipse((150, 170, 850, 860), fill=b, outline=bd, width=OL)
    d.ellipse((350, 520, 650, 760), fill=bl)
    d.ellipse((450, 545, 550, 615), fill=hexc(DK))
    d.arc((420, 560, 580, 700), 30, 150, fill=hexc(DK), width=14)
    for sx in (-1, 1):
        ex = 500 + sx * 140
        d.ellipse((ex - 38, 390, ex + 38, 480), fill=hexc(DK))
        d.ellipse((ex - 10, 402, ex + 12, 426), fill=(255, 255, 255, 255))
        d.ellipse((500 + sx * 250 - 45, 560, 500 + sx * 250 + 45, 610), fill=hexc('#FF7A9A', 150))

def spr_cookie(d, **k):
    d.ellipse((150, 150, 850, 850), fill=hexc('#D9A066'), outline=hexc('#B5793D'), width=OL)
    for (x, y) in ((300, 330), (650, 300), (720, 560), (330, 680), (560, 760), (250, 500), (480, 230)):
        d.ellipse((x - 38, y - 30, x + 38, y + 30), fill=hexc('#5A3418'))
    face(d, 500, 520, 170)

def spr_acorn(d, **k):
    d.ellipse((290, 330, 710, 910), fill=hexc('#C48A4E'), outline=hexc('#9C6B3F'), width=OL)
    d.chord((230, 170, 770, 560), 180, 360, fill=hexc('#7A4A1E'), outline=hexc('#5A3418'), width=OL)
    for x in range(290, 720, 70):
        d.line((x, 250, x + 40, 360), fill=hexc('#5A3418'), width=8)
    d.line((500, 180, 520, 80), fill=hexc('#5A3418'), width=30)
    glint(d, (360, 460, 410, 560))
    face(d, 500, 620, 140)

def spr_egg(d, **k):
    d.ellipse((270, 120, 730, 900), fill=hexc('#FFF6E5'), outline=hexc('#E0C9A0'), width=OL)
    for (x, y, r) in ((380, 300, 30), (600, 420, 22), (420, 780, 26)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=hexc('#F2DDB8'))
    glint(d, (350, 230, 410, 360))
    face(d, 500, 580, 150)

def spr_icecream(d, **k):
    d.polygon([(330, 560), (670, 560), (500, 970)], fill=hexc('#E9B872'), outline=hexc('#C48A4E'))
    for i in range(1, 5):
        d.line((330 + i * 60, 560, 330 + i * 60 + (500 - 330 - i * 60) * 0.7, 840), fill=hexc('#C48A4E'), width=8)
        d.line((670 - i * 60, 560, 670 - i * 60 - (670 - i * 60 - 500) * 0.7, 840), fill=hexc('#C48A4E'), width=8)
    d.ellipse((350, 160, 650, 440), fill=hexc('#B8F0C8'), outline=hexc('#7DD39A'), width=10)
    d.ellipse((290, 330, 710, 640), fill=hexc('#FF9EC4'), outline=hexc('#E85BA5'), width=10)
    d.ellipse((450, 90, 550, 190), fill=hexc('#E8343A'))
    face(d, 500, 490, 120)

def spr_juice(d, **k):
    d.line((560, 330, 700, 60), fill=hexc('#FF4D6D'), width=30)
    d.rounded_rectangle((300, 260, 700, 940), radius=50, fill=(220, 240, 255, 200), outline=hexc('#7FB8E0'), width=OL)
    d.rounded_rectangle((316, 420, 684, 924), radius=40, fill=hexc('#FFA62B'))
    d.pieslice((570, 170, 790, 390), 90, 270, fill=hexc('#FFC14D'), outline=hexc('#F08A00'), width=10)
    glint(d, (340, 460, 390, 700))
    face(d, 500, 640, 130)

def spr_kite(d, **k):
    pts = [(500, 80), (820, 400), (500, 760), (180, 400)]
    c = [(500, 400)]
    cols = ['#FF4D4D', '#FFD23F', '#3B8BFF', '#3BCB6B']
    for i in range(4):
        d.polygon([pts[i], pts[(i + 1) % 4], (500, 400)], fill=hexc(cols[i]))
    d.polygon(pts, outline=hexc('#555555'), width=OL)
    d.line((500, 80, 500, 760), fill=hexc('#555555'), width=8); d.line((180, 400, 820, 400), fill=hexc('#555555'), width=8)
    tail = [(500 + 60 * math.sin(i / 3), 760 + i * 12) for i in range(20)]
    d.line(tail, fill=hexc('#555555'), width=8)
    for j, i in enumerate((6, 12, 18)):
        x, y = tail[i]
        d.polygon([(x - 40, y - 25), (x, y), (x - 40, y + 25)], fill=hexc(cols[j]))
        d.polygon([(x + 40, y - 25), (x, y), (x + 40, y + 25)], fill=hexc(cols[j]))
    face(d, 500, 420, 120)

def spr_moon(d, **k):
    d.ellipse((150, 150, 850, 850), fill=hexc('#FFD93B'))
    d.ellipse((330, 60, 1000, 730), fill=T)
    glint(d, (230, 380, 280, 500))
    d.ellipse((300, 470, 350, 530), fill=hexc(DK))
    d.arc((270, 540, 400, 660), 20, 150, fill=hexc(DK), width=14)
    d.ellipse((230, 590, 300, 630), fill=hexc('#FF7A9A', 170))
    for (x, y, r) in ((760, 760, 60), (880, 560, 40), (700, 900, 30)):
        d.polygon(star_poly(x, y, r, r * 0.45), fill=hexc('#FFD93B'))

def spr_nest(d, **k):
    for x, col in ((360, '#9AD3FF'), (500, '#7FC4FF'), (640, '#9AD3FF')):
        d.ellipse((x - 90, 340, x + 90, 600), fill=hexc(col), outline=hexc('#5AA8E0'), width=8)
    d.chord((130, 330, 870, 880), 0, 180, fill=hexc('#A0673A'), outline=hexc('#7A4A1E'), width=OL)
    d.rounded_rectangle((120, 520, 880, 620), radius=50, fill=hexc('#8D5A3B'))
    for i in range(9):
        d.arc((150 + i * 70, 560, 330 + i * 70, 820), 200, 340, fill=hexc('#6B4226'), width=8)
    face(d, 500, 700, 110)

def spr_quilt(d, **k):
    cols = ['#FF4D4D', '#FFD23F', '#3B8BFF', '#3BCB6B', '#FF6FB5', '#A259FF', '#FF9F1C', '#00C2C7']
    for i in range(4):
        for j in range(4):
            x, y = 180 + j * 160, 180 + i * 160
            d.rectangle((x, y, x + 160, y + 160), fill=hexc(cols[(i * 3 + j) % 8]))
            for t in range(0, 160, 30):
                d.line((x + t, y + 10, x + t + 15, y + 10), fill=(255, 255, 255, 220), width=5)
    d.rectangle((180, 180, 820, 820), outline=hexc('#555555'), width=OL)

def spr_rainbow(d, **k):
    cols = ['#FF4D4D', '#FF9F1C', '#FFD23F', '#3BCB6B', '#3B8BFF', '#A259FF']
    cx, cy = 500, 700
    for i, col in enumerate(cols):
        r = 440 - i * 50
        d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=hexc(col))
    r = 140
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=T)
    for x in (110, 890):
        for (dx, dy, rr) in ((-60, 720, 90), (40, 700, 110), (120, 740, 80)):
            d.ellipse((x + dx - rr, dy - rr, x + dx + rr, dy + rr), fill=(255, 255, 255, 255), outline=hexc('#DDDDDD'), width=6)
    face(d, 500, 470, 110, cheeks=False)

def spr_umbrella(d, color='#FF4D4D', alt='#FFD23F', **k):
    d.line((500, 560, 500, 880), fill=hexc('#555555'), width=26)
    d.arc((420, 820, 520, 940), 0, 180, fill=hexc('#555555'), width=26)
    for i in range(6):
        d.pieslice((120, 180, 880, 940), 180 + i * 30, 210 + i * 30, fill=hexc(color if i % 2 == 0 else alt))
    d.chord((120, 180, 880, 940), 180, 360, outline=hexc('#555555'), width=OL)
    for i in range(6):
        x = 120 + i * 126.7 + 63
        d.ellipse((x - 64, 520, x + 64, 610), fill=(0, 0, 0, 0))
    d.line((500, 100, 500, 190), fill=hexc('#555555'), width=20)
    face(d, 500, 410, 120)

def spr_volcano(d, **k):
    for (x, y, r) in ((470, 210, 70), (560, 150, 90), (650, 90, 60)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=hexc('#C9C9C9'))
    d.polygon([(110, 920), (390, 340), (610, 340), (890, 920)], fill=hexc('#8D5A3B'), outline=hexc('#6B4226'), width=OL)
    d.polygon([(390, 340), (610, 340), (580, 470), (540, 420), (500, 520), (460, 410), (420, 470)], fill=hexc('#FF5A1F'))
    face(d, 500, 680, 150)

def spr_watermelon(d, **k):
    d.chord((110, 160, 890, 940), 0, 180, fill=hexc('#3BB54A'))
    d.chord((150, 200, 850, 900), 0, 180, fill=hexc('#E9FFD9'))
    d.chord((180, 230, 820, 870), 0, 180, fill=hexc('#FF5A6E'))
    for (x, y) in ((330, 640), (470, 700), (620, 650), (400, 760), (560, 780)):
        d.ellipse((x - 14, y - 22, x + 14, y + 22), fill=hexc(DK))
    face(d, 500, 590, 0.0001)
    d.ellipse((410, 600, 450, 640), fill=hexc(DK)); d.ellipse((550, 600, 590, 640), fill=hexc(DK))
    d.arc((450, 610, 550, 690), 20, 160, fill=hexc(DK), width=12)

def spr_xylophone(d, **k):
    d.polygon([(130, 380), (870, 470), (870, 520), (130, 430)], fill=hexc('#9C6B3F'))
    d.polygon([(130, 760), (870, 680), (870, 730), (130, 810)], fill=hexc('#9C6B3F'))
    cols = ['#FF4D4D', '#FF9F1C', '#FFD23F', '#3BCB6B', '#3B8BFF', '#A259FF']
    for i, col in enumerate(cols):
        x = 170 + i * 115
        top = 300 + i * 25; bot = 880 - i * 25
        d.rounded_rectangle((x, top, x + 90, bot), radius=20, fill=hexc(col), outline=(255, 255, 255, 255), width=6)
        d.ellipse((x + 33, top + 30, x + 57, top + 54), fill=(255, 255, 255, 230))
    d.line((560, 180, 760, 60), fill=hexc('#9C6B3F'), width=18); d.ellipse((520, 160, 600, 240), fill=hexc('#FF4D6D'))

def spr_yoyo(d, **k):
    d.line((500, 560, 500, 90), fill=hexc('#555555'), width=8)
    d.ellipse((450, 50, 550, 130), outline=hexc('#555555'), width=10)
    d.ellipse((200, 290, 800, 890), fill=hexc('#3B8BFF'), outline=hexc('#1F64D6'), width=OL)
    d.ellipse((290, 380, 710, 800), outline=(255, 255, 255, 200), width=18)
    d.ellipse((460, 550, 540, 630), fill=hexc('#1F64D6'))
    glint(d, (290, 410, 350, 530))
    face(d, 500, 680, 0.0001)
    for ex in (420, 580):
        d.ellipse((ex - 25, 470, ex + 25, 530), fill=hexc(DK))
    d.arc((440, 640, 560, 740), 20, 160, fill=hexc(DK), width=12)

def spr_zebra(d, **k):
    wht, blk = (255, 255, 255, 255), hexc(DK)
    d.polygon([(260, 270), (300, 70), (420, 220)], fill=wht, outline=blk, width=12)
    d.polygon([(740, 270), (700, 70), (580, 220)], fill=wht, outline=blk, width=12)
    for i in range(6):
        x = 400 + i * 40
        d.polygon([(x, 200), (x + 25, 110), (x + 50, 200)], fill=blk)
    d.ellipse((220, 160, 780, 900), fill=wht, outline=blk, width=OL)
    for (y, w) in ((260, 140), (360, 170), (460, 175)):
        d.arc((150, y - 60, 150 + 2 * w, y + 60), 290, 70, fill=blk, width=34)
        d.arc((850 - 2 * w, y - 60, 850, y + 60), 110, 250, fill=blk, width=34)
    d.ellipse((310, 600, 690, 890), fill=hexc('#6E6E6E'), outline=blk, width=10)
    for x in (430, 570):
        d.ellipse((x - 22, 700, x + 22, 750), fill=blk)
    d.arc((420, 740, 580, 840), 20, 160, fill=blk, width=12)
    for sx in (-1, 1):
        ex = 500 + sx * 120
        d.ellipse((ex - 38, 430, ex + 38, 520), fill=blk)
        d.ellipse((ex - 10, 442, ex + 12, 466), fill=wht)

SPRITES.update(heart=spr_heart, orange=spr_orange, leaf=spr_leaf, tree=spr_tree, grapes=spr_grapes, pig=spr_pig, bear=spr_bear,
               cookie=spr_cookie, acorn=spr_acorn, egg=spr_egg, icecream=spr_icecream, juice=spr_juice, kite=spr_kite, moon=spr_moon,
               nest=spr_nest, quilt=spr_quilt, rainbow=spr_rainbow, umbrella=spr_umbrella, volcano=spr_volcano,
               watermelon=spr_watermelon, xylophone=spr_xylophone, yoyo=spr_yoyo, zebra=spr_zebra)

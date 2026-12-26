import math, random
from .engine import SPRITES, hexc, face, glint, OL, star_poly

T = (0, 0, 0, 0)
DK = '#2B2B2B'
W_ = (255, 255, 255, 255)

def eyes(d, cx, y, gap, r=38):
    for sx in (-1, 1):
        ex = cx + sx * gap
        d.ellipse((ex - r, y - r * 1.2, ex + r, y + r * 1.2), fill=hexc(DK))
        d.ellipse((ex - r * 0.3, y - r * 0.9, ex + r * 0.3, y - r * 0.3), fill=W_)

def cheeks(d, cx, y, gap, a=160):
    for sx in (-1, 1):
        d.ellipse((cx + sx * gap - 45, y - 25, cx + sx * gap + 45, y + 25), fill=hexc('#FF7A9A', a))

def spr_cow(d, **k):
    for sx in (-1, 1):
        d.polygon([(500 + sx * 170, 230), (500 + sx * 230, 110), (500 + sx * 250, 240)], fill=hexc('#E9D3A8'), outline=hexc('#B89A6A'))
        d.ellipse((500 + sx * 330 - 130, 260, 500 + sx * 330 + 130, 360), fill=W_, outline=hexc(DK), width=10)
        d.ellipse((500 + sx * 330 - 70, 285, 500 + sx * 330 + 70, 335), fill=hexc('#FFB3C7'))
    d.ellipse((220, 180, 780, 860), fill=W_, outline=hexc(DK), width=OL)
    d.ellipse((260, 240, 420, 400), fill=hexc(DK)); d.ellipse((600, 200, 720, 300), fill=hexc(DK))
    d.ellipse((290, 590, 710, 880), fill=hexc('#FFB3C7'), outline=hexc('#E88AA5'), width=10)
    for x in (420, 580):
        d.ellipse((x - 28, 680, x + 28, 750), fill=hexc('#C2577A'))
    eyes(d, 500, 450, 120)

def spr_dog(d, **k):
    d.ellipse((200, 180, 800, 820), fill=hexc('#E0B37A'), outline=hexc('#A87A45'), width=OL)
    for sx in (-1, 1):
        d.ellipse((500 + sx * 300 - 110, 200, 500 + sx * 300 + 110, 640), fill=hexc('#8D5A3B'), outline=hexc('#6B4226'), width=10)
    d.ellipse((330, 500, 670, 790), fill=hexc('#F6DDB8'))
    d.ellipse((440, 520, 560, 600), fill=hexc(DK))
    d.arc((400, 560, 500, 680), 0, 160, fill=hexc(DK), width=12); d.arc((500, 560, 600, 680), 20, 180, fill=hexc(DK), width=12)
    d.chord((450, 650, 550, 790), 0, 180, fill=hexc('#FF6F91'))
    eyes(d, 500, 420, 120); cheeks(d, 500, 560, 230)

def spr_cat(d, color='#FFA94D', dark='#D9771F', **k):
    for sx in (-1, 1):
        d.polygon([(500 + sx * 150, 280), (500 + sx * 300, 70), (500 + sx * 330, 360)], fill=hexc(color), outline=hexc(dark), width=10)
        d.polygon([(500 + sx * 190, 280), (500 + sx * 290, 140), (500 + sx * 305, 320)], fill=hexc('#FFB3C7'))
    d.ellipse((180, 210, 820, 840), fill=hexc(color), outline=hexc(dark), width=OL)
    for x in (380, 500, 620):
        d.line((x, 230, x, 320), fill=hexc(dark), width=20)
    d.polygon([(470, 560), (530, 560), (500, 600)], fill=hexc('#FF6F91'))
    d.arc((420, 570, 500, 650), 0, 160, fill=hexc(DK), width=10); d.arc((500, 570, 580, 650), 20, 180, fill=hexc(DK), width=10)
    for sx in (-1, 1):
        for dy in (-30, 20):
            d.line((500 + sx * 120, 600 + dy / 2, 500 + sx * 330, 570 + dy), fill=hexc(DK), width=8)
    eyes(d, 500, 460, 130); cheeks(d, 500, 620, 220)

def spr_sheep(d, **k):
    for i in range(12):
        a = i * math.pi / 6
        x, y = 500 + 300 * math.cos(a), 500 + 300 * math.sin(a)
        d.ellipse((x - 130, y - 130, x + 130, y + 130), fill=hexc('#F7F7F7'), outline=hexc('#D0D0D0'), width=8)
    d.ellipse((230, 230, 770, 770), fill=hexc('#F7F7F7'))
    for sx in (-1, 1):
        d.ellipse((500 + sx * 230 - 90, 380, 500 + sx * 230 + 90, 460), fill=hexc('#5A5A5A'))
    d.ellipse((330, 330, 670, 760), fill=hexc('#5A5A5A'))
    for (x, y) in ((420, 300), (500, 270), (580, 300)):
        d.ellipse((x - 70, y - 70, x + 70, y + 70), fill=hexc('#F7F7F7'))
    eyes(d, 500, 500, 80, r=30)
    for sx in (-1, 1):
        d.ellipse((500 + sx * 80 - 18, 500 - 40, 500 + sx * 80 + 18, 500 - 15), fill=W_)
    d.arc((440, 580, 560, 680), 20, 160, fill=W_, width=10)

def spr_horse(d, **k):
    b, bd = hexc('#B5793D'), hexc('#7A4A1E')
    for sx in (-1, 1):
        d.polygon([(500 + sx * 90, 220), (500 + sx * 170, 60), (500 + sx * 220, 230)], fill=b, outline=bd, width=10)
    d.ellipse((290, 150, 710, 900), fill=b, outline=bd, width=OL)
    for i in range(5):
        x = 400 + i * 50
        d.ellipse((x - 50, 110 + abs(i - 2) * 25, x + 50, 260 + abs(i - 2) * 25), fill=hexc('#5A3418'))
    d.ellipse((330, 600, 670, 900), fill=hexc('#E0B37A'), outline=bd, width=10)
    for x in (430, 570):
        d.ellipse((x - 25, 730, x + 25, 800), fill=hexc('#5A3418'))
    eyes(d, 500, 440, 115); cheeks(d, 500, 560, 170)

def spr_lion(d, **k):
    for i in range(14):
        a = i * 2 * math.pi / 14
        x, y = 500 + 330 * math.cos(a), 500 + 330 * math.sin(a)
        d.ellipse((x - 120, y - 120, x + 120, y + 120), fill=hexc('#C9711C'))
    d.ellipse((170, 170, 830, 830), fill=hexc('#C9711C'))
    for sx in (-1, 1):
        d.ellipse((500 + sx * 190 - 70, 220, 500 + sx * 190 + 70, 340), fill=hexc('#FFC94D'), outline=hexc('#E09B00'), width=8)
    d.ellipse((250, 250, 750, 780), fill=hexc('#FFC94D'), outline=hexc('#E09B00'), width=OL)
    d.ellipse((360, 540, 640, 740), fill=hexc('#FFE7A3'))
    d.polygon([(450, 560), (550, 560), (500, 620)], fill=hexc('#7A4A1E'))
    d.arc((420, 600, 500, 680), 0, 160, fill=hexc(DK), width=10); d.arc((500, 600, 580, 680), 20, 180, fill=hexc(DK), width=10)
    eyes(d, 500, 450, 110); cheeks(d, 500, 610, 200)

def spr_owl(d, **k):
    b, bd = hexc('#9C6B3F'), hexc('#6B4226')
    for sx in (-1, 1):
        d.polygon([(500 + sx * 120, 220), (500 + sx * 260, 80), (500 + sx * 290, 280)], fill=b, outline=bd, width=10)
    d.ellipse((190, 170, 810, 930), fill=b, outline=bd, width=OL)
    d.ellipse((320, 520, 680, 900), fill=hexc('#E9C9A0'))
    for y in (620, 720, 820):
        for x in (420, 500, 580):
            d.arc((x - 40, y - 30, x + 40, y + 30), 20, 160, fill=hexc('#B5793D'), width=8)
    for sx in (-1, 1):
        ex = 500 + sx * 130
        d.ellipse((ex - 120, 300, ex + 120, 540), fill=W_, outline=hexc('#E0A800'), width=14)
        d.ellipse((ex - 55, 360, ex + 55, 480), fill=hexc(DK))
        d.ellipse((ex - 15, 375, ex + 15, 405), fill=W_)
    d.polygon([(460, 500), (540, 500), (500, 580)], fill=hexc('#FF9F1C'))

def spr_gift(d, **k):
    d.rectangle((200, 380, 800, 900), fill=hexc('#3B8BFF'), outline=hexc('#1F64D6'), width=OL)
    d.rectangle((160, 300, 840, 420), fill=hexc('#5AA0FF'), outline=hexc('#1F64D6'), width=OL)
    d.rectangle((450, 300, 550, 900), fill=hexc('#FF4D6D'))
    for sx in (-1, 1):
        d.ellipse((500 + sx * 120 - 110, 170, 500 + sx * 120 + 110, 310), fill=hexc('#FF4D6D'), outline=hexc('#D61F45'), width=10)
    d.ellipse((450, 230, 550, 320), fill=hexc('#D61F45'))
    face(d, 500, 640, 130)

def spr_pizza(d, **k):
    d.polygon([(150, 220), (850, 220), (500, 930)], fill=hexc('#FFD166'), outline=hexc('#E0A030'), width=OL)
    d.rounded_rectangle((120, 160, 880, 280), radius=60, fill=hexc('#E0A030'))
    for (x, y) in ((330, 360), (620, 380), (480, 520), (560, 650), (420, 700)):
        d.ellipse((x - 50, y - 50, x + 50, y + 50), fill=hexc('#E8343A'))
    face(d, 500, 430, 0.0001)

def spr_partyhat(d, **k):
    d.polygon([(500, 120), (780, 860), (220, 860)], fill=hexc('#A259FF'), outline=hexc('#7B2FE0'), width=OL)
    for (x, y, c) in ((450, 400, '#FFD23F'), (560, 560, '#3BCB6B'), (400, 680, '#FF4D6D'), (600, 760, '#00C2C7')):
        d.ellipse((x - 40, y - 40, x + 40, y + 40), fill=hexc(c))
    d.ellipse((440, 60, 560, 180), fill=hexc('#FFD23F'))
    d.rounded_rectangle((190, 830, 810, 910), radius=40, fill=hexc('#FF6FB5'))

def spr_door(d, **k):
    d.rounded_rectangle((280, 100, 720, 940), radius=30, fill=hexc('#C0763B'), outline=hexc('#7A4A1E'), width=OL)
    d.rectangle((340, 170, 660, 470), outline=hexc('#7A4A1E'), width=12)
    d.rectangle((340, 540, 660, 870), outline=hexc('#7A4A1E'), width=12)
    d.ellipse((600, 500, 650, 550), fill=hexc('#FFD23F'))
    face(d, 500, 330, 110)

def spr_book(d, **k):
    d.rounded_rectangle((220, 120, 780, 900), radius=30, fill=hexc('#FF6F61'), outline=hexc('#C84B3E'), width=OL)
    d.rectangle((220, 120, 300, 900), fill=hexc('#C84B3E'))
    d.rectangle((700, 150, 760, 870), fill=hexc('#FFF6E5'))
    d.rounded_rectangle((360, 230, 660, 330), radius=20, fill=hexc('#FFF6E5'))
    face(d, 500, 590, 140)

def spr_gem(d, **k):
    pts = [(300, 250), (700, 250), (850, 420), (500, 880), (150, 420)]
    d.polygon(pts, fill=hexc('#5BD3F0'), outline=hexc('#1E9BC2'), width=OL)
    d.line([(150, 420), (850, 420)], fill=hexc('#1E9BC2'), width=10)
    for x in (300, 500, 700):
        d.line([(x, 250), (500 if x != 500 else 500, 880)], fill=hexc('#1E9BC2'), width=6)
    d.polygon([(320, 270), (450, 270), (380, 400)], fill=(255, 255, 255, 160))
    face(d, 500, 560, 120)

SHAPE_COLS = dict(circle=('#FF4D4D', '#C62828'), square=('#3B8BFF', '#1F64D6'), triangle=('#3BCB6B', '#1F8A3E'),
                  rectangle=('#FF9F1C', '#D9650A'), oval=('#A259FF', '#7B2FE0'), star=('#FFD23F', '#E0A800'),
                  heart=('#FF6FB5', '#E0408F'), diamond=('#00C2C7', '#008C90'))

def spr_shape(d, kind='circle', **k):
    col, dk = (hexc(c) for c in SHAPE_COLS[kind])
    fy = 520
    if kind == 'circle':
        d.ellipse((130, 130, 870, 870), fill=col, outline=dk, width=OL * 2); fy = 520
    elif kind == 'square':
        d.rectangle((160, 160, 840, 840), fill=col, outline=dk, width=OL * 2)
    elif kind == 'triangle':
        d.polygon([(500, 110), (900, 860), (100, 860)], fill=col, outline=dk, width=OL * 2); fy = 620
    elif kind == 'rectangle':
        d.rectangle((70, 270, 930, 760), fill=col, outline=dk, width=OL * 2)
    elif kind == 'oval':
        d.ellipse((250, 80, 750, 920), fill=col, outline=dk, width=OL * 2)
    elif kind == 'star':
        d.polygon(star_poly(500, 540, 470, 210), fill=col, outline=dk, width=OL * 2); fy = 560
    elif kind == 'heart':
        r = 210
        for (cx, cy) in ((340, 380), (660, 380)):
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        d.polygon([(140, 460), (860, 460), (500, 900)], fill=col)
    elif kind == 'diamond':
        d.polygon([(500, 80), (850, 500), (500, 920), (150, 500)], fill=col, outline=dk, width=OL * 2)
    face(d, 500, fy, 150)

SPRITES.update(cow=spr_cow, dog=spr_dog, cat=spr_cat, sheep=spr_sheep, horse=spr_horse, lion=spr_lion, owl=spr_owl,
               gift=spr_gift, pizza=spr_pizza, partyhat=spr_partyhat, door=spr_door, book=spr_book, gem=spr_gem, shape=spr_shape)

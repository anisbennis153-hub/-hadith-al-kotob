#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خلفية فيديو «أفكار صغيرة لحياة كبيرة» — كريم الشاذلي."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W, H = 1920, 1080
F = 'assets/fonts/'
ART = 'assets/vid/ideas-art.png'

CREAM = (246, 240, 229)
AMBER = (176, 118, 42)      # ذهبي دافئ
INK = (38, 36, 32)
TEAL_D = (34, 62, 66)       # أزرق مخضر داكن من القماش
SAND = (198, 174, 138)


def font(name, size, weight=None):
    f = ImageFont.truetype(F + name, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def make_bg():
    art = Image.open(ART).convert('RGB').resize((W, int(W * 941 / 1672)), Image.LANCZOS)
    canvas = Image.new('RGB', (W, H), CREAM)
    canvas.paste(art, (0, (H - art.height) // 2))

    y = np.linspace(0, 1, W)[None, :]
    a = np.clip((y - 0.28) / 0.38, 0, 1) ** 1.30
    a = a[..., None]
    base = np.asarray(canvas, dtype='float32')
    wash = np.array(CREAM, dtype='float32')[None, None, :]
    return Image.fromarray(np.clip(base * (1 - a) + wash * a, 0, 255).astype('uint8'))


def draw_text(img):
    d = ImageDraw.Draw(img)
    RX = 1700
    CX = 1210

    # سطر علوي
    d.text((RX, 206), 'ملخص كتاب  ·  كريم الشاذلي',
           font=font('Cairo-Variable.ttf', 30, 600), fill=AMBER, anchor='rm',
           direction='rtl', language='ar')

    # العنوان — ثلاثة أسطر
    f1 = font('ArefRuqaa-Bold.ttf', 128)
    d.text((RX, 356), 'أفكار صغيرة', font=f1, fill=INK, anchor='rm',
           direction='rtl', language='ar')
    d.text((RX, 586), 'لحياة كبيرة', font=f1, fill=TEAL_D, anchor='rm',
           direction='rtl', language='ar')

    # خط
    d.rounded_rectangle([RX - 300, 680, RX, 684], radius=2, fill=SAND)

    # وصف
    d.text((RX, 762), 'أكثر من سبعين فكرة تغيّر نظرتك',
           font=font('Cairo-Variable.ttf', 48, 500), fill=(74, 70, 60),
           anchor='rm', direction='rtl', language='ar')

    # شارة
    f_t = font('Cairo-Variable.ttf', 32, 700)
    tag = 'الملخص الكامل  ·  33 دقيقة'
    tw = d.textlength(tag, font=f_t, direction='rtl', language='ar')
    x0 = RX - tw - 56
    d.rounded_rectangle([x0, 836, RX, 902], radius=33, fill=TEAL_D + (255,))
    d.text(((x0 + RX) / 2, 869), tag, font=f_t, fill=(248, 244, 234),
           anchor='mm', direction='rtl', language='ar')
    return img


def add_meter_frame(img):
    d = ImageDraw.Draw(img, 'RGBA')
    y0, y1 = 946, 1040
    x0, x1 = 300, W - 300
    d.rounded_rectangle([x0, y0, x1, y1], radius=47,
                        fill=(255, 255, 255, 100),
                        outline=(TEAL_D[0], TEAL_D[1], TEAL_D[2], 30), width=2)
    for cx in (x0 - 44, x1 + 44):
        d.ellipse([cx - 7, (y0 + y1) // 2 - 7, cx + 7, (y0 + y1) // 2 + 7],
                  fill=(SAND[0], SAND[1], SAND[2], 195))
    return img, (x0, y0, x1, y1)


if __name__ == '__main__':
    img = make_bg()
    img = draw_text(img)
    img, rect = add_meter_frame(img)
    img.convert('RGB').save('assets/vid/bg-kabira.png')
    print('ok', img.size, rect)

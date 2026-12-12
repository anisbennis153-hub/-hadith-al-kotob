#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة مصغّرة 1280×720 — أفكار صغيرة لحياة كبيرة."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W, H = 1280, 720
F = '/home/user/assets/fonts/'
ART = '/home/user/assets/vid/ideas-art.png'

CREAM = (246, 240, 229)
AMBER = (176, 118, 42)
INK = (38, 36, 32)
TEAL_D = (34, 62, 66)
SAND = (198, 174, 138)


def ft(name, size, weight=None):
    f = ImageFont.truetype(F + name, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def build():
    art = Image.open(ART).convert('RGB').resize((W, int(W * 941 / 1672)), Image.LANCZOS)
    img = Image.new('RGB', (W, H), CREAM)
    img.paste(art, (0, (H - art.height) // 2))

    y = np.linspace(0, 1, W)[None, :]
    a = (np.clip((y - 0.26) / 0.40, 0, 1) ** 1.30)[..., None]
    base = np.asarray(img, dtype='float32')
    wash = np.array(CREAM, dtype='float32')[None, None, :]
    img = Image.fromarray(np.clip(base * (1 - a) + wash * a, 0, 255).astype('uint8'))

    d = ImageDraw.Draw(img)
    RX = 1150

    d.text((RX, 128), 'ملخص كتاب', font=ft('Cairo-Variable.ttf', 26, 600),
           fill=AMBER, anchor='rm', direction='rtl', language='ar')

    f1 = ft('ArefRuqaa-Bold.ttf', 92)
    d.text((RX, 262), 'أفكار صغيرة', font=f1, fill=INK, anchor='rm',
           direction='rtl', language='ar')
    d.text((RX, 424), 'لحياة كبيرة', font=f1, fill=TEAL_D, anchor='rm',
           direction='rtl', language='ar')

    d.rounded_rectangle([RX - 230, 484, RX, 487], radius=2, fill=SAND)

    d.text((RX, 548), 'كريم الشاذلي', font=ft('Cairo-Variable.ttf', 40, 800),
           fill=(60, 56, 48), anchor='rm', direction='rtl', language='ar')

    f_t = ft('Cairo-Variable.ttf', 27, 700)
    tag = '33 دقيقة'
    tw = d.textlength(tag, font=f_t, direction='rtl', language='ar')
    x0 = RX - tw - 46
    d.rounded_rectangle([x0, 606, RX, 660], radius=27, fill=TEAL_D + (255,))
    d.text(((x0 + RX) / 2, 633), tag, font=f_t, fill=(248, 244, 234),
           anchor='mm', direction='rtl', language='ar')
    return img


if __name__ == '__main__':
    im = build()
    im.save('/home/user/videos/thumbnail-small-ideas-1280x720.png', optimize=True)
    print('saved', im.size)

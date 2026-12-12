#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة مصغّرة احترافية 1280×720 — نظرية الفستق (النسخة الفنية)."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

W, H = 1280, 720
F = '/home/user/assets/fonts/'
ART = '/home/user/assets/vid/pistachio-art.png'

CREAM = (247, 241, 230)
GREEN_D = (44, 66, 38)
GREEN = (74, 102, 56)
SHELL = (196, 168, 130)
INK = (38, 40, 32)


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
    a = np.clip((y - 0.30) / 0.36, 0, 1) ** 1.35
    a = a[..., None]
    base = np.asarray(img, dtype='float32')
    wash = np.array(CREAM, dtype='float32')[None, None, :]
    img = Image.fromarray(np.clip(base * (1 - a) + wash * a, 0, 255).astype('uint8'))

    d = ImageDraw.Draw(img)
    RX = 1140

    # سطر علوي
    d.text((RX, 132), 'ملخص كتاب', font=ft('Cairo-Variable.ttf', 26, 600),
           fill=GREEN, anchor='rm', direction='rtl', language='ar')

    # العنوان
    f1 = ft('ArefRuqaa-Bold.ttf', 100)
    d.text((RX, 250), 'نظرية', font=f1, fill=INK, anchor='rm',
           direction='rtl', language='ar')
    d.text((RX, 425), 'الفستق', font=f1, fill=GREEN, anchor='rm',
           direction='rtl', language='ar')

    # خط
    d.rounded_rectangle([RX - 230, 490, RX, 493], radius=2, fill=SHELL)

    # المؤلف
    d.text((RX, 556), 'فهد عامر الأحمدي', font=ft('Cairo-Variable.ttf', 40, 800),
           fill=(56, 58, 46), anchor='rm', direction='rtl', language='ar')

    # شارة المدة — أرقام غربية
    f_t = ft('Cairo-Variable.ttf', 27, 700)
    tag = '57 دقيقة'
    tw = d.textlength(tag, font=f_t, direction='rtl', language='ar')
    x0 = RX - tw - 46
    d.rounded_rectangle([x0, 618, RX, 672], radius=27, fill=GREEN + (255,))
    d.text(((x0 + RX) / 2, 645), tag, font=f_t, fill=(250, 246, 236),
           anchor='mm', direction='rtl', language='ar')

    return img


if __name__ == '__main__':
    im = build()
    im.save('/home/user/videos/thumbnail-fustuq-1280x720.png', optimize=True)
    print('saved', im.size)

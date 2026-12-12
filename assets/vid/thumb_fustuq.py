#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صورة مصغّرة 1280x720 ليوتيوب: عنوان ضخم + وجه ميكروفون + شارة مدة."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, sys
sys.path.insert(0, '/home/user/assets/vid')

W, H = 1280, 720
F = '/home/user/assets/fonts/'
NAVY = (26, 36, 62)
TEAL = (32, 116, 110)
CORAL = (224, 88, 78)
CREAM = (253, 248, 240)
GOLD = (222, 168, 80)


def ft(name, size, weight=None):
    f = ImageFont.truetype(F + name, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def build():
    # خلفية متدرجة
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([255, 250, 242]), np.array([240, 228, 210])
    rows = top * (1 - y) + bot * y
    arr = np.repeat(rows[:, None, :], W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, 'RGB').convert('RGBA')

    # دوائر ضوئية
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([-160, -200, 340, 300], fill=TEAL + (22,))
    d.ellipse([W - 300, H - 260, W + 220, H + 160], fill=CORAL + (20,))
    d.ellipse([W - 380, -160, W + 80, 280], fill=GOLD + (16,))
    lay = lay.filter(ImageFilter.GaussianBlur(3))
    img.alpha_composite(lay)

    # خطوط مائلة زخرفية
    ac = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ac)
    for i in range(7):
        x = 40 + i * 190
        ad.line([(x, H), (x + 320, 0)], fill=(NAVY[0], NAVY[1], NAVY[2], 8), width=26)
    img.alpha_composite(ac)

    # الميكروفون (من ملف البناء)
    import build_bg
    mic = build_bg.make_mic(390)
    img.alpha_composite(mic, (70, 155))

    d = ImageDraw.Draw(img)

    # شارة علوية
    lab = 'كتاب مسموع كامل'
    f_lab = ft('Cairo-Variable.ttf', 30, 800)
    tw = d.textlength(lab, font=f_lab, direction='rtl', language='ar')
    x1 = W - 55
    x0 = x1 - tw - 46
    d.rounded_rectangle([x0, 44, x1, 100], radius=28, fill=CORAL + (255,))
    d.text(((x0 + x1) / 2, 72), lab, font=f_lab, fill=(255, 255, 255),
           anchor='mm', direction='rtl', language='ar')

    # العنوان
    CX = 850
    f_sm = ft('ArefRuqaa-Bold.ttf', 44)
    d.text((CX, 128), 'نظرية الفستق', font=f_sm, fill=CORAL,
           anchor='mm', direction='rtl', language='ar')

    f_t = ft('Cairo-Variable.ttf', 100, 1000)
    d.text((CX, 258), '٦١ فكرة', font=f_t, fill=NAVY,
           anchor='mm', direction='rtl', language='ar')
    d.text((CX, 382), 'تغيّر نظرتك', font=f_t, fill=TEAL,
           anchor='mm', direction='rtl', language='ar')

    # شرطة
    d.rounded_rectangle([CX - 120, 470, CX + 120, 477], radius=4, fill=CORAL + (255,))

    # المؤلف
    f_a = ft('Cairo-Variable.ttf', 50, 800)
    d.text((CX, 540), 'فهد عامر الأحمدي', font=f_a, fill=(62, 55, 48),
           anchor='mm', direction='rtl', language='ar')

    # شارة المدة (أسفل يسار)
    dur = '57 دقيقة'
    f_d = ft('Cairo-Variable.ttf', 36, 800)
    tw2 = d.textlength(dur, font=f_d, direction='rtl', language='ar')
    dx1 = 88 + tw2 + 40
    d.rounded_rectangle([88, H - 96, dx1, H - 34], radius=30, fill=NAVY + (235,))
    d.text((88 + 20 + tw2 / 2, H - 65), dur, font=f_d, fill=(255, 255, 255),
           anchor='mm', direction='rtl', language='ar')

    return img


if __name__ == '__main__':
    im = build()
    im.convert('RGB').save('/home/user/videos/thumbnail-fustuq-1280x720.png', optimize=True)
    print('saved', im.size)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خلفية فيديو «نظرية الفستق» — تصميم فني يعبّر عن الكتاب."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1920, 1080
F = 'assets/fonts/'
ART = 'assets/vid/pistachio-art.png'

# لوحة ألوان مستخرجة من صورة الفستق
CREAM = (247, 241, 230)
GREEN_D = (44, 66, 38)      # أخضر داكن من الأوراق
GREEN = (74, 102, 56)       # أخضر الزبدة
GREEN_L = (138, 158, 104)   # أخضر فاتح
SHELL = (196, 168, 130)     # لون القشرة
INK = (38, 40, 32)


def font(name, size, weight=None):
    f = ImageFont.truetype(F + name, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def make_bg(width=W, height=H):
    """يمدّ الصورة الفنية إلى 1920×1080 مع تدرّج كريمي على اليمين."""
    art = Image.open(ART).convert('RGB').resize((W, int(W * 941 / 1672)), Image.LANCZOS)
    canvas = Image.new('RGB', (W, H), CREAM)
    canvas.paste(art, (0, (H - art.height) // 2))

    # تدرّج أفقي يعتّم اليمين تدريجيًا ليكون النص مقروءًا
    y = np.linspace(0, 1, W)[None, :]
    a = np.clip((y - 0.30) / 0.36, 0, 1)            # يبدأ من x=576
    a = (a ** 1.35)[..., None]
    base = np.asarray(canvas, dtype='float32')
    wash = np.array(CREAM, dtype='float32')[None, None, :]
    out = base * (1 - a) + wash * a
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def draw_text(img):
    d = ImageDraw.Draw(img)
    RX = 1700                    # هامش يمين
    CX = 1230                    # مركز عمود النص

    # ── سطر علوي رفيع ─────────────────────────────
    f_kick = font('Cairo-Variable.ttf', 30, 600)
    kick = 'ملخص كتاب  ·  فهد عامر الأحمدي'
    d.text((RX, 206), kick, font=f_kick, fill=GREEN, anchor='rm',
           direction='rtl', language='ar')

    # ── العنوان الرئيسي ───────────────────────────
    f_t1 = font('ArefRuqaa-Bold.ttf', 136)
    d.text((RX, 360), 'نظرية', font=f_t1, fill=INK, anchor='rm',
           direction='rtl', language='ar')
    d.text((RX, 600), 'الفستق', font=f_t1, fill=GREEN, anchor='rm',
           direction='rtl', language='ar')

    # ── خط رفيع ───────────────────────────────────
    d.rounded_rectangle([RX - 300, 690, RX, 694], radius=2, fill=SHELL)

    # ── جملة الوصف ────────────────────────────────
    f_sub = font('Cairo-Variable.ttf', 50, 500)
    d.text((RX, 772), 'كتاب يعلّمك كيف تحكم على الأشياء', font=f_sub,
           fill=(72, 74, 62), anchor='rm', direction='rtl', language='ar')

    # ── شارة أسفل ─────────────────────────────────
    f_tag = font('Cairo-Variable.ttf', 32, 700)
    tag = 'الملخص الكامل  ·  57 دقيقة'
    tw = d.textlength(tag, font=f_tag, direction='rtl', language='ar')
    x0 = RX - tw - 56
    d.rounded_rectangle([x0, 846, RX, 912], radius=33, fill=GREEN + (255,))
    d.text(((x0 + RX) / 2, 879), tag, font=f_tag, fill=(250, 246, 236),
           anchor='mm', direction='rtl', language='ar')

    return img


def add_meter_frame(img):
    """إطار زجاجي رفيع لشريط المؤشر في أسفل الشاشة."""
    d = ImageDraw.Draw(img, 'RGBA')
    y0, y1 = 946, 1040
    x0, x1 = 300, W - 300
    d.rounded_rectangle([x0, y0, x1, y1], radius=47,
                        fill=(255, 255, 255, 96),
                        outline=(GREEN_D[0], GREEN_D[1], GREEN_D[2], 34), width=2)
    for cx in (x0 - 44, x1 + 44):
        d.ellipse([cx - 7, (y0 + y1) // 2 - 7, cx + 7, (y0 + y1) // 2 + 7],
                  fill=(SHELL[0], SHELL[1], SHELL[2], 190))
    return img, (x0, y0, x1, y1)


if __name__ == '__main__':
    img = make_bg()
    img = draw_text(img)
    img, rect = add_meter_frame(img)
    img.convert('RGB').save('assets/vid/bg2.png')
    print('bg2.png', img.size, 'meter', rect)

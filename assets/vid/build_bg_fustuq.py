#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""خلفية فيديو الكتاب المسموع: عنوان جذاب + ميكروفون حديث + منطقة مؤشر الصوت."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

W, H = 1920, 1080
F = 'assets/fonts/'
CREAM_TOP = (253, 248, 240)
CREAM_BOT = (244, 234, 220)
NAVY = (31, 42, 68)
TEAL = (38, 122, 116)
TEAL_D = (26, 88, 84)
CORAL = (222, 92, 84)
CORAL_L = (240, 138, 126)
GOLD = (214, 162, 78)

def font(name, size, weight=None):
    p = F + name
    f = ImageFont.truetype(p, size)
    if weight:
        try: f.set_variation_by_axes([weight])
        except Exception: pass
    return f

# ---------- 1) خلفية متدرجة + حبيبات ----------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    rows = (np.array(CREAM_TOP) * (1 - y) + np.array(CREAM_BOT) * y)
    arr = np.repeat(rows[:, None, :], W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, 'RGB').convert('RGBA')

    # أُزيلت الحبيبات: كانت ترفع حجم الفيديو إلى 8 أضعاف دون أثر بصري
    return img

# ---------- 2) زخارف ----------
def add_shapes(img):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # دوائر ناعمة
    d.ellipse([-260, -300, 520, 480], fill=(TEAL[0], TEAL[1], TEAL[2], 18))
    d.ellipse([W-380, H-420, W+280, H+240], fill=(CORAL[0], CORAL[1], CORAL[2], 16))
    d.ellipse([W-520, -240, W+120, 400], fill=(GOLD[0], GOLD[1], GOLD[2], 14))
    lay = lay.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(lay)

    # قوس رفيع حول الميكروفون
    arc = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc)
    cx, cy = 430, 520
    for r, col, wd in [(300, (TEAL[0], TEAL[1], TEAL[2], 40), 3),
                       (350, (CORAL[0], CORAL[1], CORAL[2], 30), 2)]:
        ad.arc([cx-r, cy-r, cx+r, cy+r], 200, 340, fill=col, width=wd)
    img.alpha_composite(arc)
    return img

# ---------- 3) ميكروفون حديث (رسم متجهي بدقة 4x) ----------
def make_mic(size=520):
    S = size * 4
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = S // 2

    def rr(x0, y0, x1, y1, r, fill, outline=None, w=0):
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=w)

    # ظل أرضي
    sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - S*0.20, S*0.885, cx + S*0.20, S*0.945], fill=(60, 50, 40, 60))
    sh = sh.filter(ImageFilter.GaussianBlur(S*0.012))
    im.alpha_composite(sh)

    # قاعدة
    rr(cx - S*0.145, S*0.855, cx + S*0.145, S*0.895, S*0.020, (TEAL_D[0], TEAL_D[1], TEAL_D[2], 255))
    rr(cx - S*0.115, S*0.836, cx + S*0.115, S*0.868, S*0.016, (TEAL[0], TEAL[1], TEAL[2], 255))

    # ساق
    rr(cx - S*0.022, S*0.560, cx + S*0.022, S*0.845, S*0.012, (48, 82, 96, 255))

    # حلقة التعليق (shock mount)
    mx = S*0.008
    d.ellipse([cx - S*0.235, S*0.245, cx + S*0.235, S*0.625],
              outline=(TEAL_D[0], TEAL_D[1], TEAL_D[2], 255), width=int(S*0.016))
    d.ellipse([cx - S*0.215, S*0.268, cx + S*0.215, S*0.600],
              outline=(TEAL[0], TEAL[1], TEAL[2], 90), width=int(S*0.006))
    # وصلات الحلقة
    for sgn in (-1, 1):
        rr(cx + sgn*S*0.200 - S*0.013, S*0.418, cx + sgn*S*0.200 + S*0.013, S*0.452, S*0.008, (48, 82, 96, 255))

    # جسم الكبسولة
    bx0, by0, bx1, by1 = cx - S*0.132, S*0.170, cx + S*0.132, S*0.640
    rr(bx0, by0, bx1, by1, S*0.132, (44, 74, 92, 255))
    # تدرّج داخلي
    grad = Image.new('RGBA', (int(bx1-bx0), int(by1-by0)), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(int(by1-by0)):
        t = i / max(1, (by1-by0))
        c = (int(58 + 26*(1-t)), int(94 + 30*(1-t)), int(112 + 26*(1-t)), 255)
        gd.line([(0, i), (bx1-bx0, i)], fill=c)
    mask = Image.new('L', grad.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, grad.size[0]-1, grad.size[1]-1], radius=int(S*0.132), fill=255)
    im.paste(grad, (int(bx0), int(by0)), mask)

    # شبكة الغريل
    grille = Image.new('RGBA', im.size, (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(grille)
    step = S*0.030
    yy = by0 + S*0.045
    while yy < S*0.470:
        xx = bx0 + S*0.035
        row = 0
        while xx < bx1 - S*0.020:
            ox = (S*0.015 if row % 2 else 0)
            fx = xx + ox
            if bx0 + S*0.028 < fx < bx1 - S*0.028:
                r = S*0.0072
                gd2.ellipse([fx - r, yy - r, fx + r, yy + r], fill=(150, 190, 205, 190))
            xx += step
            row += 1
        yy += step * 0.86
    im.alpha_composite(grille)

    # لمعة جانبية
    hi = Image.new('RGBA', im.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hi)
    hd.rounded_rectangle([bx0 + S*0.030, by0 + S*0.050, bx0 + S*0.058, by1 - S*0.050],
                         radius=S*0.014, fill=(255, 255, 255, 46))
    im.alpha_composite(hi)

    # طوق مرجاني
    rr(cx - S*0.140, S*0.492, cx + S*0.140, S*0.528, S*0.018, (CORAL[0], CORAL[1], CORAL[2], 255))
    rr(cx - S*0.140, S*0.528, cx + S*0.140, S*0.546, S*0.009, (CORAL_L[0], CORAL_L[1], CORAL_L[2], 210))

    # شارة صغيرة أعلى (LED)
    d.ellipse([cx + S*0.070, S*0.212, cx + S*0.104, S*0.246], fill=GOLD + (255,))
    d.ellipse([cx + S*0.078, S*0.220, cx + S*0.096, S*0.238], fill=(255, 246, 220, 255))

    return im.resize((size, size), Image.LANCZOS)

# ---------- 4) النصوص ----------
def draw_text_layer(img):
    d = ImageDraw.Draw(img)
    RX = W - 190           # هامش يمين
    CX = 1130              # مركز عمود النص

    # شريط علوي صغير
    lab = 'ملخص كتاب مسموع'
    f_lab = font('Cairo-Variable.ttf', 34, 700)
    tw = d.textlength(lab, font=f_lab, direction='rtl', language='ar')
    pad = 30
    bx0 = RX - tw - pad*2
    d.rounded_rectangle([bx0, 120, RX, 190], radius=35, fill=CORAL + (255,))
    d.text(((bx0 + RX)/2, 155), lab, font=f_lab, fill=(255, 255, 255),
           anchor='mm', direction='rtl', language='ar')

    # العنوان الأصلي الصغير
    f_orig = font('ArefRuqaa-Bold.ttf', 54)
    d.text((CX, 232), 'نظرية الفستق', font=f_orig, fill=CORAL,
           anchor='mm', direction='rtl', language='ar')

    # العنوان الكبير — خط واحد لكل سطر، تَباعد ثابت 152px
    f_title = font('Cairo-Variable.ttf', 100, 1000)
    for i, (ln, col) in enumerate([('٦١ فكرة', NAVY),
                                   ('تغيّر نظرتك', TEAL),
                                   ('إلى الحياة', TEAL)]):
        d.text((CX, 352 + i * 152), ln, font=f_title, fill=col,
               anchor='mm', direction='rtl', language='ar')

    # خط تحت العنوان
    y = 732
    d.rounded_rectangle([CX - 150, y, CX + 150, y + 7], radius=4, fill=CORAL + (255,))
    globals()['_Y_AUTH'] = y + 78

    globals()['_Y_AUTH'] = y + 78

    # اسم المؤلف
    ya = globals().get('_Y_AUTH', 800)
    f_auth = font('Cairo-Variable.ttf', 58, 800)
    d.text((CX, ya), 'فهد عامر الأحمدي', font=f_auth, fill=(70, 62, 54),
           anchor='mm', direction='rtl', language='ar')

    # سطر ثانوي
    f_sub = font('Cairo-Variable.ttf', 38, 600)
    d.text((CX, globals().get('_Y_AUTH', 800) + 66), 'ملخص كامل  ·  عشر حلقات صوتية', font=f_sub,
           fill=(120, 110, 100), anchor='mm', direction='rtl', language='ar')

    return img

# ---------- 5) إطار المؤشر (ثابت) ----------
def add_meter_frame(img):
    d = ImageDraw.Draw(img)
    y0, y1 = 946, 1040
    x0, x1 = 300, W - 300
    d.rounded_rectangle([x0, y0, x1, y1], radius=47, fill=(255, 255, 255, 150),
                        outline=(NAVY[0], NAVY[1], NAVY[2], 26), width=3)
    # أطراف زخرفية صغيرة
    for cx in (x0 - 46, x1 + 46):
        d.ellipse([cx - 9, (y0+y1)//2 - 9, cx + 9, (y0+y1)//2 + 9],
                  fill=(CORAL[0], CORAL[1], CORAL[2], 130))
    return img, (x0, y0, x1, y1)

if __name__ == '__main__':
    img = make_bg()
    img = add_shapes(img)
    mic = make_mic(500)
    img.alpha_composite(mic, (180, 250))
    img = draw_text_layer(img)
    img, rect = add_meter_frame(img)
    os.makedirs('assets/vid', exist_ok=True)
    img.convert('RGB').save('assets/vid/bg-fustuq.png')
    print('bg.png', img.size, 'meter rect', rect)
    # معاينة مع أعمدة تجريبية
    prev = img.copy()
    dd = ImageDraw.Draw(prev)
    x0, y0, x1, y1 = rect
    n = 56
    gap = 6
    bw = (x1 - x0 - 60 - gap*(n-1)) / n
    rng = np.random.default_rng(3)
    for i in range(n):
        hgt = (0.25 + 0.7*rng.random()) * (y1 - y0 - 26)
        bx = x0 + 30 + i*(bw+gap)
        col = CORAL if i % 6 else TEAL
        dd.rounded_rectangle([bx, (y0+y1)/2 - hgt/2, bx+bw, (y0+y1)/2 + hgt/2],
                             radius=bw/2, fill=col+(235,))
    prev.convert('RGB').save('assets/vid/preview.png')
    print('preview.png ok')

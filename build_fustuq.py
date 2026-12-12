#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_fustuq.py — بناء فيديو «نظرية الفستق» (1080p / 720p).

المفتاح: تحليل الطيف دفعةً واحدة بـ numpy (strided frames) بدل حلقة على
~86,000 إطار. عبرت هذه الخطوة من ساعات إلى أقل من دقيقة.
"""
import os, sys, subprocess, tempfile, wave, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BG = ROOT / 'assets/vid/bg-fustuq.png'
AUDIO = ROOT / 'audio/fustuq-full.mp3'
FPS = 25
DUR = 3448.8            # 57:28.8

# هندسة المؤشر (نفس قالب الكتاب التاسع)
X0, Y0, X1, Y1 = 300, 946, 1620, 1040
PW, PH = X1 - X0, Y1 - Y0
N_BARS, PAD, GAP = 64, 34, 5
BW = (PW - PAD * 2 - GAP * (N_BARS - 1)) / N_BARS
CORAL, TEAL, GOLD = (222, 92, 84), (38, 122, 116), (214, 162, 78)


def ff():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def read_audio(path):
    import imageio_ffmpeg, numpy as np
    wav = tempfile.mktemp(suffix='.wav')
    subprocess.run([ff(), '-y', '-i', str(path), '-ac', '1', '-ar', '16000',
                    '-f', 'wav', wav], capture_output=True, check=True)
    w = wave.open(wav, 'rb')
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype('float32') / 32768.0
    w.close()
    os.remove(wav)
    return x, sr


def bands_fast(x, sr, fps, n):
    """STFT بالقطع (chunks) — يتفادى انفجار الذاكرة على الملفات الطويلة."""
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view

    hop = int(sr / fps)
    nfft = 1024
    need = (len(x) // hop) * hop + nfft
    if need > len(x):
        x = np.pad(x, (0, need - len(x)))
    frames = len(x) // hop
    wnd = np.hanning(nfft).astype('float32')
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    edges = np.geomspace(70, 6000, n + 1)
    masks = [(freqs >= edges[b]) & (freqs < edges[b + 1]) for b in range(n)]

    out = np.zeros((frames, n), dtype='float32')
    CH = 20000                              # إطارات لكل قطعة
    for s0 in range(0, frames, CH):
        e0 = min(s0 + CH, frames)
        seg = x[s0 * hop:e0 * hop + nfft]
        win = sliding_window_view(seg, nfft)[::hop][:e0 - s0]
        spec = np.abs(np.fft.rfft(win * wnd, axis=1)).astype('float32')
        for b in range(n):
            m = masks[b]
            if m.any():
                out[s0:e0, b] = spec[:, m].mean(axis=1)
        del win, spec

    out = np.log1p(out * 45)
    p97 = np.percentile(out, 97, axis=0) + 1e-6
    out = np.clip(out / p97[None, :], 0, 1)

    # تنعيم أُسّي غير متماثل (الارتفاع أسرع من الهبوط)
    rise_fall = np.array(0.62, dtype='float32')
    sm = out.copy()
    prev = np.zeros(n, dtype='float32')
    for i in range(frames):
        cur = out[i]
        prev = np.where(cur > prev, 0.62 * cur + 0.38 * prev,
                        0.80 * prev + 0.20 * cur)
        sm[i] = prev
    return 0.10 + 0.90 * sm, frames


def build_meter(audio_path, out_path, dur):
    """يرسم شريط المؤشر فوق قصاصة الخلفية -> فيديو لصقة (lossless)."""
    from PIL import Image, ImageDraw
    base = Image.open(BG).convert('RGB').crop((X0, Y0, X1, Y1))
    t = time.time()
    x, sr = read_audio(audio_path)
    lv, frames = bands_fast(x, sr, FPS, N_BARS)
    frames = min(frames, int(dur * FPS))
    print(f'  تحليل: {time.time()-t:.1f}s — {frames} إطار', flush=True)

    # أشكال جاهزة لكل مستوى -> لصق سريع
    LEVELS = 128
    sprites = {}
    for col in (CORAL, TEAL, GOLD):
        for L in range(LEVELS):
            h = max(7.0, (L / (LEVELS - 1)) * (PH - 24))
            s = Image.new('RGBA', (int(BW) + 2, PH), (0, 0, 0, 0))
            d = ImageDraw.Draw(s)
            d.rounded_rectangle([0, (PH - h) / 2, BW, (PH + h) / 2],
                                radius=BW / 2, fill=col + (255,))
            sprites[(col, L)] = s
    # لون كل عمود ثابت
    bar_col = [TEAL if b % 7 == 3 else CORAL for b in range(N_BARS)]
    for b in range(0, N_BARS, 21):
        bar_col[b] = GOLD
    bar_x = [int(round(PAD + b * (BW + GAP))) - 1 for b in range(N_BARS)]

    # بثّ الإطارات مباشرةً إلى ffmpeg — يتفادى ملفًا خامًا بحجم 44 GB
    proc = subprocess.Popen([ff(), '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                             '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '16',
                             '-pix_fmt', 'yuv420p', str(out_path)],
                            stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    t = time.time()
    for i in range(frames):
        im = base.copy()
        row = lv[i]
        for b in range(N_BARS):
            L = int(row[b] * (LEVELS - 1))
            im.paste(sprites[(bar_col[b], L)], (bar_x[b], 0), sprites[(bar_col[b], L)])
        proc.stdin.write(im.tobytes())
        if i % 20000 == 0 and i:
            print(f'    {i}/{frames}  ({time.time()-t:.0f}s)', flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode:
        print('  فشل مخرج المؤشر'); sys.exit(1)
    print(f'  رسم: {time.time()-t:.0f}s', flush=True)


def main():
    args = sys.argv[1:]
    dur = DUR
    if '--sample' in args:
        dur = float(args[args.index('--sample') + 1])
    out = ROOT / os.environ.get('OUT_VIDEO', 'videos/fustuq-theory-1080p-YOUTUBE.mp4')
    preset = os.environ.get('X264_PRESET', 'medium')
    crf = os.environ.get('X264_CRF', '23')
    maxrate = os.environ.get('X264_MAXRATE', '2500k')
    scale = os.environ.get('V_SCALE', '')

    work = Path(tempfile.mkdtemp(prefix='fustuq_'))
    meter = work / 'meter.mp4'

    print('[1/3] مؤشر الصوت...', flush=True)
    build_meter(AUDIO, meter, dur)

    print('[2/3] الترميز...', flush=True)
    pre_bg = f"scale={scale}," if scale else ""
    pre_m = f"scale={scale}," if scale else ""
    fc = (f"[0:v]{pre_bg}setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[bg];"
          f"[1:v]{pre_m}setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[m];"
          f"[bg][m]overlay={X0}:{Y0},fade=t=in:st=0:d=1.5,"
          f"fade=t=out:st={max(0, dur - 3)}:d=3.0,format=yuv420p[v]")
    t = time.time()
    r = subprocess.run([
        ff(), '-y', '-loop', '1', '-framerate', str(FPS), '-i', str(BG),
        '-i', str(meter), '-i', str(AUDIO),
        '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1',
        '-preset', preset, '-crf', crf, '-maxrate', maxrate, '-bufsize', '5000k',
        '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-r', str(FPS), '-g', '50', '-keyint_min', '25', '-sc_threshold', '0',
        '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
        '-t', str(dur), str(out)],
        capture_output=True, text=True)
    print(f'  {time.time()-t:.0f}s', flush=True)
    if r.returncode:
        print(r.stderr[-2000:]); sys.exit(1)

    print(f'\n✓ {out}  {out.stat().st_size/1e6:.1f} MB — {dur/60:.1f} min', flush=True)


if __name__ == '__main__':
    main()

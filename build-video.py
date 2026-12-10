#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build-video.py
================
يعيد بناء فيديو يوتيوب كامل (35 دقيقة، 1080p) من المصادر الموجودة في المستودع.

المتطلبات:
    pip install pillow numpy imageio-ffmpeg

الاستخدام:
    python3 build-video.py                  # الفيديو الكامل
    python3 build-video.py --sample 300      # مقتطف 5 دقائق
    python3 build-video.py --check           # التحقق من المتطلبات فقط

المخرجات:
    videos/كيف-تصبح-غنيا-كتاب-مسموع.mp4
"""
import os, sys, subprocess, tempfile, wave, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BG = ROOT / 'assets/vid/bg.png'
AUDIO = ROOT / 'audio/كتاب-كيف-تصبح-غنيا-صوتي.mp3'
OUT = ROOT / 'videos/كيف-تصبح-غنيا-كتاب-مسموع.mp4'
FULL_DUR = 2103.4
FPS = 25

# هندسة المؤشر
X0, Y0, X1, Y1 = 300, 946, 1620, 1040
PW, PH = X1 - X0, Y1 - Y0
N_BARS, PAD, GAP = 64, 34, 5
BW = (PW - PAD * 2 - GAP * (N_BARS - 1)) / N_BARS
CORAL, TEAL, GOLD = (222, 92, 84), (38, 122, 116), (214, 162, 78)


def require():
    try:
        import numpy, PIL, imageio_ffmpeg  # noqa
    except ImportError as e:
        print(f'✗ مكتبة ناقصة: {e.name}')
        print('  شغّل: pip install pillow numpy imageio-ffmpeg')
        sys.exit(1)
    for p, label in [(BG, 'خلفية الفيديو'), (AUDIO, 'ملف الصوت')]:
        if not p.exists():
            print(f'✗ مفقود: {p}  ({label})')
            sys.exit(1)
    print('✓ كل المتطلبات متوفرة')


def read_audio(path):
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    wav = tempfile.mktemp(suffix='.wav')
    subprocess.run([FF, '-y', '-i', str(path), '-ac', '1', '-ar', '16000',
                    '-f', 'wav', wav], capture_output=True, check=True)
    w = wave.open(wav, 'rb')
    sr = w.getframerate()
    import numpy as np
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype('float32') / 32768.0
    w.close()
    os.remove(wav)
    return x, sr


def bands(x, sr, fps, n):
    """يحلّل الطيف إلى n نطاق لوغاريتمي لكل إطار."""
    import numpy as np
    hop = int(sr / fps)
    frames = len(x) // hop
    nfft = 1024
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    edges = np.geomspace(70, 6000, n + 1)
    wnd = np.hanning(nfft).astype('float32')
    out = np.zeros((frames, n), dtype='float32')
    for i in range(frames):
        seg = x[i * hop:i * hop + nfft]
        if len(seg) < nfft:
            seg = np.pad(seg, (0, nfft - len(seg)))
        mag = np.abs(np.fft.rfft(seg * wnd))
        for b in range(n):
            m = (freqs >= edges[b]) & (freqs < edges[b + 1])
            out[i, b] = mag[m].mean() if m.any() else 0.0
    out = np.log1p(out * 45)
    p97 = np.percentile(out, 97, axis=0) + 1e-6
    out = np.clip(out / p97[None, :], 0, 1)
    sm = np.zeros_like(out)
    prev = np.zeros(n, dtype='float32')
    for i in range(frames):
        cur = out[i]
        prev = np.where(cur > prev, 0.62 * cur + 0.38 * prev, 0.80 * prev + 0.20 * cur)
        sm[i] = prev
    return 0.10 + 0.90 * sm, frames


def make_meter(audio_path, out_path, dur):
    """يرسم المؤشر فوق قصاصة الخلفية -> فيديو لصقة."""
    import imageio_ffmpeg
    from PIL import Image, ImageDraw
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    base = Image.open(BG).convert('RGB').crop((X0, Y0, X1, Y1))
    x, sr = read_audio(audio_path)
    lv, frames = bands(x, sr, FPS, N_BARS)
    frames = min(frames, int(dur * FPS))
    print(f'  {frames} إطار', flush=True)
    cmd = [FF, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18',
           '-pix_fmt', 'yuv420p', str(out_path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                         stderr=subprocess.PIPE)
    midy = PH / 2
    maxh = PH - 24
    for i in range(frames):
        im = base.copy()
        d = ImageDraw.Draw(im)
        for b in range(N_BARS):
            v = float(lv[i, b])
            h = max(7.0, v * maxh)
            bx = PAD + b * (BW + GAP)
            col = TEAL if b % 7 == 3 else CORAL
            if b % 21 == 0:
                col = GOLD
            d.rounded_rectangle([bx, midy - h / 2, bx + BW, midy + h / 2],
                                radius=BW / 2, fill=col)
        p.stdin.write(im.tobytes())
        if i % 5000 == 0:
            print(f'    {i}/{frames}', flush=True)
    p.stdin.close()
    p.wait()
    if p.returncode:
        print(p.stderr.read().decode()[-800:])
        sys.exit(1)


def main():
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    args = sys.argv[1:]
    if '--check' in args:
        require()
        return

    dur = FULL_DUR
    if '--sample' in args:
        dur = float(args[args.index('--sample') + 1])
    require()

    work = Path(tempfile.mkdtemp(prefix='bookvid_'))
    meter = work / 'meter.mp4'
    raw = work / 'raw.mp4'

    print('[1/3] تحليل الصوت ورسم المؤشر...', flush=True)
    make_meter(AUDIO, meter, dur)

    print('[2/3] الترميز 1080p...', flush=True)
    fc = (f"[0:v]scale=1920:1080,setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[bg];"
          f"[1:v]setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[m];"
          f"[bg][m]overlay={X0}:{Y0},fade=t=in:st=0:d=1.5,"
          f"fade=t=out:st={max(0, dur - 3)}:d=3.0,format=yuv420p[v]")
    t = time.time()
    r = subprocess.run([
        FF, '-y', '-loop', '1', '-framerate', str(FPS), '-i', str(BG),
        '-i', str(meter), '-i', str(AUDIO),
        '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
        '-c:v', 'libx264', '-profile:v', 'high', '-level:v', '4.1',
        '-preset', 'medium', '-crf', '23', '-maxrate', '2500k', '-bufsize', '5000k',
        '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-r', str(FPS), '-g', '50', '-keyint_min', '25', '-sc_threshold', '0',
        '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
        '-t', str(dur), str(raw)], capture_output=True, text=True)
    print(f'  انتهى في {time.time()-t:.0f} ثانية', flush=True)
    if r.returncode:
        print(r.stderr[-1500:])
        sys.exit(1)

    print('[3/3] إعداد faststart...', flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    r2 = subprocess.run([FF, '-y', '-i', str(raw), '-c', 'copy',
                         '-movflags', '+faststart', str(OUT)],
                        capture_output=True, text=True)
    if r2.returncode:
        print(r2.stderr[-800:])
        sys.exit(1)

    size = OUT.stat().st_size / 1e6
    print(f'\n✓ {OUT}')
    print(f'  {size:.1f} م.ب — {dur/60:.1f} دقيقة — 1080p')


if __name__ == '__main__':
    main()

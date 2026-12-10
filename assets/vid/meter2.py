#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يرسم مؤشر الصوت فوق قصاصة الخلفية نفسها (بلا قناة شفافية) -> فيديو صغير وسريع."""
import numpy as np, subprocess, os, sys, wave, tempfile
from PIL import Image, ImageDraw
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
AUDIO = 'audio/كتاب-كيف-تصبح-غنيا-صوتي.mp3'
BG = 'assets/vid/bg.png'
OUT = 'assets/vid/meter_patch.mp4'

X0, Y0, X1, Y1 = 300, 946, 1620, 1040
PW, PH = X1 - X0, Y1 - Y0
N_BARS, PAD, GAP = 64, 34, 5
INNER_W = PW - PAD * 2
BW = (INNER_W - GAP * (N_BARS - 1)) / N_BARS
MIDY = PH / 2
MAXH = PH - 24
CORAL, TEAL, GOLD = (222, 92, 84), (38, 122, 116), (214, 162, 78)
FPS = 25


def read_audio(path):
    wav = tempfile.mktemp(suffix='.wav')
    subprocess.run([FF, '-y', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'wav', wav],
                   capture_output=True, check=True)
    w = wave.open(wav, 'rb'); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    w.close(); os.remove(wav)
    return x, sr


def bands(x, sr, fps, n):
    win = int(sr / fps)
    hop = win
    frames = len(x) // hop
    nfft = 1024
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    edges = np.geomspace(70, 6000, n + 1)
    wnd = np.hanning(nfft).astype(np.float32)
    out = np.zeros((frames, n), dtype=np.float32)
    for i in range(frames):
        seg = x[i*hop:i*hop+nfft]
        if len(seg) < nfft:
            seg = np.pad(seg, (0, nfft - len(seg)))
        mag = np.abs(np.fft.rfft(seg * wnd))
        for b in range(n):
            m = (freqs >= edges[b]) & (freqs < edges[b+1])
            out[i, b] = mag[m].mean() if m.any() else 0.0
    out = np.log1p(out * 45)
    p97 = np.percentile(out, 97, axis=0) + 1e-6
    out = np.clip(out / p97[None, :], 0, 1)
    sm = np.zeros_like(out); prev = np.zeros(n, dtype=np.float32)
    for i in range(frames):
        cur = out[i]
        prev = np.where(cur > prev, 0.62*cur + 0.38*prev, 0.80*prev + 0.20*cur)
        sm[i] = prev
    return 0.10 + 0.90 * sm, frames


def main():
    base = Image.open(BG).convert('RGB').crop((X0, Y0, X1, Y1))
    x, sr = read_audio(AUDIO)
    dur = len(x) / sr
    lv, frames = bands(x, sr, FPS, N_BARS)
    frames = min(frames, int(dur * FPS))
    print(f'{dur/60:.2f} دقيقة | {frames} إطار', flush=True)

    cmd = [FF, '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
           '-s', f'{PW}x{PH}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18',
           '-pix_fmt', 'yuv420p', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                         stderr=subprocess.PIPE)
    try:
        for i in range(frames):
            im = base.copy()
            d = ImageDraw.Draw(im)
            for b in range(N_BARS):
                v = float(lv[i, b])
                h = max(7.0, v * MAXH)
                bx = PAD + b * (BW + GAP)
                col = TEAL if b % 7 in (3,) else CORAL
                if b % 21 == 0:
                    col = GOLD
                d.rounded_rectangle([bx, MIDY - h/2, bx + BW, MIDY + h/2],
                                    radius=BW/2, fill=col)
            p.stdin.write(im.tobytes())
            if i % 5000 == 0:
                print(f'  {i}/{frames}', flush=True)
    except BrokenPipeError:
        print('BrokenPipe', flush=True)
    p.stdin.close()
    err = p.stderr.read().decode()[-600:]
    rc = p.wait()
    print('rc', rc, err if rc else '', flush=True)
    print('حجم:', os.path.getsize(OUT)/1e6, 'MB', flush=True)


if __name__ == '__main__':
    main()

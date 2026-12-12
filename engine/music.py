"""Original dark-cinematic loop: pad + piano arpeggio + pulse + build. Usage: music.py seconds out.wav"""
import sys, wave, numpy as np
SR = 44100
dur = float(sys.argv[1]); n = int(SR * dur); t = np.arange(n) / SR
mix = np.zeros(n)
def note(m): return 440 * 2 ** ((m - 69) / 12)
PRESETS = {"dark": [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],
           "epic": [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]],
           "hope": [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]}
chords = PRESETS[sys.argv[3] if len(sys.argv) > 3 else "dark"]
bar = 2.5
def env(start, length, a=0.6, r=1.0):
    e = np.zeros(n); i0 = int(start * SR); i1 = min(n, int((start + length + r) * SR))
    tt = t[i0:i1] - start
    e[i0:i1] = np.clip(tt / a, 0, 1) * np.where(tt > length, np.exp(-(tt - length) * 3 / r), 1)
    return e
def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    # one-pole filter, vectorised via cumulative trick is unstable; use scipy-free loop in chunks
    from itertools import accumulate
    return np.array(list(accumulate(x, lambda p, v: p + a * (v - p))))
# pad
pad = np.zeros(n)
for k in range(int(dur / bar) + 1):
    ch = chords[k % 4]; st = k * bar
    e = env(st, bar, a=0.8, r=0.8)
    if e.max() == 0: continue
    for m in ch + [ch[0] - 12]:
        for det in (-0.12, 0.12):
            f = note(m) * 2 ** (det / 12)
            pad += e * (2 * ((t * f) % 1) - 1) * 0.05
pad = lowpass(pad, 0.06)
mix += pad
# piano-ish arpeggio (8ths at 96 bpm)
step = 60 / 96 / 2
for i in range(int(dur / step)):
    st = i * step; k = int(st / bar); ch = chords[k % 4]
    m = ch[[0, 1, 2, 1, 2, 0, 2, 1][i % 8]] + 12
    i0 = int(st * SR); L = min(n - i0, int(1.6 * SR))
    if L <= 0: continue
    tt = t[:L]; f = note(m)
    v = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 3.2)
    vel = 0.13 if i % 2 == 0 else 0.09
    mix[i0:i0 + L] += v * vel * min(1, 0.4 + st / 6)
# sub bass + kick pulse building from 4s
for k in range(int(dur / bar) + 1):
    st = k * bar; f = note(chords[k % 4][0] - 24)
    e = env(st, bar * 0.9, a=0.05, r=0.3)
    mix += e * np.sin(2 * np.pi * f * t) * 0.16 * min(1, st / 5)
beat = 60 / 96
for i in range(int(dur / beat)):
    st = i * beat
    if st < 4 or st > dur - 2.4: continue
    i0 = int(st * SR); L = min(n - i0, int(0.4 * SR)); tt = t[:L]
    mix[i0:i0 + L] += np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * 0.45 * min(1, (st - 4) / 6 + 0.3)
# final swell
mix += env(dur - 3, 3, a=1.5, r=0.1) * np.sin(2 * np.pi * note(69) * t) * 0.06
fade = np.clip((dur - t) / 1.2, 0, 1) * np.clip(t / 0.3, 0, 1)
mix *= fade
mix = np.tanh(mix * 1.3); mix /= np.abs(mix).max() / 0.85
st = np.stack([mix, np.roll(mix, 300) * 0.96], 1)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())

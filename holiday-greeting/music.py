"""30초 배경음 합성: 72BPM 4/4박자 9마디, 오르골 + 패드. 외부 음원을 쓰지 않는다."""
import os, wave
import numpy as np
SR, DUR = 44100, 30
BEAT = 60 / 72
rng = np.random.default_rng(3)
mix = np.zeros((SR * DUR + SR * 6, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(sig, at, pan=0.0):
    i = int(at * SR); sig = sig[: len(mix) - i]
    mix[i:i + len(sig), 0] += sig * np.sqrt((1 - pan) / 2)
    mix[i:i + len(sig), 1] += sig * np.sqrt((1 + pan) / 2)

def bell(m, vol, d=2.6):
    t = np.arange(int(SR * d)) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t)*np.exp(-2.2*t) + .32*np.sin(2*np.pi*f*3.01*t)*np.exp(-6*t) + .12*np.sin(2*np.pi*f*5.4*t)*np.exp(-14*t)
    return s * vol * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .1)

def pad(m, vol, d):
    t = np.arange(int(SR * d)) / SR; f = hz(m)
    s = sum(np.sin(2*np.pi*f*k*(1+c)*t + k) / k**2 for k in (1, 2, 3) for c in (-.0015, .0015))
    return s * vol * np.minimum(1, t / 1.1) * np.minimum(1, (d - t) / 1.2)

F, CE, DM, BB, C = (41,57,60,65), (40,55,60,67), (38,57,62,65), (34,58,62,65), (36,55,60,64)
bars = [F, CE, DM, BB, F, DM, BB, C, F]
# 직접 만든 선율: (박자, 음)
tune = [[(0,72),(1.5,74),(2,77)], [(0,76),(2,72)], [(0,74),(1.5,77),(2,81)], [(0,79),(1,77),(2,74)],
        [(0,72),(1.5,77),(2,81)], [(0,82),(1,81),(2,77)], [(0,79),(1.5,77),(2,74)], [(0,76),(1,79),(2,84)], [(0,81),(1,84),(2,89)]]
for b, ch in enumerate(bars):
    t0 = b * 4 * BEAT
    for m in ch: add(pad(m, .055 if m > 45 else .1, 4 * BEAT + 1.2), t0, 0)
    arp = [ch[1], ch[2], ch[3], ch[2]] * 2
    for i, m in enumerate(arp if b < 8 else arp[:4]): add(bell(m + 12, .075), t0 + i * BEAT / 2 + rng.normal(0, .004), -.35 if i % 2 else .35)
    for q, m in tune[b]: add(bell(m, .2, 3.2), t0 + q * BEAT, .05)
n = int(SR * 2.4); L = len(mix) + n
ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 2.6)[:, None]
fr = np.fft.rfftfreq(L, 1 / SR)[:, None]
wet = np.fft.irfft(np.fft.rfft(mix, L, 0) * np.fft.rfft(ir, L, 0) / (1 + (fr / 2800) ** 2), L, 0)
wet *= .45 * np.sqrt((mix ** 2).mean() / (wet ** 2).mean())
y = (mix + wet[:len(mix)])[:SR * DUR]
t = np.arange(len(y)) / SR
y *= (np.minimum(1, t / .4) * np.clip((DUR - t) / 2.2, 0, 1))[:, None]
y *= .7 / np.abs(y).max()
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

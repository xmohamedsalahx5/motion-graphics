"""audio.py -> build/mix.wav: the voice on top, untouched in time; a small generated band under it that ducks when he speaks; one sound for every contact in the picture.
117.4 BPM is not arbitrary: with it both big moments (Claude lands 15.86 -> bar 15.61, three hours 29.92) start a bar."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, '..')); sys.path.insert(0, 'engine'); from sound import *; import sound as SD
DUR = 41.2; BAR = (29.92 - 15.61) / 7; B = BAR / 4; T0 = 15.61 - 8 * BAR; n = int(DUR * SR)
MUS = np.zeros((n + SR * 3, 2)); FX = []
def put(t, x, db, pan=0.):
    if t * SR + len(x) <= 0 or t < 0 and int(-t * SR) >= len(x): return
    if t < 0: x = x[int(-t * SR):]; t = 0
    x = x / np.abs(x).max() * 10 ** (db / 20); i = int(t * SR); x = x[:len(MUS) - i]; a = (pan + 1) * np.pi / 4; MUS[i:i + len(x), 0] += x * np.cos(a) * 1.41; MUS[i:i + len(x), 1] += x * np.sin(a) * 1.41
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(): t = T(.32); return np.sin(2 * np.pi * (47 * t + 110 * .028 * (1 - np.exp(-t / .028)))) * np.exp(-t / .10) + .2 * bp(nz(.32), 1500, 5000) * np.exp(-t / .004)
def clap(): x = bp(nz(.22), 900, 5200); t = T(.22); return x * (np.exp(-t / .055) + sum(.8 * (t > d) * np.exp(-np.maximum(t - d, 0) / .006) for d in (.0, .011, .022)))
def hh(o=0): d = .16 if o else .05; return bp(nz(d), 7000, 14000) * np.exp(-T(d) / (.05 if o else .012))
def bass(m, d): t = T(d); w = f(m); x = np.tanh(1.8 * (np.sin(2 * np.pi * w * t) + .35 * np.sin(4 * np.pi * w * t))); return x * np.minimum(1, t / .006) * np.exp(-t / (d * .9)) * np.minimum(1, (d - t) / .02)
def pluck(m): t = T(.55); w = f(m); return sum(np.sin(2 * np.pi * w * k * t) * np.exp(-t * (5 + 4.5 * k)) / k ** 1.25 for k in range(1, 7)) * np.minimum(1, t / .002)
def pad(ms, d): t = T(d); x = sum(np.sin(2 * np.pi * f(m) * (1 + e) * t + i) for i, m in enumerate(ms) for e in (-.0016, .0016)); return x * np.minimum(1, t / .25) * np.minimum(1, (d - t) / .3)
CH = [(45, (60, 64, 67, 71)), (41, (60, 64, 65, 69)), (36, (59, 60, 64, 67)), (43, (59, 62, 67, 69))]   # Am7 Fmaj7 Cmaj7 G
bars = round((DUR - T0) / BAR)
for b in range(bars + 1):
    t = T0 + b * BAR
    if t > 39.9: break
    r, ch = CH[b % 4]; full = 15.5 < t < 19.3 or 29.8 < t < 38.5; quiet = 19.5 < t < 23.4; dead = 28.6 < t + .1 < 29.8 or 27.8 < t < 28.0
    mid = not full and not quiet and t > 1.5
    if quiet: put(t, pad([m - 12 for m in ch], BAR + .3), -25); put(t, bass(r, BAR), -20); continue
    for i, s in enumerate((0, 1.5, 2.5, 3) if full else (0, 2.5)): put(t + s * B, bass(r + (12 if i == 2 and full else 0), B * (.9 if full else 1.3)), -11 if full else -14)
    pat = [(0, 0), (.5, 2), (1, 3), (1.5, 1), (2, 2), (2.5, 0), (3, 3), (3.5, 2)]
    for k, (s, i) in enumerate(pat): (full or k % 2 == 0 or k in (3,)) and put(t + s * B, pluck(ch[i] + (12 if full and k % 3 == 0 else 0)), -19 if full else -21, .4 * (-1) ** k)
    for s in range(4):
        if full or mid: put(t + s * B, kick(), -7 if full else -11) if (full or s in (0, 2)) else None
        if (full or (mid and t > 6)) and s in (1, 3): put(t + s * B, clap(), -17 if full else -22, .1)
        if full or mid: put(t + (s + .5) * B, hh(), -24 if full else -28, -.25)
    if full: put(t, pad(ch, BAR + .2), -28)
MUS = MUS[:n]
t = np.arange(n) / SR
def gate(a, b, fa=.05, fb=.08): return 1 - np.clip((t - a) / fa, 0, 1) * np.clip((b - t) / fb, 0, 1)
G = gate(19.36, 19.80, .03, .3) * gate(28.66, 29.90, .05, .02) * np.clip((DUR - t) / .9, 0, 1) ** 1.2; MUS *= G[:, None]
put(39.29 + .44, pluck(72), -13); [put(39.73 + i * .11, pluck(m), -14, .3 * (-1) ** i) for i, m in enumerate((72, 76, 79, 84))] if False else None
# ---- contacts: (time, kind, strength dB, pan)
def q(t, x, db, p=0.): cue(t, x, db, p)
def land(t, big=0, p=0.): q(t, thud(), -7 + big, p); q(t, wood(190), -14 + big, p)
def boing(t, hi=0, p=0.): q(t, pop(300 + 60 * hi), -15, p); q(t, marimba(392 * 2 ** (hi / 12)), -21, p)
def whoosh(t, d=.32, db=-15): q(t - d * .75, air(d, 350, 6000, .7), db)
def key_(t): q(t, click(1100 + 200 * rng.random()), -24, .2)
from math import pi
land(.40, 3); q(.40, glass(1250), -26); boing(1.12, 0); land(1.42, 2); q(1.42, glass(1568), -22)
[whoosh(x) for x in (2.12, 4.99, 6.30, 11.77, 15.52, 16.45, 22.57, 24.59, 34.97, 37.24)]
[q(x - .22, air(.36, 150, 2600, .85), -15) for x in (3.87, 8.32, 10.26, 17.97, 21.0, 27.14, 29.88, 31.58, 33.66, 39.12)]
[q(2.42 + .1 * i, wood(150 + 40 * i), -16, .4) for i in range(3)]; boing(2.80, 2, -.4); q(3.06, thud(), -8, 0); q(3.06, wood(120), -10); q(3.34, wood(200), -14, -.3); q(3.50, wood(230), -20, -.3)
land(4.10, 0, .1); [q(3.96 + .05 * i, click(800 + 120 * i), -23, -.3) for i in range(5)]; boing(4.05, 3, -.4); q(4.27, wood(230), -14, -.3); q(4.42, glass(1900), -26, .4)
q(4.95, rubber(.45, 110, 220), -24); [q(5.1 + .07 * i, click(1300 + 100 * i), -22, -.4 + .25 * i) for i in range(4)]; q(5.56, wood(300), -15); q(5.56, click(1400), -18)
for i, a in enumerate((6.62, 6.80, 6.95, 7.08, 7.18, 7.28, 7.38)): q(a, wood(170 + 22 * i), -12, (0, -.5, .5, -.2, .2, -.6, .6)[i]); q(a + .03, pop(330 + 45 * i), -18, (0, -.5, .5, -.2, .2, -.6, .6)[i])
land(7.76, 0); q(8.06, air(.35, 700, 7000, .4), -20)
[q(8.40 + .06 * i, pop(420 + 50 * i), -22, .6 * (-1) ** i) for i in range(6)]; q(9.25, air(.85, 250, 5000, .93), -14); q(10.12, pop(220), -11)
q(10.42, pop(260), -12); [q(10.55 + i * .098, pop(480 + 70 * (i % 3)), -25, (-.4, 0, .4)[i % 3]) for i in range(11)]
q(11.98, wood(180), -15); land(12.33, 1); q(12.34, click(700), -14); q(12.2, pop(300), -20); [key_(12.14 + i * .034) for i in range(14)]; q(12.74, click(900), -13, -.4); q(12.76, pop(600), -19, -.4)
q(13.15, wood(230), -13); q(13.30, click(1200), -17, -.4)
for a, b in ((13.46, .17), (13.76, .22)): q(a, rubber(b, 100, 230), -18); [q(a + i * .035, click(1300 + 120 * i), -26, .3) for i in range(5)]
q(13.98, pop(210), -13); q(14.32, click(1500), -18); q(14.62, wood(210), -13, -.4); [q(14.58 + i * .082, bp(nz(.06), 2000, 7000) * np.exp(-T(.06) / .02), -25, .2) for i in range(9)]
land(15.86, 5); q(15.86, glass(1175), -20); q(16.12, wood(260), -11); q(16.12, pop(380), -16)
for a, h, p in ((16.70, 0, -.5), (16.84, 3, 0), (17.0, 7, .5), (17.12, 10, .5), (17.45, 12, 0)): q(a, wood(180 + 14 * h), -10, p); q(a, marimba(392 * 2 ** (h / 12)), -18, p)
q(17.95, rubber(.62, 90, 260), -17); q(18.0, air(.6, 800, 7000, .8), -18); [q(18.12 + .09 * i, click(1500 + 100 * i), -21, (.4, 0, -.4)[i]) for i in range(3)]; q(18.22, rubber(.4, 130, 240), -20)
land(18.98, 3); q(18.98, glass(1760), -15); q(19.24, glass(1976), -17, -.4); q(19.52, glass(2349), -18, .1)
q(19.62, thud(), -5); q(20.14, wood(200), -17, -.6); q(20.36, wood(250), -13); q(20.36, marimba(523), -17); q(20.80, air(.25, 300, 3000, .8), -20)
q(21.05, pop(340), -16); q(21.18, click(900), -26); q(21.44, click(1000), -26); q(21.70, wood(330), -17); [q(21.74 + .045 * i, click(700 + 110 * i), -21, -.4 + .2 * i) for i in range(5)]; q(22.17, wood(210), -12); q(22.18, pop(300), -16)
for a, p in ((22.95, -.2), (23.28, .3), (23.62, -.2), (23.95, .2)): q(a, click(520), -15, .3); q(a + .02, air(.22, 500, 4500, .4), -21, p)
[q(25.0 + i * .349, wood(300 + 40 * (i % 2)), -27, -.3) for i in range(6)]
q(27.2, pop(260), -16); q(27.36, click(1200), -18); q(27.66, rubber(.26, 100, 230), -17, .2); q(27.92, thud(), -10); boing(28.02, 5, -.4); q(28.24, wood(230), -14, -.4)
q(28.80, thud(), -14); q(29.60, click(500), -30)
land(29.92, 5); q(29.92, rubber(.25, 80, 260), -14); [q(30.36 + .08 * i, pop(360 + 70 * i), -15, (-.5, .5, .5, -.5)[i]) for i in range(4)]; boing(30.70, 7); land(30.98, 4); q(30.98, glass(1568), -17)
q(31.86, thud(), -8); q(32.86, pop(420), -14, .4); [q(33.0 + i * .175, pop(620), -29, .4) for i in range(3)]
for i, a in enumerate((33.84, 34.08, 34.32)): q(a, pop(380 + 70 * i), -15, (-.2, .3, -.2)[i]); q(a + .16, wood(230 + 30 * i), -13, (-.4, .4, -.3)[i])
q(34.40, pop(300), -18); q(35.25, wood(200), -13, -.4); q(35.47, thud(), -8); q(35.6, pop(400), -20, .6)
for i, a in enumerate((36.27, 36.47, 36.67)): q(a - .35, air(.34, 900, 7000, .8), -23, (.4, -.4, .4)[i]); q(a, marimba((523, 659, 784)[i]), -18)
boing(36.34, 9, -.4); q(36.60, wood(220), -15, -.4)
q(37.3, pop(280), -15); q(37.60, wood(230), -14, -.4)
for i in range(5): q(38.02 + i * .068, click(1000 + 140 * i), -13, .3); q(38.02 + i * .068, marimba((523, 587, 659, 784, 1047)[i]), -20, .2)
q(38.88, click(760), -7, -.4); q(38.88, thud(), -10, -.3); q(38.90, marimba(1047), -14); q(38.94, marimba(1568), -17, .2)
q(39.12, air(.5, 400, 7000, .45), -13, -.3); q(39.62, pop(260), -12); [q(39.73 + i * .10, marimba(m), -13, .3 * (-1) ** i) for i, m in enumerate((523, 659, 784, 1047))]; q(40.5, glass(2093), -19, .2)
# ---- mix
v, sr = sf.read('build/vo_48k.wav'); v = v[:n]; v = np.pad(v, (0, n - len(v))); v = signal.sosfilt(signal.butter(2, 75, 'high', fs=SR, output='sos'), v); v /= np.sqrt((v ** 2).mean())
ev = np.sqrt(signal.sosfiltfilt(signal.butter(1, 4, fs=SR, output='sos'), v ** 2).clip(0)); duck = 1 - .52 * np.clip(ev / .7, 0, 1)
fx = np.zeros((n + SR * 2, 2))
for a, x, p in SD.C: x = x * np.minimum(1, np.arange(len(x))[::-1] / 300); i = int(a * SR); g = (p + 1) * np.pi / 4; x = x[:max(0, len(fx) - i)]; fx[i:i + len(x), 0] += x * np.cos(g) * 1.41; fx[i:i + len(x), 1] += x * np.sin(g) * 1.41
ir = np.stack([bp(rng.standard_normal(int(.6 * SR)), 300, 6000) * np.exp(-T(.6) / .10) for _ in '12'], 1); ir /= np.sqrt((ir ** 2).sum(0)); fx += .11 * np.stack([signal.fftconvolve(fx[:, k], ir[:, k])[:len(fx)] for k in (0, 1)], 1); fx = fx[:n]
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); VO = v[:, None] * .17; MU = MUS * duck[:, None] * .78; FXm = fx * (1 - .30 * np.clip(ev / .7, 0, 1))[:, None] * .60
sp = ev > .45; print('while he speaks, dB: voice %.1f  music %.1f  effects %.1f' % (rms(VO[sp]), rms(MU[sp]), rms(FXm[sp]))); mixd = VO + MU + FXm; mixd[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
sf.write('build/pre.wav', mixd / np.abs(mixd).max() * .5, SR, subtype='PCM_24'); L = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', 'build/pre.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
for gain in (-14 - L + .6,): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/pre.wav', '-af', f'volume={gain}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000', '-c:a', 'pcm_s24le', 'build/mix.wav'], check=True)
print(subprocess.run("ffmpeg -hide_banner -nostats -i build/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak|LRA):'", shell=True, capture_output=True, text=True).stdout)

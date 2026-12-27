"""sound.py -> a small workshop of generated sounds (no licence needed) and a mixer. cue(time, sound, dB, pan); mix(path) masters to -14 LUFS, peak under -1 dB."""
import numpy as np, soundfile as sf, subprocess, re
from scipy import signal
SR = 48000; rng = np.random.default_rng(7); C = []
def bp(x, a, b): return signal.sosfilt(signal.butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def nz(d): return rng.standard_normal(int(d * SR))
def struck(d, f, ratios, tau, noise=.4, band=(300, 9000)):
    t = T(d); x = sum(np.sin(2 * np.pi * f * q * t + i) * np.exp(-t / (tau / q ** .7)) / (1 + .7 * i) for i, q in enumerate(ratios)); return x + noise * bp(nz(d), *band) * np.exp(-t / .006)
wood = lambda f=220: struck(.35, f, (1, 2.41, 3.9), .06, .5)
marimba = lambda f: struck(.9, f, (1, 3.93, 9.2), .24, .12, (500, 6000))
click = lambda f=900: struck(.08, f, (1, 2.4), .008, .9)
glass = lambda f=1800: struck(.7, f, (1, 2.76, 5.4), .14, .12)
def thud():
    t = T(.5); return np.sin(2 * np.pi * (52 * t + 60 * .04 * (1 - np.exp(-t / .04)))) * np.exp(-t / .13) + .25 * bp(nz(.5), 120, 2200) * np.exp(-t / .02)
def air(d, a=500, b=5000, peak=.6): t = np.linspace(0, 1, int(d * SR)); e = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6); return bp(nz(d), a, b) * e
def rubber(d, f0=95, f1=170):   # the stretch: a stick-slip creak that tightens
    t = T(d); u = t / d; ph = np.cumsum(f0 + (f1 - f0) * u ** 1.5) / SR; x = bp(signal.sawtooth(2 * np.pi * ph) * (1 + .5 * nz(d)[:len(t)]), 250, 2600); return x * np.sin(np.pi * np.clip(u, 0, 1)) ** .8
def pop(f=420): t = T(.14); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.clip(t / .05, 0, 1))) / SR) * np.exp(-t / .03)
def cue(t, x, db, pan=0.): C.append((t, x / np.abs(x).max() * 10 ** (db / 20), pan))
def mix(path, dur):
    n = int(dur * SR); m = np.zeros((n + SR * 2, 2))
    for t, x, p in C:
        x = x * np.minimum(1, np.arange(len(x))[::-1] / 300); i = int(t * SR); a = (p + 1) * np.pi / 4; m[i:i + len(x), 0] += x * np.cos(a) * 1.41; m[i:i + len(x), 1] += x * np.sin(a) * 1.41
    ir = np.stack([bp(rng.standard_normal(int(.5 * SR)), 300, 6000) * np.exp(-T(.5) / .09) for _ in '12'], 1); ir /= np.sqrt((ir ** 2).sum(0)); m += .10 * np.stack([signal.fftconvolve(m[:, k], ir[:, k])[:len(m)] for k in (0, 1)], 1)
    m = m[:n]; m[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]
    def lufs(x): sf.write(path, x, SR, subtype='PCM_24'); e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
    x = m
    for _ in range(6): L, _p = lufs(x); g = 10 ** ((-14 - L) / 20); m = m * g; x = np.tanh(m / .8) * .8; 
    print('loudness, peak:', lufs(x))

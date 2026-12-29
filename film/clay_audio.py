"""clay_audio.py -> build/clay.wav: the film's own mix (voice untouched) for the opening, plus soft dough presses: one per word and per hit."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, '..')); sys.path.insert(0, 'engine'); from sound import *; import json
N = round(59 / 12 * SR); x, sr = sf.read('build/mix.wav'); x = x[:N].copy(); Q = json.load(open('film/words.json'))['words']; e = np.zeros((N + SR, 2))
def squish(d, lo, hi): t = T(d); u = t / d; n = nz(d); a = bp(n, lo, hi) * np.sin(np.pi * u) ** .7 * (1 + .6 * np.sin(2 * np.pi * (17 + 20 * u) * t)); return a + .5 * np.sin(2 * np.pi * (95 * t + 60 * t * u)) * np.exp(-t / .05)
def put(t, s, db, pan=0.): i = int(t * SR); s = s / np.abs(s).max() * 10 ** (db / 20); e[i:i + len(s), 0] += s * (1 - max(0, pan)); e[i:i + len(s), 1] += s * (1 + min(0, pan))
for w in Q[0][:3] + Q[1][:4] + Q[2][:1]: put(w, squish(.10, 500, 2600), -29)
for w in Q[0][3:] + Q[1][4:] + Q[2][1:]: put(w, squish(.17, 250, 2000), -21)
for t, d, db in ((.40, .22, -15), (1.42, .22, -16), (1.90, .30, -17), (3.06, .16, -15), (3.68, .26, -16), (4.10, .20, -17), (4.27, .14, -22)): put(t, squish(d, 160, 1500), db)
x = x + e[:N]; f = int(.10 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]; x *= min(1, 10 ** (-1.5 / 20) / np.abs(x).max()); sf.write('build/clay.wav', x, SR, subtype='PCM_24'); print('peak', np.abs(x).max())

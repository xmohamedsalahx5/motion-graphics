"""align.py -> film/words.json: start time of every spoken word. A robot voice reads the vowelled script, then both voices are matched (DTW on MFCC), first the whole film, then phrase by phrase."""
import subprocess, numpy as np, librosa, json, io, soundfile as sf
SEG = [(.06,1.93),(2.21,3.56),(3.95,4.8),(5.07,6.12),(6.38,7.92),(8.42,10.13),(10.39,11.44),(11.86,12.81),(13.07,14.23),(14.42,15.34),(15.61,16.24),(16.53,19.35),(19.8,20.63),(21.08,21.58),(21.81,22.35),(22.65,24.33),(24.67,25.38),(25.67,27.03),(27.22,28.44),(28.8,29.53),(29.92,31.35),(31.68,32.13),(32.34,33.5),(33.74,34.75),(35.05,37.05),(37.32,39.08),(39.29,39.9)]
TXT = """تِخَيَّل إِنّ عِنْدَك فِكْرَة رَهِيبَة|بَسّ مَا تِعْرِف كِيف تْنَفِّذْهَا|تِحْتَاج مُصَمِّم|وَلَّا مُوشَن دِيزَايْنَر|وَلَّا فَرِيق إِبْدَاعِي كَامِل|وِش لُو قِلْت لِك إِنّ كِلّ هَذَا|يِبْدَأ بِمُحَادَثَة|مَع شَات جِي بِي تِي|تِقْدَر تْطَوِّر فِكْرِتَك|وْتِكْتِب السِّكْرِبْت|وْمَع كْلُود|تْحَوِّل أَفْكَارَك لِتَصَامِيم وَحَرَكَة وَإِبْدَاع|بَسّ تِدْرِي وِش السِّرّ|خَيَالَك|وْذَوْقَك|وْطَرِيقْتَك فِي تَوْجِيه هَالْأَدَوَات|وْبِالْمُنَاسَبَة|الْفِيدْيُو اللِّي قَاعِد تْشُوفَه الْحِين|سَوِّيتَه بِاسْتِخْدَام كْلُود|وْخِبْرَتِي فِيه|ثَلَاث سَاعَات بَسّ|الْحِين|أَبِي أَعْرِف رَأْيَك بِالْفِيدْيُو|عَلِّمْنِي بِالْكُومِنْتَات|وْإِذَا تَبِي السْكِيل اللِّي اسْتَخْدَمْتَهَا فِي هَالْفِيدْيُو|اكْتِب كِلْمَة سْكِيل بِالْكُومِنْتَات|وْبَأَرْسِلْهَا لَك""".split('|')
SR = 16000; H = 160; y, _ = librosa.load('build/vo.mp3', sr=SR)
def tts(w):
    b = subprocess.run(['espeak-ng', '-v', 'ar', '-s', '165', '--stdout', w], capture_output=True).stdout; x, r = sf.read(io.BytesIO(b)); x = librosa.resample(x, orig_sr=r, target_sr=SR); k = np.where(np.abs(x) > .01)[0]; return x[k[0]:k[-1]]
def feat(x): m = librosa.feature.mfcc(y=x, sr=SR, n_mfcc=20, hop_length=H, n_fft=512)[1:]; m = np.vstack([m, librosa.feature.delta(m, width=5)]); return (m - m.mean(1, keepdims=True)) / (m.std(1, keepdims=True) + 1e-6)
P = [[tts(w) for w in p.split()] for p in TXT]; assert len(P) == len(SEG)
# whole film: does each robot phrase land on the phrase we think it is?
v = [y[int(a * SR):int(b * SR)] for a, b in SEG]; X, Y = feat(np.concatenate([w for p in P for w in p])), feat(np.concatenate(v)); _, path = librosa.sequence.dtw(X, Y, metric='cosine'); path = path[::-1]
t = [0]; [t.append(t[-1] + sum(map(len, p)) / H) for p in P]; s = [0]; [s.append(s[-1] + len(q) / H) for q in v]
off = [(np.mean(path[path[:, 0] == min(int(a), X.shape[1] - 1), 1]) - b) / 100 for a, b in zip(t, s)]; print('phrase drift in the global match (s):', np.round(off[:-1], 2))
out = []
for p, q, (a, b), txt in zip(P, v, SEG, TXT):
    X, Y = feat(np.concatenate(p)), feat(q); n, m = X.shape[1], Y.shape[1]; _, path = librosa.sequence.dtw(X, Y, metric='cosine', step_sizes_sigma=np.array([[1, 1], [1, 2], [2, 1], [1, 3], [3, 1]]), weights_mul=np.array([1, 1.2, 1.2, 1.6, 1.6])) if .34 < m / n < 2.9 else librosa.sequence.dtw(X, Y, metric='cosine'); path = path[::-1]
    c = np.cumsum([0] + [len(w) / H for w in p])[:-1]; prop = c / n; tm = [a + float(np.interp(k, path[:, 0], path[:, 1])) / 100 for k in c]; tm[0] = a; out.append([round(x, 2) for x in tm]); print(a, out[-1], 'proportional', [round(a + u * (b - a), 2) for u in prop])
json.dump(dict(seg=SEG, words=out), open('film/words.json', 'w'))

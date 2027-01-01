"""Cut the making-of narration: tight pauses, one flubbed take and one line removed."""
import soundfile as sf, numpy as np, subprocess, json
V = 'build/vo/'; x, sr = sf.read(V + 'raw.wav'); A, B = .05, .09
# start, end, pause after it (seconds of the original recording)
S = [(.86, 2.89, .14), (3.55, 5.24, .34), (6.04, 12.13, .20), (13.0, 15.16, .16), (15.72, 17.66, .14), (18.16, 22.59, .22), (23.54, 24.63, .14), (25.15, 27.05, .22), (27.77, 29.56, .16), (30.13, 33.93, .14), (34.24, 35.64, .26),
     (40.83, 44.0, .26), (44.74, 46.56, .16), (47.08, 47.88, .20), (48.09, 49.56, .14), (49.79, 50.9, .24), (54.68, 56.91, .16), (57.96, 59.66, .14), (60.02, 60.61, .3)]
out, m, t = [np.zeros(int(.08 * sr))], [], .08
for a, b, g in S:
    a0, b0 = a - A, b + B; y = x[int(a0 * sr):int(b0 * sr)].copy(); n, k = int(.012 * sr), int(.05 * sr); y[:n] *= np.linspace(0, 1, n) ** 2; y[-k:] *= np.linspace(1, 0, k) ** 2; z = np.zeros(int(max(0, g - A - B) * sr)); m.append((round(t, 3), round(t + b0 - a0, 3), a0)); out += [y, z]; t += (len(y) + len(z)) / sr
sf.write(V + 'cut.wav', np.concatenate(out), sr); json.dump(m, open(V + 'cut_map.json', 'w'))
ch = 'highpass=f=75,afftdn=nr=8:nf=-60,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=120:makeup=2,deesser=i=0.25'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', V + 'cut.wav', '-af', ch, '-ar', '48000', V + 'c1.wav'], check=True)
import re
def L(p): e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
g = -14 - L(V + 'c1.wav')[0]
for _ in range(3): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', V + 'c1.wav', '-af', f'volume={g}dB,alimiter=limit=0.8:level=false:attack=3:release=60', '-ar', '48000', V + 'voice_v1.wav'], check=True); l = L(V + 'voice_v1.wav'); g += -14 - l[0]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', V + 'voice_v1.wav', '-c:a', 'libmp3lame', '-b:a', '256k', V + 'voice_v1.mp3'], check=True); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', V + 'voice_v1.wav', '-ar', '16000', V + 'v16.wav'], check=True); print(len(x) / sr, '->', t, l)

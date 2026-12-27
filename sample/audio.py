"""audio.py -> build/mix.wav for the 9 s sample: one cue for every contact, over a soft generated pulse at 120 BPM."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'engine')); from sound import *
N = dict(C=130.8, E=164.8, F=174.6, G=196.0, A=220.0, c=261.6, d=293.7, e=329.6, g=392.0, a=440.0, C5=523.3, D5=587.3, E5=659.3, G5=784.0)
def kick(): t = T(.28); return np.sin(2 * np.pi * (48 * t + 90 * .03 * (1 - np.exp(-t / .03)))) * np.exp(-t / .09)
def hat(): return bp(nz(.06), 6000, 12000) * np.exp(-T(.06) / .012)
# pulse: bass notes from the first landing, drums join at the drop (4.5), everything thins out for the call
for i, n in enumerate('C C A A F F G G'.split()): cue(.5 + i * .5, marimba(N[n]), -17)
for i, n in enumerate('A A F F G'.split()): cue(4.5 + i * .5, marimba(N[n]), -13); cue(4.5 + i * .5, kick(), -9); cue(4.75 + i * .5, hat(), -25, .2)
for i, n in enumerate('ceagcegae'): cue(4.5 + i * .25, marimba(N[n] * 2), -21, .35 * (-1) ** i)
for t, n in ((7.0, 'F'), (7.5, 'C'), (8.0, 'C')): cue(t, marimba(N[n]), -14)
# 1
cue(.05, air(.42, 300, 2600, .9), -21); cue(.5, thud(), -4); cue(.5, wood(170), -9); cue(.5, glass(1250), -25); cue(.75, wood(230), -18)
for t in (.55, .67, .80): cue(t, click(650), -27)
cue(1.0, wood(300), -15); cue(1.36, click(1000), -14, -.4); cue(1.40, rubber(.42), -17, -.2); cue(1.86, click(760), -18, -.4); [cue(t, marimba(f), -17, p) for t, f, p in ((1.40, 329.6, -.3), (1.62, 392.0, .3), (1.84, 523.3, 0))]
cue(2.0, air(.32, 350, 6000, .7), -13)
# 2
cue(2.34, pop(260), -14); cue(2.40, air(.5, 500, 3000, .3), -24)
for t in (2.50, 2.64): cue(t, click(650), -27)
cue(2.95, wood(300), -15); cue(3.18, click(1000), -14, .3); [cue(3.26 + i * .06, click(1300 + 90 * i), -22, .2) for i in range(6)]
cue(3.52, air(.24, 400, 3500, .85), -18); cue(3.75, thud(), -5); cue(3.75, wood(210), -10); cue(3.76, click(900), -15, .3); cue(3.77, rubber(.40, 110, 200), -19)
for i, p in enumerate((-.6, -.5, .6, .5)): cue(3.75 + i * .025, pop(380 + 80 * i), -17, p)
cue(4.10, air(.4, 150, 2200, .85), -14)
# 3
cue(4.5, thud(), -4)
for i, t in enumerate((5.0, 5.5, 6.0, 6.45)): p = (-.3, -.3, .3, .1)[i]; cue(t - .3, air(.3, 1800, 7000, .8), -25, p); cue(t, click(1100), -13, p); cue(t + .01, wood((220, 260, 300, 340)[i]), -12, p); cue(t + .02, pop(420 + 60 * i), -17, p)
for t in (4.72, 4.88, 5.04): cue(t, click(650), -27)
cue(5.74, wood(300), -20); cue(5.90, wood(330), -20); cue(6.08, rubber(.40), -20); cue(6.70, air(.30, 350, 6000, .7), -13)
# 4
for t in (7.02, 7.18): cue(t, click(650), -27)
cue(7.10, air(.4, 300, 2600, .9), -21); cue(7.5, thud(), -4); cue(7.5, wood(170), -9); cue(7.75, wood(230), -18); cue(7.68, wood(300), -17); cue(8.0, rubber(.42), -19)
for t, n in ((8.0, 'C5'), (8.22, 'E5'), (8.44, 'G5')): cue(t, marimba(N[n]), -13)
cue(8.44, glass(2093), -24, .2)
mix(os.path.join(H, '..', 'build', 'mix.wav'), 9.0)

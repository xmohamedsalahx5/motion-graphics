"""audio.py -> build/mix.wav: one cue for every contact seen in the sample."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'engine')); from sound import *
cue(.10, air(.36, 300, 2600, .9), -21); cue(.45, thud(), -3); cue(.45, wood(170), -9); cue(.45, glass(1250), -24); cue(.70, wood(230), -17)        # the microphone falls and lands
cue(.62, air(.2, 900, 7000), -27); cue(.84, marimba(261.6), -11); cue(.86, air(.22, 700, 7000), -25)                                             # words rise
cue(1.20, rubber(.5), -19); [cue(t, marimba(f), d, p) for t, f, d, p in ((1.28, 329.6, -13, -.3), (1.52, 392.0, -13, .3), (1.76, 523.3, -12, 0))]   # kashida, voice waves
cue(1.90, click(500), -20); cue(2.04, air(.32, 250, 4500, .8), -13); cue(2.34, thud(), -7); cue(2.34, pop(300), -12)                               # jump, the wave becomes the page, the triangle pops up
cue(2.52, air(.2, 900, 7000), -27); cue(2.76, marimba(261.6), -11); cue(3.10, rubber(.5, 110, 200), -19)
cue(3.12, thud(), -5); cue(3.12, wood(200), -11)
for i, (dl, p, f) in enumerate(((0, -.6, 392.0), (.03, -.5, 523.3), (.06, .6, 659.3), (.12, .5, 784.0))): cue(3.12 + dl, pop(380 + 70 * i), -15, p); cue(3.18 + i * .09, marimba(f), -13, p)
cue(3.62, glass(2093), -23, .2); cue(3.62, marimba(523.3), -12); cue(3.62, marimba(261.6), -14)
mix(os.path.join(H, '..', 'build', 'mix.wav'), 5.0)

---
name: reel-style
description: Edit a podcast or talking-head video into a 9:16 reel in the house style of the Ahmed Tarek reel (speaker cut out with graphics behind them, 3D card scenes, glowing yellow Arabic captions, transitions born from an object, sound design). Use whenever the user asks for a reel, podcast clip, talking-head edit, "نفس الستايل", "ريل زي أحمد طارق", or gives footage of someone speaking to be cut and animated.
---
# Reel style

The user is a video editor. Reply in short, plain Egyptian Arabic about the picture, not the code. The engine lives in `reel/` and `engine/`; the finished example is `reel/film.py`.

## Stages (stop for approval after 2, 3 and 4)
1. **Prepare.** `.claude/skills/reel-style/setup.sh WORKDIR` (WORKDIR in the scratchpad). Fonts are private and not in the repo: `fonts/private/` needs GraphikArabic-{Light,Medium,Bold}.otf and ThmanyahSerifDisplay-Black.otf. Missing: ask the user to upload them. Never commit fonts or client footage. YouTube refuses downloads from the server, so ask for the file (Drive or upload), 1080p if there is one.
2. **Raw cut.** Transcribe, tell the speakers apart, drop the interviewer and filler, aim for the length asked. Write `cut.json` as `[start, end, text]` and send the raw cut.
3. **Storyboard.** One idea per spoken point, as stills. Say what each picture means.
4. **Sample.** Build the first 15 to 18 seconds fully and send it before the rest.
5. **Full reel**, checks, delivery, then notes.

For a new video make a new folder beside `reel/` and copy the engine files there; do not overwrite `reel/`. These are tied to the first video and must be redone: `cut.json`, `words.json`, the `SAY` text in `align.py`, the crop centres in `who()`, the reference frames `REF` in `reel.py` (which camera angle is which, and who is the interviewer), and every scene function.

## The look
- **Colours:** yellow (255,240,20), ink (18,18,20), paper (240,237,228), red (236,44,36) for loss, green only for money. Nothing else without a reason.
- **Type:** Thmanyah Black for Arabic headline words, Graphik for white text, numbers and English. Small white words arrive with the voice; the key word is large, yellow, glowing, rises from below out of a blur. One or two yellow words at a time, at about y 1400, with the small white line at about y 1122. Never lower: the user found captions near the bottom unclear.
- **Speaker:** darkened, half-desaturated room; the graphic sits between the room and the cut-out person. Slow push the whole time, a punch-in on key words.
- **Rhythm:** alternate the dark studio with bright scenes (paper, yellow, green, red). An insert stays 2.5 to 7 seconds and keeps developing with each spoken word.
- **A scene is an idea, not an illustration of a noun.** "Made for you to beat" became a match between you and the card. Reuse characters: the "إنت" card returns when he builds himself, turns 360 degrees and joins the money at the end.
- **Transitions come from something in the scene:** the card flies from behind him into the lens and becomes the next scene; a receipt covers the frame; a colour floods and opens like an eye; a whip across a camera change. No tile or template wipes.
- **Motion:** fast start, long settle (`eio`, `spring`, `keys`); everything drifts a little; real motion blur from sub-frames.

What the user rejected: grey primitive 3D objects, tile transitions, footage that freezes under a transition, inserts of about a second, EffectCraft, clay.

## Engine (`reel/pro.py`, scenes in `reel/film.py`)
- `who(c,t,zoom,dx,dy,rz,behind,dim,sat)` draws room, then `behind(c)`, then the cut-out.
- `Cam`, `at(c,cam,pos,draw,rot,scale,lift)` places flat art in 3D; `slab` is a card with thickness, glare and shadow; `coin`, `word3`, `paper`, `notes`, `clock3` are ready props. Draw new art once in a `d_name` function and register it in `DRAW`.
- `cap(c,t,[(start,end,[(white,time)],[(yellow,time,size)])])` for captions, `slam` for headlines on bright scenes, `lens`/`away`/`eye`/`whip` for transitions.
- `SEQ` is the running order. Add fast moments to `FASTS` (blur) and the fastest to `PEAK`.
- Sound: `proaudio.py` (voice, effects, ducked bed, -14 LUFS), cues in `filmcues.py`, one per visible hit.

## Commands
```bash
PY=WORKDIR/v/bin/python; cd reel
$PY matte_hq.py SRC WORKDIR/biref-lite.onnx WORKDIR/key 2 0                            # cut-out keys, about 45 min for 75 s; run alone in background
$PY refine.py SRC WORKDIR/key WORKDIR/matte -1 1                                      # the empty room of each angle
seq 0 3 | xargs -P4 -I{} $PY refine.py SRC WORKDIR/key WORKDIR/matte {} 4             # steady edges on every frame
$PY film.py SRC WORKDIR/matte OUT still 3.4,8.1,20                                    # look at frames first
seq 0 59 | xargs -P4 -I{} $PY film.py SRC WORKDIR/matte WORKDIR/parts part {} 60      # 15 to 20 min for 75 s; run in background
$PY proaudio.py CUT.wav OUT.wav 74.74
```
Join the parts with the ffmpeg concat demuxer, then encode at crf 21, maxrate 9M, with faststart. After an edit re-render only the parts it touches.

## Checks before sending
- Strip of ten consecutive frames at every transition: no jump, no stray frame, footage still moving.
- The interviewer never appears, not even for one frame at a cut. `film.py` guards this by camera angle; look anyway.
- `freezedetect`, `blackdetect`, loudness -14 LUFS with peak under -1 dB, duration.
- Every caption read for spelling, digits not reversed, nothing cropped or on top of other text, and long enough to read.
- Captions only quote what was said. Leave unclear words out and tell the user. Name any word you added yourself.
- You measure sound, you cannot hear it. Say so and ask the user to listen.
- Do not alter the speaker's face, body or clothes.

## Notes from the user
Add each correction the user makes here, so it holds for the next reel.
- Captions sit on the chest, not at the bottom of the frame.
- Cut long silences inside a sentence, even in the middle of an insert (`GAP` in `film.py` and `proaudio.py`).
- A cheap cut-out is the first thing the user notices. Use `matte_hq.py` + `refine.py`, not `matte.py`, and look at hair, beard, fingers and the mic at full size. `SHOW` in `matte_hq.py` lists the reel times where graphics pass behind the speaker; redo it for each video.
- Get the 1080p source before starting: a heavily compressed file spoils both face and edges.

# Arabic motion graphics without After Effects

Vertical 9:16 films built by script: Arabic outlines with a stretching kashida (Skia + HarfBuzz), 3D objects (Blender's `bpy` package), generated sound effects, FFmpeg.

Setup (Python 3.13): `pip install numpy scipy soundfile opencv-python-headless uharfbuzz skia-python bpy`, plus FFmpeg and `libegl1 libgl1`.

Build the 9 s sample from the repository root:

1. `for j in ball cube ring pill pen mic play; do python sample/objects.py $j; done`
2. `python sample/audio.py`
3. `python sample/film.py film` writes `out/sample2.mp4` (`out/sample.mp4` is the first test)

`python sample/film.py stills 0.5,1.7` writes a contact sheet to `build/stills.jpg`.

## The 41 s film ("journey of an idea")

Also needs `librosa`, `fonttools`, `pillow` and `espeak-ng`. Put the voice at `build/vo.mp3` and a mono 48 kHz copy at `build/vo_48k.wav`, then:

1. `python film/align.py` finds the time of every spoken word (`film/words.json`)
2. `python film/objects.py hero body_sky ... burst card three word tile ain bubble q ...` renders the 3D objects (all names are in `make()`)
3. `python film/film.py thumbs`, `python film/audio.py`, `python film/film.py film` write `out/film.mp4`

`film/world.py`, `film/board.py` and `film/storyboard.py` draw the storyboard. Logos in `film/assets/` belong to their owners.

Fonts: Thmanyah Serif Display and Graphik Arabic are read from `fonts/private/` (licensed, not in the repository; copy them there yourself). Without them the film falls back to Markazi Text and IBM Plex Sans Arabic (SIL Open Font License).

## EffectCraft (flat 2D)

`craft/sample.py film` builds a flat 2D scene as an editable EffectCraft project (`build/craft.ecproj`) and renders `out/craft-sample.mp4`. It needs `effectcraft-cli` 0.26 from the [releases page](https://github.com/storytold/effectcraft/releases) (`EFFECTCRAFT=/path/to/effectcraft-cli`) and the fonts installed for the system. `craft/kit.jsx` holds the scene helpers.

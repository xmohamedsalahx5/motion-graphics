# Arabic motion graphics without After Effects

Vertical 9:16 films built by script: Arabic outlines with a stretching kashida (Skia + HarfBuzz), 3D objects (Blender's `bpy` package), generated sound effects, FFmpeg.

Setup (Python 3.13): `pip install numpy scipy soundfile opencv-python-headless uharfbuzz skia-python bpy`, plus FFmpeg and `libegl1 libgl1`.

Build the 9 s sample from the repository root:

1. `for j in ball cube ring pill pen mic play; do python sample/objects.py $j; done`
2. `python sample/audio.py`
3. `python sample/film.py film` writes `out/sample2.mp4` (`out/sample.mp4` is the first test)

`python sample/film.py stills 0.5,1.7` writes a contact sheet to `build/stills.jpg`.

Fonts: Thmanyah Serif Display and Graphik Arabic are read from `fonts/private/` (licensed, not in the repository; copy them there yourself). Without them the film falls back to Markazi Text and IBM Plex Sans Arabic (SIL Open Font License).

# Arabic motion graphics without After Effects

Vertical 9:16 films built by script: Arabic outlines with a stretching kashida (Skia + HarfBuzz), 3D objects (Blender's `bpy` package), generated sound effects, FFmpeg.

Setup (Python 3.13): `pip install numpy scipy soundfile opencv-python-headless uharfbuzz skia-python bpy`, plus FFmpeg and `libegl1 libgl1`.

Build the 5 s sample from the repository root:

1. `for j in ball cube ring pill mic play; do python sample/objects.py $j; done`
2. `python sample/audio.py`
3. `python sample/film.py film` writes `out/sample.mp4`

`python sample/film.py stills 0.5,1.7` writes a contact sheet to `build/stills.jpg`.

Fonts: Markazi Text and IBM Plex Sans Arabic, both under the SIL Open Font License.

# Luxury perfume ad in 3D

A glass bottle in the middle of a liquid splash, made with Claude and Blender. No downloaded models.

By [ARQIVANTA](https://www.instagram.com/arqivanta/)

## Run it

```
pip install bpy numpy scipy scikit-image pillow
python perfume.py still 20 60 200   # small test pictures
python perfume.py all               # every frame, continues if stopped
ffmpeg -framerate 24 -i perfume/f%04d.jpg -pix_fmt yuv420p perfume.mp4
```

`bpy` is Blender as a Python package, so you do not need to open Blender. Check its page for the Python version it needs.

## How it works

1. **Bottle.** Rounded boxes make the glass and the liquid. Cylinders make the ribbed gold cap.
2. **Splash.** About 150,000 points fly up in a ring under gravity. Each frame they are turned into one smooth liquid surface.
3. **Light.** Two tall lights at the sides draw the bright edges of the glass. A warm glow sits behind.
4. **Camera.** Five short shots: splash, cap, label, liquid ribbon, splash again.

## Prompts to try in Claude

- "Write a Blender Python script for a luxury perfume bottle: thick clear glass, amber liquid inside, ribbed gold cap, wet black floor, warm glow behind."
- "Add a crown splash around the bottle using numpy particles and marching cubes. Keep it low in front so the label stays visible."
- "Plan five short camera shots for a vertical 9:16 ad, with the best moment in the first three seconds."

The music, captions and logo from the reel are not included.

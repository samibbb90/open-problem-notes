# Animations

The animation of a note is drawn by `notes/<name>/animation/scene.py`. If a program prepares its data, it is in the same folder. The animations illustrate the results and do not prove them.

To make one again you need [Manim Community Edition](https://docs.manim.community/en/stable/installation.html) (made with version 0.22.1) and [ffmpeg](https://ffmpeg.org/). Run this from the main folder of the repository:

```
animations/render.sh sphere-coverings SphereCovering 4.4
```

The three arguments are the folder of the note, the name of the scene, and the time of the still picture in seconds:

| Note | Scene | Still picture |
|---|---|---|
| [sphere-coverings](../notes/sphere-coverings/) | `SphereCovering` | 4.4 |
| [four-move-3-bridge-knots](../notes/four-move-3-bridge-knots/) | `FourMove` | 2 |
| [sports-schedules](../notes/sports-schedules/) | `Tournament` | 23 |

The result is `animation.mp4`, `animation.gif` and `still.png` in the folder `media/` of the note. The working files go to `media_build/`, which git ignores and which you can delete.

A quick draft, while you change a scene:

```
PYTHONPATH=animations manim render -ql --media_dir media_build \
    notes/sphere-coverings/animation/scene.py SphereCovering
```

All scenes share the colours, the font and a few helpers in [style.py](style.py). The font is Palatino, which is part of macOS; on other systems Manim takes another font, and the text looks a little different.

# Explainer video source

This script makes the silent version of the setup video. The narration in the published videos was added afterwards (AI voice).

`render.py` draws the explainer frame by frame and encodes it with ffmpeg (about 10 seconds).
Edit the text in the scene functions (`s_title`, `s_install`, …), then:

```
pip install cairocffi        # plus ffmpeg on your PATH, and the "DM Sans" font
python3 render.py all        # -> paper-brain-explainer.mp4
python3 render.py still ingest 9 test.png   # one frame, to check a change
```

# The pitch deck's sources

- `build.py` writes `hazbrief_pitch.html` from the `img_*.jpg` pictures in this folder, each embedded as data.
- `render.py` prints that HTML to a PDF with headless Chrome. It needs `playwright` and Chrome, which this project does
  not install.
- `shot.py` takes two screenshots and `crops.py` cuts the pictures from the held screenshots in
  `docs/evidence/hb208/live/`. The pictures are already here, so a rebuild does not need these two.

The deck itself is `docs/submission/pitch_deck.pdf` and `docs/submission/pitch_deck.html`. After a rebuild, copy the two
files over them and update the sha256 values in `docs/submission/pitch_deck.accepted.yaml`.

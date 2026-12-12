# Beneath the collars

A silent, eight-minute, two-second film following a synthetic deposit from the first survey to the last bench. See [Storyboard.md](Storyboard.md) for the shot list and [Report.md](Report.md) for the scientific review.

## Build

On Ubuntu with Python 3.12, g++, DejaVu fonts, libGL and libEGL, run these commands inside this directory. The C++ depth pass and Skia draw at the requested size. CPU rendering works on standard GitHub runners without a GPU.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install -r requirements.txt
g++ -std=c++17 -O3 -shared -fPIC depth.cpp -o depth.so
python mine.py output/data
python render.py preview output/frames 1600
python render.py clip test.mp4 960 12 172 210
python render.py clip master.mp4 3840 60 0 482
python verify.py master.mp4
```

The clip arguments are width, frame rate, start second and exclusive end second. For distributed rendering use the independent mining-geologist-film-v3.yml workflow. It joins twenty time ranges by stream copy, checks 28,920 presentation times and writes a checksum manifest alongside the silent H.264 MP4. It has no publishing step.

## Source and data

- input/ contains the V2 synthetic observations. model.py computes trajectories, constraints, contour, assay intersections, composites, pairs and block estimates. mine.py builds the stratigraphy, swaths, graph and sequence. Both are independent of the drawing code.
- film.py defines choreography. ink.py and depth.cpp project, shade and draw geometry. render.py writes frames and clips.
- The companion package contains the source ZIP, reports, sixty preview images and the data directory. Start with model_summary.json and pit_summary.json. CSV files contain observations and intermediate values. Load field.npz and ordinary.npz with NumPy. OBJ coordinates are in metres. pit_topography.obj is the visible excavated surface. Cover and pre-intrusion host are separate closed solids.

"""Visual style: one palette, one set of sizes, used by every video.

Colours carry meaning. Each video keeps a colour ledger (see its script.md);
these are the shared roles.
"""
from manim import config

# ── Canvas ───────────────────────────────────────────────────────────────
BG = "#0E1117"
config.background_color = BG

# ── Palette (3b1b-inspired: muted blues, warm highlights, on near-black) ─
WHITE = "#ECECEC"
GREY = "#8A8F98"
DIM = "#3A3F4B"
BLUE = "#58C4DD"     # weights / primary objects
RED = "#FC6255"      # gradient / raw update
YELLOW = "#F7D96F"   # the result / highlight / "the idea"
TEAL = "#5CD0B3"     # magnitudes (singular values)
PURPLE = "#B189C6"   # rotation U
PINK = "#E07AB7"     # rotation V
GREEN = "#83C167"    # good / success
ORANGE = "#F0A04B"

# ── Typography ───────────────────────────────────────────────────────────
FONT = "Helvetica Neue"
TITLE_SIZE = 56
HEADING_SIZE = 40
BODY_SIZE = 30
CAPTION_SIZE = 24

# ── Layout ───────────────────────────────────────────────────────────────
EDGE_BUFF = 0.4          # keep everything this far inside the frame
FRAME_W = config.frame_width
FRAME_H = config.frame_height

# ── Pacing ───────────────────────────────────────────────────────────────
PONDER = 1.8             # seconds of stillness before a reveal
BEAT = 0.6               # short breath between animations

"""The lecture palette, type scale, and frame geometry.

Every colour here is a token from `frontend/src/index.css` (the light theme),
so a lecture reads as part of the site. Scenes name a role (`INK`, `RULE`,
`tier_color(...)`) and never a raw hex value.

Geometry is in Manim units. The frame is 14.222 by 8 units, and at 1920x1080
one unit is 135 pixels.
"""

from __future__ import annotations

from manim import ManimColor, config

# Colour tokens -------------------------------------------------------------

CANVAS = ManimColor("#fcfbf8")  # page background
CHROME = ManimColor("#f5f3ee")
SUNK = ManimColor("#f0eee7")  # recessed panels, code, table header
RAISE = ManimColor("#ffffff")
RULE = ManimColor("#e6e3da")  # hairlines, grid
RULE_STRONG = ManimColor("#d4d0c4")  # axes, box borders

INK = ManimColor("#1c1b18")  # headings, formulas
INK_2 = ManimColor("#37352f")  # body text
INK_3 = ManimColor("#6b675d")  # secondary text, axis labels
INK_4 = ManimColor("#9a9589")  # kicker, captions, faint marks

ACCENT = ManimColor("#2b59c3")
GOOD = ManimColor("#1b7a4a")
BAD = ManimColor("#b3261e")
WARN = ManimColor("#975a00")
MARK = ManimColor("#fae7a0")  # highlighter yellow

# Syntax colours double as extra data series.
ORANGE = ManimColor("#a85300")
TEAL = ManimColor("#0d6b78")
PURPLE = ManimColor("#7b3fa0")

TIER_COLORS = {
    "school": ManimColor("#1b7a4a"),
    "undergrad": ManimColor("#2b59c3"),
    "postgrad": ManimColor("#7b3fa0"),
    "research": ManimColor("#975a00"),
    "advanced": ManimColor("#0d6b78"),
}

TIER_LABELS = {
    "school": "School",
    "undergrad": "Undergraduate",
    "postgrad": "Postgraduate",
    "research": "Research",
    "advanced": "Advanced undergraduate",
}


# The extra lectures that sit between two tiers, and the tier whose chapter
# text each one follows. An `advanced.py` scene is a longer advanced
# undergraduate lecture, read alongside the undergraduate and postgraduate pages.
EXTRA_TIERS = {"advanced": "undergrad"}


def tier_color(tier: str) -> ManimColor:
    """Returns the accent colour for a tier."""
    return TIER_COLORS[tier]


def series(tier: str) -> list[ManimColor]:
    """Returns four data-series colours, the tier colour first.

    Use them in order: the first for the quantity the slide is about, the
    second for the thing it is compared with, and so on.
    """
    first = tier_color(tier)
    rest = [c for c in (ORANGE, TEAL, BAD, PURPLE, ACCENT) if c.to_hex() != first.to_hex()]
    return [first, *rest[:3]]


def tint(color: ManimColor, amount: float = 0.08) -> ManimColor:
    """Mixes `amount` of `color` into the canvas, for panel backgrounds."""
    return CANVAS.interpolate(ManimColor(color), amount)


# Fonts ---------------------------------------------------------------------

SERIF = "Source Serif 4"  # prose, as in the reader
SERIF_DISPLAY = "Source Serif 4 Display"  # titles at large sizes
SANS = "Inter"  # labels, kickers, numbers in charts
MONO = "JetBrains Mono"  # code

# Type scale (Manim `font_size`). The body size is the smallest size a slide
# uses for sentences; LABEL is the floor for anything at all.
SIZE_DISPLAY = 72  # title card
SIZE_TITLE = 46  # slide header
SIZE_HEADING = 36  # box titles, sub-headings
SIZE_BODY = 32  # sentences and bullets
SIZE_SMALL = 28  # secondary sentences, table cells
SIZE_LABEL = 24  # axis labels, kickers, legends
SIZE_MATH = 38  # display formulas
SIZE_MATH_SMALL = 32  # formulas inside boxes, derivation steps

# Every size above is in `Text` units. `Tex` and `MathTex` measure
# `font_size` differently, so the kit multiplies by this factor for them:
# at equal nominal size, the lowercase letters of both come out the same
# height (measured: x-height 0.211 units for Text at 32, 0.158 for Tex).
TEX_SCALE = 1.34

# Geometry ------------------------------------------------------------------

FRAME_W = config.frame_width  # 14.222
FRAME_H = config.frame_height  # 8.0

# Safe margins: nothing may touch the outer 0.6 units (81 px) at the sides
# or 0.45 units (61 px) at top and bottom.
MARGIN_X = 0.6
MARGIN_Y = 0.45

SAFE_LEFT = -FRAME_W / 2 + MARGIN_X
SAFE_RIGHT = FRAME_W / 2 - MARGIN_X
SAFE_TOP = FRAME_H / 2 - MARGIN_Y
SAFE_BOTTOM = -FRAME_H / 2 + MARGIN_Y
SAFE_WIDTH = SAFE_RIGHT - SAFE_LEFT

# The content area sits below the slide header.
CONTENT_TOP = 2.1
CONTENT_BOTTOM = SAFE_BOTTOM
CONTENT_HEIGHT = CONTENT_TOP - CONTENT_BOTTOM
CONTENT_CENTER_Y = (CONTENT_TOP + CONTENT_BOTTOM) / 2

# Text blocks wider than this are hard to read; wrap them.
MEASURE = 11.5

# Stroke widths.
STROKE_HAIRLINE = 1.5
STROKE_AXIS = 2.0
STROKE_CURVE = 4.0

# Timing (seconds).
HOLD = 1.2  # every section ends on a still frame at least this long
FADE = 0.5  # the clear at the start of a section
NARRATION_TAIL = 0.35  # breath after each narration block

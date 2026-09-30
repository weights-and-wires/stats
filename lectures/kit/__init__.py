"""The lecture kit: shared style and structure for every manim lecture.

Import everything a scene needs from here:

    from manim import *
    import kit
    from kit import theme as th

    class Lecture(kit.Lecture):
        def construct(self):
            self.title_slide()
            ...

See `lectures/AUTHORING.md` for the conventions and a full example.
"""

from . import theme
from .blocks import (
    Derivation,
    arrow_note,
    bullets,
    build,
    callout,
    fit,
    mark,
    pill,
    table,
    title_card,
    underline,
    where_next,
)
from .lecture import Lecture, LectureError, Narration, next_chapter, read_chapter
from .plots import (
    RepeatedSampling,
    RunningHistogram,
    axes,
    bars,
    density,
    dots_on_axis,
    legend,
    rng,
    scatter,
    stacked_dots,
    tail,
    vline,
)
from .text import formula, heading, label, math_label, prose, stack

__all__ = [
    "Derivation",
    "Lecture",
    "LectureError",
    "Narration",
    "RepeatedSampling",
    "RunningHistogram",
    "arrow_note",
    "axes",
    "bars",
    "build",
    "bullets",
    "callout",
    "density",
    "dots_on_axis",
    "fit",
    "formula",
    "heading",
    "label",
    "legend",
    "mark",
    "math_label",
    "next_chapter",
    "pill",
    "prose",
    "read_chapter",
    "rng",
    "scatter",
    "stack",
    "stacked_dots",
    "table",
    "tail",
    "theme",
    "title_card",
    "underline",
    "vline",
    "where_next",
]

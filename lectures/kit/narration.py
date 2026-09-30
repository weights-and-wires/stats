"""Offline narration: Kokoro speech synthesis, a cache, and caption cues.

A narration block is split into sentences. Each sentence is synthesised on
its own, so the kit knows exactly when every sentence starts and ends. That
gives captions that match the voice to the frame, and it lets a scene start
an animation on a given sentence.

Audio is cached by a hash of the model, voice, speed, and spoken text, under
`lectures/.cache/tts/`. Re-rendering a scene whose narration has not changed
never runs the synthesiser.

The caption text and the spoken text can differ. Captions keep symbols such
as `σ²` and `x̄`; the voice reads them through `PRONUNCIATIONS` below, or
through the `say=` override on `Lecture.narrate`.
"""

from __future__ import annotations

import hashlib
import os
import re
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# The voice. Changing any of these changes every cache key, so every lecture
# is resynthesised on its next render.
MODEL_ID = "kokoro-v1.0"
VOICE = "af_heart"
SPEED = 0.94
LANG = "en-us"
SAMPLE_RATE = 24000

# Silence between sentences inside one narration block, in seconds.
SENTENCE_GAP = 0.3

# Longest caption cue, in characters. Two lines of about 42.
CUE_MAX_CHARS = 84

REPO = Path(__file__).resolve().parents[2]
CACHE_DIR = Path(os.environ.get("LECTURE_TTS_CACHE", REPO / "lectures" / ".cache" / "tts"))

# Spoken forms. Applied in order to the text sent to the synthesiser only;
# captions keep the original. Patterns are regular expressions.
PRONUNCIATIONS: list[tuple[str, str]] = [
    # Decimals digit by digit: espeak reads "0.604" as "zero. six hundred four".
    (r"(\d+)\.(\d+)", lambda m: f"{m.group(1)} point {' '.join(m.group(2))}"),
    # Ordinals on a letter: "k-th" would be spelt out as "k t h".
    (r"\b([a-z])-th\b", r"\1'th"),
    # Letters with a combining macron: x̄, X̄.
    (r"([A-Za-z])̄", r"\1 bar"),
    (r"χ²", "chi-square"),
    (r"χ", "kai"),
    (r"([A-Za-zσμ])²", r"\1 squared"),
    (r"²", " squared"),
    (r"³", " cubed"),
    (r"σ", "sigma"),
    (r"μ", "mew"),
    (r"θ", "theta"),
    (r"λ", "lambda"),
    (r"ν", "new"),
    (r"α", "alpha"),
    (r"β", "beta"),
    (r"δ", "delta"),
    (r"Φ", "fie"),
    (r"φ", "fie"),
    (r"Σ", "the sum of"),
    (r"√\s*([A-Za-z0-9]+)", r"root \1"),
    (r"≈", " about "),
    (r"≤", " at most "),
    (r"≥", " at least "),
    (r"±", " plus or minus "),
    (r"×", " times "),
    (r"÷", " divided by "),
    (r"∞", " infinity "),
    (r"→", " tends to "),
    (r"=", " equals "),
    (r"\s*/\s*", " over "),
    # A letter, a minus sign, a digit: n − 1, n-1.
    (r"\b([A-Za-z])\s*[−-]\s*(\d+)\b", r"\1 minus \2"),
    (r"−", " minus "),
    # Subscript digits read as plain digits.
    (r"[₀-₉]+", lambda m: " " + m.group(0).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))),
    (r"\bi\.i\.d\.", "I I D"),
    (r"\bBerger\b", "Burger"),
    (r"\bidempotent\b", "eye-dem-potent"),
    (r"\bCochran\b", "Cockran"),
]

# A sentence ends at . ! or ? followed by a space and a capital letter, a
# digit, or a quotation, so "i.i.d. normal" and "0.0228" stay whole.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])")


def split_sentences(text: str) -> list[str]:
    """Splits narration into sentences, collapsing whitespace."""
    text = " ".join(text.split())
    return [s for s in _SENTENCE_END.split(text) if s]


def spoken(text: str) -> str:
    """Returns the text the synthesiser reads for a caption sentence."""
    out = text
    for pattern, repl in PRONUNCIATIONS:
        out = re.sub(pattern, repl, out)
    return " ".join(out.split())


def _chunks(sentence: str, limit: int = CUE_MAX_CHARS) -> list[str]:
    """Splits one sentence into balanced caption pieces of at most `limit`.

    The pieces come out close to equal length, so a sentence never ends on
    a one-word cue. A break prefers to follow a comma or a dash.
    """
    if len(sentence) <= limit:
        return [sentence]
    words = sentence.split(" ")
    pieces = -(-len(sentence) // limit)  # ceiling division
    target = len(sentence) / pieces
    out: list[str] = []
    line = ""
    for i, word in enumerate(words):
        candidate = f"{line} {word}".strip()
        if line and len(candidate) > limit:
            out.append(line)
            line = word
            continue
        line = candidate
        left = len(" ".join(words[i + 1 :]))
        if len(out) < pieces - 1 and left and (
            len(line) >= target or (len(line) >= 0.7 * target and line[-1] in ",;:—")
        ):
            out.append(line)
            line = ""
    if line:
        out.append(line)
    return out


@dataclass
class Cue:
    """One caption cue, in seconds from the start of its narration block."""

    start: float
    end: float
    text: str


@dataclass
class Speech:
    """A synthesised narration block."""

    path: Path
    duration: float
    text: str
    sentences: list[Cue] = field(default_factory=list)  # one per sentence
    cues: list[Cue] = field(default_factory=list)  # caption-sized pieces


class Voice:
    """Synthesises and caches narration."""

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = Path(cache_dir) / f"{MODEL_ID}-{VOICE}-{SPEED}"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._engine = None
        self.synthesised = 0  # sentences synthesised in this process
        self.cached = 0  # sentences served from the cache

    # The engine loads on the first cache miss, so a fully cached render
    # never touches the model.
    def _kokoro(self):
        if self._engine is None:
            try:
                from kokoro_onnx import Kokoro
            except ImportError as err:  # pragma: no cover - outside the image
                raise RuntimeError(
                    "kokoro_onnx is not installed. Render inside the lecture image: "
                    "python lectures/build.py <target>."
                ) from err
            model = os.environ.get("KOKORO_MODEL", "/opt/kokoro/kokoro-v1.0.onnx")
            voices = os.environ.get("KOKORO_VOICES", "/opt/kokoro/voices-v1.0.bin")
            self._engine = Kokoro(model, voices)
        return self._engine

    @staticmethod
    def _key(spoken_text: str) -> str:
        blob = f"{MODEL_ID}|{VOICE}|{SPEED}|{LANG}|{spoken_text}".encode()
        return hashlib.sha256(blob).hexdigest()[:24]

    def _sentence_audio(self, spoken_text: str) -> np.ndarray:
        path = self.cache_dir / f"{self._key(spoken_text)}.wav"
        if path.exists():
            self.cached += 1
            return _read_wav(path)
        samples, rate = self._kokoro().create(spoken_text, voice=VOICE, speed=SPEED, lang=LANG)
        if rate != SAMPLE_RATE:
            raise RuntimeError(f"Kokoro returned {rate} Hz audio; the kit expects {SAMPLE_RATE} Hz.")
        pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
        _write_wav(path, pcm)
        self.synthesised += 1
        return pcm

    def speak(self, text: str, say: str | None = None) -> Speech:
        """Synthesises a narration block and returns its audio and timings.

        Args:
          text: What the captions and speaker notes show.
          say: What the voice reads instead, if the automatic spoken form is
            wrong. It must have the same number of sentences as `text`, so
            the captions stay in step with the voice.
        """
        captions = split_sentences(text)
        if not captions:
            raise ValueError("Narration text is empty.")
        if say is None:
            voiced = [spoken(s) for s in captions]
        else:
            voiced = split_sentences(say)
            if len(voiced) != len(captions):
                raise ValueError(
                    f"`say` has {len(voiced)} sentences but the text has {len(captions)}; "
                    "give them the same number of sentences."
                )
        gap = np.zeros(int(SENTENCE_GAP * SAMPLE_RATE), dtype=np.int16)
        pieces: list[np.ndarray] = []
        sentences: list[Cue] = []
        cues: list[Cue] = []
        cursor = 0
        for i, (caption, voice_text) in enumerate(zip(captions, voiced)):
            if i:
                pieces.append(gap)
                cursor += len(gap)
            pcm = self._sentence_audio(voice_text)
            start = cursor / SAMPLE_RATE
            end = (cursor + len(pcm)) / SAMPLE_RATE
            sentences.append(Cue(start, end, caption))
            # Share the sentence's time among its caption pieces by length.
            parts = _chunks(caption)
            total = sum(len(p) for p in parts)
            t = start
            for part in parts:
                dt = (end - start) * len(part) / total
                cues.append(Cue(t, t + dt, part))
                t += dt
            pieces.append(pcm)
            cursor += len(pcm)
        audio = np.concatenate(pieces)
        whole = self.cache_dir / "blocks" / f"{self._key('|'.join(voiced))}.wav"
        if not whole.exists():
            whole.parent.mkdir(parents=True, exist_ok=True)
            _write_wav(whole, audio)
        return Speech(whole, len(audio) / SAMPLE_RATE, " ".join(captions), sentences, cues)


def _write_wav(path: Path, pcm: np.ndarray) -> None:
    tmp = path.with_suffix(".tmp")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())
    tmp.replace(path)


def _read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)

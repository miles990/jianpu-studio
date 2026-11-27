"""The printed page reads like a printed erhu part (ninth round).

* Numbers are engraved a third larger than LilyPond's staff size of the same name
  (``engraving.PRINT_SCALE``): about 4.7 mm tall for a new score.
* A fingering stands above the octave dot and clear of its number -- a 「一」 is not an overline.
* Slurs and ties clear the octave dots, at their ends too.
* The last line is set to the full width when it holds enough music; a short one is not pulled.
* Long scores still fill and turn pages.

Everything is read from LilyPond's SVG output of the very ``score.ly`` the app engraves: where
it put the text origins, the dot glyphs and the curves. No text is extracted from a PDF and no
assertion depends on the metrics of the text font in use.
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from jianpu_studio import editing, engraving
from jianpu_studio.engine import lilypond_env, render
from jianpu_studio.model import Note, Part, Project, Score

sys.path.insert(0, str(Path(__file__).parent))
from test_screen_print_signs import etude, lilypond, path_extent, twinkle  # noqa: E402,F401

CLASSES = ("NoteHead", "Rest", "Script", "Fingering", "Slur", "Tie", "BarLine")
LABELS = "\\layout { \\context { \\Score\n" + "".join(
    f"  \\override {grob}.output-attributes = #'((class . \"{grob}\"))\n" for grob in CLASSES) + "} }\n"
_NUMBER = r"-?\d+(?:\.\d+)?"
MM_PER_POINT = 25.4 / 72


class Page:
    """One printed page: text origins, dot glyphs, curves and bar lines, in staff spaces."""

    def __init__(self, path):
        root = ET.parse(path).getroot()
        box = [float(v) for v in root.get("viewBox").split()]
        self.mm = float(re.match(_NUMBER, root.get("width"))[0]) / box[2]      # mm per unit
        self.width = box[2]
        self.texts, self.dots, self.curves, self.barlines = [], [], [], []
        for group in root.iter():
            cls = group.get("class")
            if cls not in CLASSES:
                continue
            for inner in group.iter():
                move = re.match(rf"translate\(({_NUMBER}), ({_NUMBER})\)", inner.get("transform") or "")
                if not move:
                    continue
                x, y = float(move[1]), float(move[2])
                for element in inner:
                    tag = element.tag.rsplit("}", 1)[-1]
                    if tag == "text":
                        self.texts.append((cls, "".join(element.itertext()).strip(), x, y,
                                           float(element.get("font-size"))))
                    elif tag == "rect" and cls == "BarLine":
                        self.barlines.append((x + float(element.get("x", 0)), y + float(element.get("y", 0))))
                    elif tag == "path" and cls in ("Slur", "Tie"):
                        points = [float(v) for v in re.findall(_NUMBER, element.get("d"))]
                        pairs = [(x + a, y + b) for a, b in zip(points[0::2], points[1::2])]
                        if len(pairs) >= 8:      # M p0 C p1 p2 p3 [L] p3' C ... : the two edges of the curve
                            self.curves.append((cls, pairs[0:4], pairs[-4:]))
                    elif tag == "path" and cls == "Script":
                        scale = re.match(rf"scale\(({_NUMBER})", element.get("transform") or "")
                        low, high = path_extent(element.get("d"))
                        width = (high - low) * (float(scale[1]) if scale else 1.0)
                        if width < 0.6 and abs(low + high) < 1e-6:        # a round dot centred on its origin
                            self.dots.append((x, y, width / 2))

    def heads(self):
        size = max(t[4] for t in self.texts if t[0] == "NoteHead")
        return [t for t in self.texts if t[0] in ("NoteHead", "Rest") and t[4] == size]

    def rows(self):
        return sorted({round(t[3], 1) for t in self.heads()})


def engrave(score, tmp_path, lilypond, draft=False):  # noqa: F811
    """(pages, log, ly) of the score as the app prints it."""
    result = render(Project(score).notation(draft=draft), tmp_path.resolve(), lilypond, create_pdf=False,
                    staff_size=score.staff_size, paper_size=score.paper_size)
    ly = result.lilypond.read_text(encoding="utf-8")
    labelled = tmp_path / "labelled.ly"
    labelled.write_text(ly.replace("\\score {", LABELS + "\\score {", 1), encoding="utf-8")
    subprocess.run([str(lilypond), "-dbackend=svg", "-dno-point-and-click", "-o", str(tmp_path / "page"),
                    str(labelled)], env=lilypond_env(), capture_output=True, check=True, timeout=600)
    pages = sorted(tmp_path.glob("page*.svg"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
    return [Page(p) for p in pages], result.log, ly


def problems(log):
    return [line for line in log.splitlines() if re.search(r"warning|error", line, re.I)]


def new_score(**fields):
    return Score(staff_size=editing.NEW_SCORE_STAFF_SIZE, **fields)


def marked():
    """High and low notes with fingerings, slurs starting and ending on dotted notes, ties."""
    e, N = 8, Note
    notes = [
        N(1, octave=1, duration=e, marks=("finger.1", "bow.down"), spans_start=("line.slur",)), N(2, octave=1, duration=e),
        N(3, octave=1, duration=e, marks=("finger.3",)), N(5, octave=1, duration=e, spans_end=("line.slur",)),
        N(6, marks=("finger.1",)), N(5, octave=1, duration=e, marks=("finger.1",), spans_start=("line.slur",)),
        N(3, octave=1, duration=e, spans_end=("line.slur",)),
        N(2, octave=1, duration=e, marks=("finger.1",), spans_start=("line.slur",)),
        N(1, octave=2, duration=e, spans_end=("line.slur",)), N(6, marks=("finger.2",)),
        N(1, octave=1, marks=("finger.1",), tie=True), N(1, octave=1, duration=e), N(2, duration=e, marks=("finger.1",)),
        N(6, duration=e, marks=("finger.1", "bow.up"), spans_start=("line.slur",)), N(1, octave=1, duration=e, spans_end=("line.slur",)),
        N(2, marks=("finger.1",), tie=True), N(2, duration=e), N(3, octave=1, duration=e, marks=("finger.0",)),
        N(5, octave=1, tie=True), N(5, octave=1, duration=2), N(3), N(2),
    ]
    score = new_score(title="指法與連線", key="D", notes=notes)
    score.validate()
    assert score.notation_error() is None
    return score


# ---------------------------------------------------------------- 1. size
def test_a_new_score_is_engraved_a_third_larger_than_the_staff_size_of_its_name():
    assert editing.NEW_SCORE_STAFF_SIZE == 24
    assert engraving.print_staff_size(24) == 32 and engraving.print_staff_size(20) == pytest.approx(26.67, abs=0.01)
    assert engraving.print_staff_size(16) > 21 and engraving.print_staff_size(30) == 40
    # the line planner counts with the engraved size: a larger number, fewer staff spaces per line
    small, large = new_score(notes=[Note(1)] * 4), new_score(notes=[Note(1)] * 4)
    small.staff_size = 20
    assert engraving.line_capacity(large) < engraving.line_capacity(small)
    space_mm = 32 / 4 * MM_PER_POINT
    assert engraving.line_capacity(large) == pytest.approx(0.96 * (190 / space_mm - 4.5))


@pytest.mark.integration
def test_the_numbers_of_a_new_score_are_printed_large(tmp_path, lilypond):  # noqa: F811
    score = twinkle(bars=8)
    score.staff_size = editing.NEW_SCORE_STAFF_SIZE
    pages, log, ly = engrave(score, tmp_path, lilypond)
    assert problems(log) == []
    assert "#(set-global-staff-size 32)" in ly
    page = pages[0]
    assert page.mm == pytest.approx(32 / 4 * MM_PER_POINT, rel=0.01)          # one unit is one staff space
    em_mm = page.heads()[0][4] * page.mm
    # A number is set at 11 pt per 20 pt of staff size: an em of 6.2 mm, of which a digit takes
    # about three quarters (4.7 mm measured; 3.6 mm before, when 24 meant LilyPond's 24).
    assert em_mm == pytest.approx(11 * 32 / 20 * MM_PER_POINT, rel=0.02)
    assert em_mm > 6.0
    # everything is scaled together: fingering and text sizes keep their ratio to the numbers
    marks, _, _ = engrave(marked(), tmp_path / "marked", lilypond)
    head = marks[0].heads()[0][4]
    fingering = [t for t in marks[0].texts if t[0] == "Fingering"]
    assert fingering and all(t[4] == pytest.approx(head * 0.794, rel=0.02) for t in fingering)


# ---------------------------------------------------------------- 2. fingering
@pytest.mark.integration
def test_a_fingering_stands_above_the_dot_and_clear_of_its_number(tmp_path, lilypond):  # noqa: F811
    score = marked()
    pages, log, _ = engrave(score, tmp_path, lilypond)
    assert problems(log) == []                 # (a fingering under a slur start was a cyclic dependency)
    assert len(pages) == 1
    page = pages[0]
    heads = sorted(page.heads(), key=lambda t: (round(t[3], 1), t[2]))
    em = heads[0][4]
    fingerings = [t for t in page.texts if t[0] == "Fingering"]
    assert len(fingerings) == sum(any(m.startswith("finger.") for m in n.marks) for n in score.notes)
    seen_dotted = seen_plain = 0
    for _, text, x, y, size in fingerings:
        head = min((h for h in heads if abs(h[3] - y) < 8 and h[3] > y), key=lambda h: abs(h[2] + 0.28 * em - x - 0.4 * size))
        dots = [d for d in page.dots if abs(d[0] - head[2] - 0.28 * em) < 0.5 and 0 < head[3] - d[1] < 4]
        rise = head[3] - y                     # baseline of the fingering above the baseline of its number
        if dots:
            seen_dotted += 1
            top = min(d[1] - d[2] for d in dots)
            # above the dot, with air: its baseline (the ink starts there or higher) clears the dot
            assert y < top - 0.25, (text, y, top)
        else:
            seen_plain += 1
            # Before, a 「一」 sat 0.2 staff spaces over the digit: its baseline 0.78 em above the
            # number's (the stroke is drawn above its own baseline); now half a staff space more.
            assert rise > 0.9 * em, (text, rise / em)
    assert seen_dotted >= 3 and seen_plain >= 3


@pytest.mark.integration
@pytest.mark.parametrize("make, count", [(marked, 4), (etude, 1)], ids=["marked", "etude"])
def test_a_slur_starting_on_a_fingered_note_starts_above_the_fingering(tmp_path, lilypond, make, count):  # noqa: F811
    pages, _, _ = engrave(make(), tmp_path, lilypond)
    page = pages[0]
    fingerings = [t for t in page.texts if t[0] == "Fingering"]
    slurs = [c for c in page.curves if c[0] == "Slur"]
    assert len(slurs) == (4 if make is marked else 2)
    checked = 0
    for _, lower, upper in slurs:
        start = lower[0]
        under = [t for t in fingerings if abs(t[2] + 0.4 * t[4] - start[0]) < 1.0 and 0 < t[3] - start[1] + 3 < 6]
        for _, text, x, y, size in under:
            checked += 1
            # the curve starts well above the fingering's baseline (it started on the 「一」 of
            # the étude's 6: baseline and curve end at one height)
            assert start[1] < y - 0.5 * size, (text, start, y)
    assert checked == count


# ---------------------------------------------------------------- 3. curves and dots
def bezier(points, t):
    u = 1 - t
    return tuple(u ** 3 * points[0][k] + 3 * u * u * t * points[1][k] + 3 * u * t * t * points[2][k]
                 + t ** 3 * points[3][k] for k in (0, 1))


def curve_y(points, x):
    """y of a curve at ``x`` (its end when ``x`` is beyond it)."""
    if points[0][0] > points[3][0]:
        points = points[::-1]
    if x <= points[0][0]:
        return points[0][1]
    if x >= points[3][0]:
        return points[3][1]
    low, high = 0.0, 1.0
    for _ in range(40):
        mid = (low + high) / 2
        if bezier(points, mid)[0] < x:
            low = mid
        else:
            high = mid
    return bezier(points, low)[1]


def clearances(page, cls):
    """For every dot under a curve of ``cls``: (space between the dot's top and the curve, at end?)."""
    out = []
    for kind, first, second in page.curves:
        if kind != cls:
            continue
        left, right = sorted((first[0][0], first[3][0]))
        for x, y, radius in page.dots:
            if left - 0.5 <= x <= right + 0.5 and 0 <= y - min(first[0][1], first[3][1]) + 2 < 5:
                lowest = max(curve_y(first, x), curve_y(second, x))        # y grows downwards
                out.append(((y - radius) - lowest, x < left + 0.5 or x > right - 0.5))
    return out


@pytest.mark.integration
@pytest.mark.parametrize("make", [marked, etude], ids=["marked", "etude"])
def test_slurs_and_ties_clear_the_octave_dots(tmp_path, lilypond, make):  # noqa: F811
    pages, log, _ = engrave(make(), tmp_path, lilypond)
    assert problems(log) == []
    page = pages[0]
    slurs = clearances(page, "Slur")
    assert len([c for c in slurs if c[1]]) >= (5 if make is marked else 1)       # dots at slur ends
    assert all(gap > 0.45 for gap, _ in slurs), slurs      # 0.3 before: the curve end sat on the dot
    if make is marked:
        assert len(slurs) >= 7
        ties = clearances(page, "Tie")
        assert len(ties) >= 2 and all(gap > 0.45 for gap, _ in ties), ties       # 1'~1': it ran through both dots


# ---------------------------------------------------------------- 4. the last line
def line_ends(page):
    """x of the last bar line of every system."""
    return [max(x for x, y in page.barlines if abs(y - row) < 4) for row in page.rows()]


@pytest.mark.integration
def test_a_full_last_line_is_set_to_the_width_and_a_short_one_is_not(tmp_path, lilypond):  # noqa: F811
    eight = twinkle(bars=8)
    eight.staff_size = editing.NEW_SCORE_STAFF_SIZE
    assert engraving.last_line_fills(eight) and "fill-last" in Project(eight).notation().splitlines()[0]
    pages, log, ly = engrave(eight, tmp_path / "eight", lilypond)
    assert problems(log) == [] and "ragged-last = ##f" in ly
    first, last = line_ends(pages[0])
    assert last == pytest.approx(first, abs=0.5)             # (the final bar line is a thin and a thick one)
    # the coda of the étude is two bars: left at its natural width
    score = etude()
    assert not engraving.last_line_fills(score) and "fill-last" not in Project(score).notation().splitlines()[0]
    pages, _, ly = engrave(score, tmp_path / "etude", lilypond)
    ends = line_ends(pages[0])
    assert "ragged-last = ##f" not in ly and ends[-1] < 0.6 * ends[0]
    # one short line alone is not pulled across the page either
    two = new_score(notes=[Note(1), Note(2), Note(3), Note(4)] * 2)
    assert not engraving.last_line_fills(two)
    pages, _, _ = engrave(two, tmp_path / "two", lilypond)
    assert line_ends(pages[0])[0] < 0.6 * pages[0].width
    # text-mode sources carry no option: their last line keeps its natural width
    assert "ragged-last = ##f" not in render("1 2 3 4\n", (tmp_path / "raw").resolve(), lilypond,
                                             create_pdf=False).lilypond.read_text(encoding="utf-8")


# ---------------------------------------------------------------- 5. pages
def long_score(bars, parts=1):
    pattern = [(1, 0), (2, 0), (3, 0), (5, 0), (6, 0), (1, 1), (2, 1), (3, 1)]

    def part(shift):
        notes = []
        for b in range(bars):
            kind = (b + shift) % 4
            if kind == 0:
                notes += [Note(pattern[(b + k) % 8][0], octave=pattern[(b + k) % 8][1]) for k in range(4)]
            elif kind == 1:
                notes += [Note(pattern[(b + k) % 8][0], octave=pattern[(b + k) % 8][1], duration=8) for k in range(8)]
            elif kind == 2:
                notes += [Note(pattern[b % 8][0], duration=2), Note(pattern[(b + 2) % 8][0], duration=2)]
            else:
                notes += [Note(pattern[b % 8][0], dotted=True), Note(pattern[(b + 1) % 8][0], duration=8),
                          Note(pattern[(b + 3) % 8][0], duration=2)]
        return notes
    if parts == 1:
        return new_score(title="長曲", key="G", notes=part(0))
    return new_score(title="二重奏", key="G", parts=[Part("二胡一", part(0)), Part("二胡二", part(2))])


@pytest.mark.integration
@pytest.mark.parametrize("parts", [1, 2])
def test_a_long_score_fills_its_pages_and_turns_them(tmp_path, lilypond, parts):  # noqa: F811
    score = long_score(64, parts)
    pages, log, _ = engrave(score, tmp_path, lilypond)
    assert problems(log) == []
    assert 2 <= len(pages) <= (2 if parts == 1 else 5)
    rows = [len(page.rows()) // parts for page in pages]
    # four bars on every line; three in the duet, whose part names take room at the left
    assert sum(rows) == (16 if parts == 1 else 22)
    assert all(count >= (7 if parts == 1 else 4) for count in rows[:-1])       # full pages are full
    for page in pages:                                       # every line is set to the width
        ends = line_ends(page)[::parts]
        assert max(ends) - min(ends) < 0.5

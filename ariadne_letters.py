"""Draws the letters of Αριάδνη as separate cake stamps, the accent on its own: writes svg/ariadne/<n>_<letter>_{outer,inner}.svg.

  uv run --with fonttools --with shapely ariadne_letters.py [path to constanz.ttf]

The font is Constantia Bold Italic, which comes with Windows (the font file itself is not in this repo). The tallest letter, δ, is 40 mm and the rest are in
proportion. Every plate is 60 mm high with the letters' baseline at the same height, so plates standing on one line
give letters standing on one line. The accent has a small plate of its own.

The STLs in stl/ariadne come from the cookie site's MCP (convert_svg_to_stamp: outer and inner SVG, sizeCm 6, mirror on,
lineWidenMm 0, handle on). The handle is the same for all eight, so it is there once: print it eight times.
"""
import os, sys
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

LETTERS = [("Α", "alpha"), ("ρ", "rho"), ("ι", "iota"), ("α", "alpha_small"), ("΄", "accent"), ("δ", "delta"), ("ν", "nu"), ("η", "eta")]
TALLEST = 40       # mm, height of the tallest letter
PLATE = 60         # mm, height of every plate
MARGIN = 3         # mm of plate beside the letter
MIN_WIDTH = 24     # mm, so that the socket for the handle has walls round it
CORNER = 4
SIZE_CM = 6        # the site makes 100 mm in the SVG come out at this size
STEPS = 24         # straight pieces for each curve


class Outline(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        self.contours[-1].append(p)

    def _curveToOne(self, b, c, d):
        a = self._getCurrentPoint()
        for i in range(1, STEPS + 1):
            t, u = i / STEPS, 1 - i / STEPS
            self.contours[-1].append(tuple(u**3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t**3 * d[k] for k in (0, 1)))


def area(c):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2


def shape(font, char):
    glyphs = font.getGlyphSet()
    name = font.getBestCmap()[ord(char)]
    pen = Outline(glyphs)
    glyphs[name].draw(pen)
    pen.contours = [c for c in pen.contours if len(c) > 2]    # single points are anchors, not shapes
    solid = area(max(pen.contours, key=lambda c: abs(area(c)))) > 0
    parts = {True: [], False: []}
    for c in pen.contours:
        parts[(area(c) > 0) == solid].append(Polygon(c).buffer(0))
    return unary_union(parts[True]).difference(unary_union(parts[False])), glyphs[name].width


def accent(font):
    """The accent of the ά, where it stands above the letter."""
    marked, width = shape(font, "ά")
    parts = sorted(marked.geoms, key=lambda p: p.bounds[1])
    assert len(parts) == 2, "the accent touches the letter"
    return parts[1], width


def path(geometry):
    rings = [r for p in getattr(geometry, "geoms", [geometry]) for r in (p.exterior, *p.interiors)]
    return " ".join("M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in r.coords[:-1]) + " Z" for r in rings)


def save(file, geometry, w, h):
    k = 100 / (SIZE_CM * 10)
    page = affinity.scale(geometry, k, -k, origin=(0, 0))
    page = affinity.translate(page, 0, h * k)
    with open(file, "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * k:.3f}mm" height="{h * k:.3f}mm" viewBox="0 0 {w * k:.3f} {h * k:.3f}">\n'
                f'<path fill="black" fill-rule="evenodd" d="{path(page)}"/>\n</svg>\n')


def letters(font):
    """(char, name, letter in mm on its plate, plate) for each letter, and the whole name set as text."""
    raw = [(c, n, *(accent(font) if n == "accent" else shape(font, c))) for c, n in LETTERS]
    scale = TALLEST / max(g.bounds[3] - g.bounds[1] for _, _, g, _ in raw)
    sized = [(c, n, affinity.scale(g, scale, scale, origin=(0, 0)), w * scale) for c, n, g, w in raw]
    low, high = min(g.bounds[1] for _, _, g, _ in sized), max(g.bounds[3] for _, _, g, _ in sized)
    baseline = (PLATE - high - low) / 2
    result, text, x = [], [], 0
    for c, n, g, advance in sized:
        if n == "accent":    # above the letter before it
            text.append(affinity.translate(g, x - advance, 0))
        else:
            text.append(affinity.translate(g, x, 0))
            x += advance
        ink = g.bounds[2] - g.bounds[0]
        width = max(MIN_WIDTH, ink + 2 * MARGIN)
        height, up = (MIN_WIDTH, (MIN_WIDTH - g.bounds[1] - g.bounds[3]) / 2) if n == "accent" else (PLATE, baseline)
        plate = box(CORNER, CORNER, width - CORNER, height - CORNER).buffer(CORNER, quad_segs=32)
        result.append((c, n, affinity.translate(g, (width - ink) / 2 - g.bounds[0], up), plate))
    return result, unary_union(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    here = os.path.dirname(os.path.abspath(__file__))
    file = sys.argv[1] if len(sys.argv) > 1 else "C:/Windows/Fonts/constanz.ttf"
    done, text = letters(TTFont(file))
    for i, (c, n, g, plate) in enumerate(done, 1):
        w, h = plate.bounds[2:]
        assert plate.buffer(-1).contains(g), f"{c} does not fit its plate"
        for part, geometry in (("outer", plate), ("inner", g)):
            save(f"{here}/svg/ariadne/{i}_{n}_{part}.svg", geometry, w, h)
        thin = next(t / 100 for t in range(20, 400, 5) if g.buffer(-t / 200).buffer(t / 200 + .02).area < g.area * .985)
        print(f"{c} {n}: {g.bounds[2]-g.bounds[0]:.1f} x {g.bounds[3]-g.bounds[1]:.1f} mm, plate {w:.1f} x {h:.0f}, thin strokes from about {thin} mm")
    print(f"whole name: {text.bounds[2]-text.bounds[0]:.0f} mm wide")

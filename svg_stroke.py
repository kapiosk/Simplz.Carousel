"""Re-stroke an OpenSCAD SVG export, and render it to PNG.

OpenSCAD exports 2D shapes as SVG with a fixed 0.5 mm stroke. This writes a copy
with another stroke width, the page grown so the wider line isn't clipped (the
stroke is centred on the path, so half of it lies outside the shape), and
renders that copy to a 300 dpi greyscale PNG on white with Inkscape, as the
other PNGs in png/ are made.

    python svg_stroke.py 2 svg/carousel_outline.svg svg/carousel_stencil.svg

writes svg/carousel_outline_2mm.svg and png/carousel_outline_2mm.png, and the
same for every file named. The SVG's units must be mm, as OpenSCAD writes them.
"""
import math
import os
import re
import subprocess
import sys

INKSCAPE = os.environ.get("INKSCAPE", r"C:\Program Files\Inkscape\bin\inkscape.exe")
DPI = 300


def restroke(src, width):
    text = open(src, encoding="utf-8").read()
    x, y, w, h = (float(v) for v in re.search(r'viewBox="([^"]+)"', text).group(1).split())
    # grow the page by half the new stroke and a little white, rounded up to whole mm
    pad = math.ceil(width / 2 + 0.25)
    x, y, w, h = x - pad, y - pad, w + 2 * pad, h + 2 * pad
    fmt = lambda v: ("%g" % v)
    text, n = re.subn(r'stroke-width="[^"]*"', 'stroke-width="%s"' % fmt(width), text)
    if n == 0:
        raise SystemExit(src + ": no stroke-width to change")
    text = re.sub(r'viewBox="[^"]+"', 'viewBox="%s"' % " ".join(map(fmt, (x, y, w, h))), text)
    text = re.sub(r'width="[^"]*mm"', 'width="%smm"' % fmt(w), text, count=1)
    text = re.sub(r'height="[^"]*mm"', 'height="%smm"' % fmt(h), text, count=1)
    return text


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    width = float(sys.argv[1])
    tag = "_%smm" % ("%g" % width).replace(".", "_")
    here = os.path.dirname(os.path.abspath(__file__))
    for src in sys.argv[2:]:
        stem = os.path.splitext(os.path.basename(src))[0]
        svg = os.path.join(os.path.dirname(src), stem + tag + ".svg")
        png = os.path.join(here, "png", stem + tag + ".png")
        with open(svg, "w", encoding="utf-8", newline="\n") as f:
            f.write(restroke(src, width))
        subprocess.run([INKSCAPE, svg, "--export-type=png", "--export-dpi=%d" % DPI,
                        "--export-background=white", "--export-background-opacity=1",
                        "--export-png-color-mode=Gray_8", "--export-filename=" + png],
                       check=True, capture_output=True)
        print(svg, "->", png)


if __name__ == "__main__":
    main()

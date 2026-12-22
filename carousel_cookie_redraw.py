"""Redrawn carousel cookie designs as clean SVG line art (black on white).

Units: 1 unit = 0.9 mm when the longest side is made 9 cm (both designs are 100 units on the longest side).

    uv run --with shapely carousel_cookie_redraw.py svg            line art: svg/carousel_cookie_{square,tall}.svg
    uv run --with shapely carousel_cookie_redraw.py out filled     for OpenSCAD: <name>_inner.svg (strokes) and
                                                                    <name>_outer.svg (the cookie shape), 100 mm on the longest side

OpenSCAD reads fills only, so turn the _inner strokes into fills before use, e.g. with Inkscape:
    inkscape <name>_inner.svg --actions="select-all:all;object-to-path;object-stroke-to-path;export-filename:<name>_inner_filled.svg;export-plain-svg;export-do"
The cutters and stamps in stl/ were made from _outer.svg and _inner_filled.svg with the Simplz.OpenSCAD MCP tools
convert_svg_to_cutter and convert_svg_to_stamp (sizeCm 9, mirror on; lineWidenMm 0 for the stamps, so lines stay as drawn).
The square stamp has no border (its _inner leaves the cookie's outline out) and a handle (handle on): a separate knob,
stl/carousel_cookie_square_stamp_handle.stl, glued into the socket in the stamp's back.
"""
import math
import sys
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FILLED = len(sys.argv) > 2 and sys.argv[2] == "filled"   # for OpenSCAD: no background, 1 unit = 1 mm, outer shape file
MM = 1.0 if FILLED else 0.9
RING = 1.8      # cookie outline stroke
LINE = 1.0      # detail lines
THIN = 0.9      # poles, roof panel lines


def catmull(pts, closed=True, t=0.5):
    """Smooth path through pts (Catmull-Rom -> cubic Bezier)."""
    n = len(pts)
    P = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = "M %.2f %.2f " % pts[0]
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 3, p1[1] + (p2[1] - p0[1]) * t / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 3, p2[1] - (p3[1] - p1[1]) * t / 3)
        d += "C %.2f %.2f %.2f %.2f %.2f %.2f " % (c1 + c2 + p2)
    return d + ("Z" if closed else "")


def poly_d(poly):
    xs, ys = poly.exterior.coords.xy
    return "M " + " L ".join("%.2f %.2f" % p for p in zip(xs, ys)) + " Z"


def svg(w, h, body, name, margin=6, outer=None, border=""):
    """border: the cookie's outline, drawn in the line art but left out of the stamp's raised pattern."""
    if not FILLED:
        body = border + body
    mm = MM
    if FILLED and outer is not None:   # scale so the cookie's largest side is exactly 100 mm
        x0, y0, x1, y1 = outer.buffer(RING / 2, join_style=1).bounds
        mm = 100.0 / max(x1 - x0, y1 - y0)
    head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%g %g %g %g" width="%gmm" height="%gmm">\n'
            % (-margin, -margin, w + 2 * margin, h + 2 * margin, (w + 2 * margin) * mm, (h + 2 * margin) * mm))
    bg = "" if FILLED else '<rect x="%g" y="%g" width="%g" height="%g" fill="white"/>\n' % (-margin, -margin, w + 2 * margin, h + 2 * margin)
    s = head + bg + ('<g fill="none" stroke="black" stroke-linejoin="round" stroke-linecap="round">\n%s</g>\n</svg>\n' % body)
    open("%s/%s.svg" % (OUT, name + ("_inner" if FILLED else "")), "w").write(s)
    if FILLED and outer is not None:   # the cookie: the outline including the outer half of its ring
        open("%s/%s_outer.svg" % (OUT, name), "w").write(head + '<path d="%s" fill="black"/>\n</svg>\n' % poly_d(outer.buffer(RING / 2, join_style=1)))


def path(d, sw=LINE, fill="none"):
    return '<path d="%s" stroke-width="%g" fill="%s"/>\n' % (d, sw, fill)


def line(x1, y1, x2, y2, sw=LINE):
    return '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke-width="%g"/>\n' % (x1, y1, x2, y2, sw)


def rect(x, y, w, h, r=1.2, sw=LINE):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" stroke-width="%g"/>\n' % (x, y, w, h, r, sw)


def dot(x, y, r):
    return '<circle cx="%g" cy="%g" r="%g" fill="black" stroke="none"/>\n' % (x, y, r)


# ---- horse (prancing carousel horse facing right), in a 100 x 90 box ----
HORSE = [  # prancing carousel horse, clockwise from the tail root
    (26, 36), (18, 36), (10, 40), (5, 48), (4, 58), (7, 66), (11, 60), (12, 52), (16, 46), (22, 44),
    (24, 50), (20, 58), (12, 64), (6, 70), (4, 76), (9, 78), (14, 72), (22, 66), (28, 62),
    (32, 64), (34, 74), (36, 84), (43, 85), (41, 76), (41, 66),
    (50, 65), (60, 64),
    (64, 68), (62, 76), (56, 80), (58, 84), (66, 81), (71, 72), (70, 65),
    (74, 62), (82, 64), (86, 70), (84, 76), (90, 76), (93, 68), (88, 58), (80, 54),
    (80, 46), (82, 38), (86, 32), (91, 35), (97, 34), (98, 28), (93, 20), (89, 12), (87, 4), (82, 9),
    (76, 14), (70, 20), (66, 28), (60, 32), (48, 33), (36, 33),
]
SADDLE = [(42, 33.5), (58, 33), (58, 43), (43, 43.5)]
MANE = [(85, 9), (78, 16), (73, 24), (70, 33)]          # inner mane line
EYE = (90, 21)
HORN = [(89, 11), (97, 1), (93, 14)]                   # unicorn horn (tall design)


def horse(x0, y0, w, h, mirror=False, unicorn=False, mane=True):
    def tr(p):
        x = p[0] if not mirror else 100 - p[0]
        return (x0 + x * w / 100, y0 + p[1] * h / 90)
    s = path(catmull([tr(p) for p in HORSE], t=0.45), LINE)
    sx = [tr(p) for p in SADDLE]
    s += path("M " + " L ".join("%.2f %.2f" % p for p in sx) + " Z", LINE)
    if mane:
        s += path(catmull([tr(p) for p in MANE], closed=False), THIN)
    ex, ey = tr(EYE)
    s += dot(ex, ey, 0.75)
    if unicorn:
        s += path("M " + " L ".join("%.2f %.2f" % tr(p) for p in HORN) + " Z", LINE)
    return s, Polygon([tr(p) for p in HORSE]).buffer(0.8)


def pole(x, y1, y2, cut, sw):
    from shapely.geometry import LineString
    g = LineString([(x, y1), (x, y2)]).difference(cut)
    out = ""
    for seg in getattr(g, "geoms", [g]):
        (a, b), (c, d) = seg.coords[0], seg.coords[-1]
        if abs(d - b) > 1.0:
            out += line(a, b, c, d, sw)
    return out


# ======================= square cookie (three horses) =======================
def square():
    W, H = 100, 97
    r, m = 11.5, 10.5
    xs = [m + i * (W - 2 * m) / 4 for i in range(5)]
    ys = [m + i * (H - 2 * m) / 4 for i in range(5)]
    circles = [Point(x, y).buffer(r, 64) for x in xs for y in (ys[0], ys[-1])] + \
              [Point(x, y).buffer(r, 64) for y in ys[1:-1] for x in (xs[0], xs[-1])]
    shape = unary_union(circles + [box(xs[0], ys[0], xs[-1], ys[-1])])
    shape = shape.buffer(1.5, join_style=1).buffer(-1.5, join_style=1)   # round the notches between scallops
    border = path(poly_d(shape), RING)
    b = ""
    cx = 50
    # flag
    b += line(cx, 2.5, cx, 9, THIN)
    b += path("M %g 3 L %g 5.2 L %g 7.4 Z" % (cx, cx + 9, cx), THIN, "black")
    # roof
    b += path("M %g 9 L %g 30 L %g 30 Z" % (cx, cx - 30, cx + 30), LINE)
    b += line(cx, 9, cx - 11, 30, THIN) + line(cx, 9, cx + 11, 30, THIN)
    # canopy band with dotted valance
    b += rect(cx - 34, 30, 68, 7, 1.5)
    for i in range(13):
        b += dot(cx - 31.5 + i * 63 / 12, 39.2, 1.15)
    # horses, then poles clipped where they pass behind a horse
    HW, HH = 27, 21.5
    hs = [horse(cx - 26 - HW / 2, 45, HW, HH), horse(cx - HW / 2 - 1.5, 56, HW, HH), horse(cx + 26 - HW / 2, 41.5, HW, HH)]
    for i in range(3):
        for j in range(i + 1, 3):
            print("square: gap between horse %d and %d: %.2f units" % (i + 1, j + 1, hs[i][1].distance(hs[j][1])))
    print("square: middle horse to base %.2f, right horse to valance dots %.2f" % (78.5 - hs[1][1].bounds[3], hs[2][1].bounds[1] - 40.35))
    cut = unary_union([h[1] for h in hs])
    for px in (cx - 26, cx, cx + 26):
        b += pole(px, 40.5, 78.5, cut, THIN)
    b += "".join(h[0] for h in hs)
    # base platform with dots
    b += rect(cx - 36, 78.5, 72, 7.5, 1.5)
    for i in range(14):
        b += dot(cx - 32.5 + i * 65 / 13, 82.3, 1.1)
    svg(W, H, b, "carousel_cookie_square", outer=shape, border=border)


# ======================= tall cookie (unicorn) =======================
def tall():
    W, H = 60, 100
    cx = W / 2
    # symmetric outline: finial, cone roof, brim, body, base with scalloped skirt
    right = [(cx + 3.5, 2.2), (W - 1.5, 17.5), (W, 19.5), (W, 27), (W - 2.5, 29.5), (W - 2.5, 74),
             (W, 77), (W, 93)]
    scallops = []
    n = 3
    for i in range(n * 8 + 1):          # three scallops along the bottom, right to left
        t = i / (n * 8)
        x = W - t * W
        y = 93 + 4.2 * abs(math.sin(math.pi * n * t))
        scallops.append((x, y))
    left = [(W - x, y) for x, y in reversed(right)]
    pts = right + scallops[1:-1] + left
    shape = Polygon(pts).buffer(1.0, join_style=1).buffer(-1.0, join_style=1)
    shape = unary_union([shape, Point(cx, 2.4).buffer(3.0, 48)])
    shape = shape.buffer(0.8, join_style=1).buffer(-0.8, join_style=1)   # round the notch where the finial meets the roof
    b = path(poly_d(shape), RING)
    # roof: cone with panel lines and a scalloped band under it
    b += line(5, 18, W - 5, 18, LINE)
    b += line(cx, 6.5, cx - 9, 18, THIN) + line(cx, 6.5, cx + 9, 18, THIN)
    wave = [(3.5 + i * (W - 7) / 24, 21 + (1.0 if i % 2 else 0)) for i in range(25)]
    b += path(catmull(wave, closed=False, t=0.6), THIN)
    # gold bar
    b += line(3.5, 24.5, W - 3.5, 24.5, 2.4)
    # unicorn facing left, pole clipped behind it
    hs, cut = horse(3.5, 31, W - 7, 38, mirror=True, unicorn=True)
    b += pole(cx, 25, 76, cut, 2.0) + hs
    # base: top edge, ledge, scalloped trim
    b += path("M 4 77 Q %g 73.5 %g 77" % (cx, W - 4), LINE)
    b += line(4, 82.5, W - 4, 82.5, LINE)
    trim = [(4 + i * (W - 8) / 24, 89.5 + (1.6 if i % 4 in (1, 2) else 0)) for i in range(25)]
    b += path(catmull(trim, closed=False, t=0.5), THIN)
    svg(W, H, b, "carousel_cookie_tall", outer=shape)


square()
tall()

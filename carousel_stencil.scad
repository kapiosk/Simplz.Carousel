// =============================================================================
//  CAROUSEL STENCIL -- the outline of a fairground carousel, side on
// =============================================================================
//  A flat drawing: tent roof with a scalloped edge, a pennant on top, three
//  horses on their poles, and a stepped base (posts = true adds a post at each
//  end). Three ways to have it:
//
//    mode = "stencil"     a plate with the carousel cut out of it: dust cocoa or
//                         icing sugar through it, airbrush, or trace it
//    mode = "outline"     just the line round every edge
//    mode = "silhouette"  the solid shape
//
//  It is 2D, so OpenSCAD exports it straight to SVG or DXF:
//      openscad -o svg/carousel_stencil.svg carousel_stencil.scad
//      openscad -o svg/carousel_outline.svg -D 'mode="outline"' carousel_stencil.scad
//  Set thickness above 0 to get a printable plate instead:
//      openscad -o stl/carousel_stencil.stl -D thickness=0.8 carousel_stencil.scad
//
//  svg/ holds ready exports. Its two outline files are single-line paths, for
//  plotters and cutting machines: the "silhouette" export with its fill set to
//  none, with the horses (carousel_outline.svg) and as the outer shape only
//  (carousel_outline_plain.svg, windows = false).
//
//  The *_1mm and *_2mm .svg / .png files are the same exports drawn with a 1 mm
//  or 2 mm line in place of OpenSCAD's 0.5 mm, made by svg_stroke.py:
//      python svg_stroke.py 1 svg/carousel_outline.svg svg/carousel_outline_plain.svg svg/carousel_stencil.svg
//
//  stl/carousel_stencil_bridged.stl is a printable stencil made from this
//  file's stencil drawing, png/carousel_stencil.png (with a white margin
//  added), by the Simplz SVG Cutter site's MCP (cookies.nuclearrepublic.club),
//  convert_image in stencil mode: sizeCm 10, threshold 230 (so the light grey
//  plate is the design), inverted (cut out only the light carousel inside it),
//  bridges on at 1.8 mm, as wide as this file's ties. A 1 mm plate,
//  111.4 x 120 mm, carousel 83 mm tall, one piece.
//  png/carousel_stencil_bridged_preview.png is the site's preview of it.
//
//  The horse is the one in cake_mockup.scad, read from there.
// =============================================================================

include <cake_mockup.scad>
part = "none";       // the mockup draws nothing here: only its horse is used

/* [Stencil] */
mode = "stencil";    // [stencil, outline, silhouette]
// overall height of the carousel, mm (120 fits the side of a 15 cm tier)
size = 120;
// true: open between the poles, horses showing. false: the outer shape only
windows = true;
// a post at each end, under the roof's corners
posts = false;
// width of the drawn line, in "outline" mode
line_w = 0.8;
// plate border round the carousel, in "stencil" mode
margin = 12;
// width of the ties that hold the plate's loose middle pieces, in "stencil" mode
tie = 1.8;
// 0 = flat drawing for SVG / DXF. Above 0 = plate thickness for printing
thickness = 0;

$fa = 4;
$fs = 0.3;

// ------------------------------------------------------------ the drawing ---
// Drawn in units, 100 wide and 112 tall, then scaled to `size`.
U_W = 100;  U_H = 112;
k = size / U_H;

deck_y  = 8;                 // top of the two base steps
eave_y  = 60;                // underside of the roof's edge band
post_xs = [-44, 44];         // the two corner posts
pole_xs = [-29, 0, 29];      // one pole per horse
ride_ys = [36, 29, 36];      // horses alternately up and down
horse_u = 22;                // horse length in units
hk      = horse_u / horse_l; // the mockup's horse, scaled to that
tie_ys  = [11.5, 50.5];      // heights of the ties: clear of every horse

// the roof's edge: a sagging tent line from eave to peak
function tent(n = 32) = [for (i = [0 : n]) let (x = -50 + 100 * i / n)
                            [x, 66 + 32 * pow(1 - abs(x) / 50, 1.6)]];

module carousel2d() {
    // base: two steps
    translate([-50, 0]) square([100, 4]);
    translate([-46, 4]) square([92, deck_y - 4]);

    // roof: tent, edge band, scallops hanging from it
    polygon(concat(tent(), [[50, eave_y], [-50, eave_y]]));
    for (x = [-45 : 10 : 45]) translate([x, eave_y]) circle(r = 4.6);

    // ball, mast and pennant
    translate([0, 99.5]) circle(r = 2.8);
    translate([-0.7, 99]) square([1.4, U_H - 99]);
    polygon([[0.7, U_H], [11, U_H - 3.5], [0.7, U_H - 7]]);

    if (windows) {
        if (posts)
            for (x = post_xs) translate([x - 1, deck_y]) square([2, eave_y - deck_y + 1]);
        for (i = [0 : len(pole_xs) - 1]) {
            translate([pole_xs[i] - 0.7, deck_y]) square([1.4, eave_y - deck_y + 1]);
            translate([pole_xs[i] - pole_x * hk, ride_ys[i]]) scale(hk) polygon(fit(horse_sk));
        }
    } else {
        translate([post_xs[0] - 1, deck_y]) square([post_xs[1] - post_xs[0] + 2, eave_y - deck_y + 1]);
    }
}

// In a stencil the pieces of plate between the poles would drop out. Ties
// across every pole (and post), at two heights, hold them to each other and to
// the border.
module ties() {
    for (x = concat(posts ? post_xs : [], pole_xs), y = tie_ys)
        translate([x - 2, y]) square([4, tie / k]);
}

module plate() {
    r = 4;
    translate([-U_W / 2 * k - margin, -margin])
        offset(r = r) offset(delta = -r)
            square([U_W * k + 2 * margin, U_H * k + 2 * margin]);
}

module drawing() {
    if (mode == "silhouette")
        scale(k) carousel2d();
    else if (mode == "outline")
        difference() {
            offset(r = line_w / 2) scale(k) carousel2d();
            offset(delta = -line_w / 2) scale(k) carousel2d();
        }
    else
        difference() {
            plate();
            scale(k) difference() {
                carousel2d();
                if (windows) ties();
            }
        }
}

if (thickness > 0) linear_extrude(thickness) drawing();
else drawing();

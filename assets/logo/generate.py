#!/usr/bin/env python3
"""Generate JJ Fisher & Co. wordmark SVGs (Allen & Co. style serif wordmark).

Converts Liberation Serif (Times-metric) type to SVG outline paths so the
logo renders identically everywhere, with no font dependencies.
"""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

FONT_PATH = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"

font = TTFont(FONT_PATH)
glyph_set = font.getGlyphSet()
cmap = font.getBestCmap()
upm = font["head"].unitsPerEm  # 2048 for Liberation Serif
cap_height = 1409  # Liberation Serif cap height in font units


def line_paths(text, tracking_em, word_gap_em=None):
    """Return (list of (path_d, x_offset), total_width) in font units, y-up.

    tracking_em: extra space after each glyph, in em units.
    word_gap_em: if set, overrides the advance of the space character.
    """
    tracking = tracking_em * upm
    paths = []
    x = 0.0
    for i, ch in enumerate(text):
        gname = cmap[ord(ch)]
        glyph = glyph_set[gname]
        if ch == " ":
            adv = (word_gap_em * upm) if word_gap_em else glyph.width
            x += adv + tracking
            continue
        pen = SVGPathPen(glyph_set)
        glyph.draw(pen)
        d = pen.getCommands()
        bp = BoundsPen(glyph_set)
        glyph.draw(bp)
        paths.append((d, x, bp.bounds))
        x += glyph.width + tracking
    # exact ink bounds of the composed line (font units, y-up)
    xmin = min(b[0] + x for _, x, b in paths)
    ymin = min(b[1] for _, _, b in paths)
    xmax = max(b[2] + x for _, x, b in paths)
    ymax = max(b[3] for _, _, b in paths)
    return paths, (xmin, ymin, xmax, ymax)


def svg_line(text, tracking_em, fill, scale_px_cap=64, pad_x=None, pad_y=None,
             bg=None, word_gap_em=None):
    """Build an SVG for a single-line wordmark. Coordinates in px, y-down."""
    s = scale_px_cap / cap_height
    paths, (xmin, ymin, xmax, ymax) = line_paths(text, tracking_em, word_gap_em)
    w = (xmax - xmin) * s
    h = (ymax - ymin) * s
    px = pad_x if pad_x is not None else 0
    py = pad_y if pad_y is not None else 0
    W, H = w + 2 * px, h + 2 * py
    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" '
        f'width="{W:.1f}" height="{H:.1f}" role="img" '
        f'aria-label="{text.replace("&", "&amp;")}">'
    )
    if bg:
        parts.append(f'<rect width="{W:.1f}" height="{H:.1f}" fill="{bg}"/>')
    # y-flip: font is y-up; map ink-top (ymax) to y=py, ink-left (xmin) to x=px
    ox = px - xmin * s
    oy = py + ymax * s
    parts.append(f'<g fill="{fill}" transform="translate({ox:.1f},{oy:.1f}) scale({s:.6f},-{s:.6f})">')
    for d, x, _ in paths:
        parts.append(f'<path transform="translate({x:.1f},0)" d="{d}"/>')
    parts.append("</g></svg>")
    return "\n".join(parts)


def svg_stacked(line1, line2, tracking1, tracking2, fill, bg=None,
                cap1_px=64.0, cap2_px=40.0, gap_px=34.0, pad=0.0,
                rules=False):
    """Two centered stacked lines, optionally flanked by rules on line 2."""
    p1, bb1 = line_paths(line1, tracking1)
    p2, bb2 = line_paths(line2, tracking2)
    s1 = cap1_px / cap_height
    s2 = cap2_px / cap_height
    w1 = (bb1[2] - bb1[0]) * s1
    w2 = (bb2[2] - bb2[0]) * s2
    h1 = (bb1[3] - bb1[1]) * s1
    h2 = (bb2[3] - bb2[1]) * s2
    W = max(w1, w2) + 2 * pad
    H = pad + h1 + gap_px + h2 + pad
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" '
        f'width="{W:.1f}" height="{H:.1f}" role="img" aria-label="{(line1 + " " + line2).replace("&", "&amp;")}">'
    ]
    if bg:
        parts.append(f'<rect width="{W:.1f}" height="{H:.1f}" fill="{bg}"/>')
    x1 = (W - w1) / 2
    ox1 = x1 - bb1[0] * s1
    oy1 = pad + bb1[3] * s1
    parts.append(f'<g fill="{fill}" transform="translate({ox1:.1f},{oy1:.1f}) scale({s1:.6f},-{s1:.6f})">')
    for d, x, _ in p1:
        parts.append(f'<path transform="translate({x:.1f},0)" d="{d}"/>')
    parts.append("</g>")
    x2 = (W - w2) / 2
    ox2 = x2 - bb2[0] * s2
    oy2 = pad + h1 + gap_px + bb2[3] * s2
    parts.append(f'<g fill="{fill}" transform="translate({ox2:.1f},{oy2:.1f}) scale({s2:.6f},-{s2:.6f})">')
    for d, x, _ in p2:
        parts.append(f'<path transform="translate({x:.1f},0)" d="{d}"/>')
    parts.append("</g>")
    if rules:
        ry = oy2 - h2 * 0.42
        rule_len = (w1 - w2) / 2 - 18
        if rule_len > 8:
            parts.append(f'<rect x="{x1:.1f}" y="{ry:.1f}" width="{rule_len:.1f}" height="1.5" fill="{fill}"/>')
            parts.append(f'<rect x="{(x1 + w1 - rule_len):.1f}" y="{ry:.1f}" width="{rule_len:.1f}" height="1.5" fill="{fill}"/>')
    parts.append("</svg>")
    return "\n".join(parts)


def svg_mark(text, tracking_em, fill, bg, size=100.0, cap_frac=0.52,
             border=None, border_frac=0.06):
    """Centered monogram in a square (favicon mark). cap_frac = cap height / size."""
    paths, (xmin, ymin, xmax, ymax) = line_paths(text, tracking_em)
    s = (size * cap_frac) / cap_height
    w = (xmax - xmin) * s
    h = (ymax - ymin) * s
    label = text.replace("&", "&amp;")
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size:.0f} {size:.0f}" '
        f'width="{size:.0f}" height="{size:.0f}" role="img" aria-label="{label}">'
    ]
    if bg:
        parts.append(f'<rect width="{size:.0f}" height="{size:.0f}" fill="{bg}"/>')
    if border:
        b = size * border_frac
        bw = size * 0.025
        parts.append(
            f'<rect x="{b:.1f}" y="{b:.1f}" width="{size - 2 * b:.1f}" '
            f'height="{size - 2 * b:.1f}" fill="none" stroke="{border}" '
            f'stroke-width="{bw:.1f}"/>'
        )
    ox = (size - w) / 2 - xmin * s
    oy = (size - h) / 2 + ymax * s
    parts.append(f'<g fill="{fill}" transform="translate({ox:.2f},{oy:.2f}) scale({s:.6f},-{s:.6f})">')
    for d, x, _ in paths:
        parts.append(f'<path transform="translate({x:.1f},0)" d="{d}"/>')
    parts.append("</g></svg>")
    return "\n".join(parts)


TEXT = "JJ FISHER & CO."
TRACK = 0.16  # em — generous letterspacing, Allen & Co. style


def build_variants():
    return {
    # primary: black on transparent
    "jjf-logo.svg": svg_line(TEXT, TRACK, "#000000", pad_x=4, pad_y=4),
    # reversed: white on transparent (for dark backgrounds)
    "jjf-logo-reversed.svg": svg_line(TEXT, TRACK, "#ffffff", pad_x=4, pad_y=4),
    # framed: black type on white with padding (social/avatar-safe block)
    "jjf-logo-block.svg": svg_line(TEXT, TRACK, "#000000", bg="#ffffff",
                                   pad_x=48, pad_y=44),
    # inverse block: white type on black
    "jjf-logo-block-inverse.svg": svg_line(TEXT, TRACK, "#ffffff", bg="#000000",
                                           pad_x=48, pad_y=44),
    # stacked: JJ FISHER over & CO.
    "jjf-logo-stacked.svg": svg_stacked("JJ FISHER", "& CO.", 0.18, 0.24,
                                        "#000000", pad=6),
    "jjf-logo-stacked-inverse.svg": svg_stacked("JJ FISHER", "& CO.", 0.18, 0.24,
                                                "#ffffff", bg="#000000", pad=56),
    # favicon mark: JJF monogram, white on black (primary), plus alternates
    "favicon/favicon.svg": svg_mark("JJF", 0.06, "#ffffff", "#000000", cap_frac=0.42),
    "favicon/mark-jjf-framed.svg": svg_mark("JJF", 0.06, "#000000", "#ffffff",
                                            cap_frac=0.42, border="#000000"),
    "favicon/mark-jf-inverse.svg": svg_mark("JF", 0.08, "#ffffff", "#000000",
                                            cap_frac=0.52),
    "favicon/mark-jf-framed.svg": svg_mark("JF", 0.08, "#000000", "#ffffff",
                                           cap_frac=0.52, border="#000000"),
    }


if __name__ == "__main__":
    import os, sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, svg in build_variants().items():
        path = os.path.join(out, name)
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            f.write(svg + "\n")
        print("wrote", path)

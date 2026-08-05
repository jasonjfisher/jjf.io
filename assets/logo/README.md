# JJ Fisher & Co. — Logo

A simple black-and-white serif wordmark in the tradition of classic merchant-bank
marks (à la Allen & Company): Times-style capitals, generous letterspacing, no
ornament.

- Typeface: Liberation Serif (metrically compatible with Times New Roman),
  converted to outlines — the SVGs have **no font dependencies** and render
  identically everywhere.
- Colors: pure black `#000000` and pure white `#ffffff` only.

## Files

| File | Use |
| --- | --- |
| `jjf-logo.svg` | Primary one-line wordmark, black on transparent (light backgrounds) |
| `jjf-logo-reversed.svg` | White on transparent (dark backgrounds) |
| `jjf-logo-block.svg` | Black on a white block with padding (headers, print) |
| `jjf-logo-block-inverse.svg` | White on a black block (footers, covers) |
| `jjf-logo-stacked.svg` | Two-line stacked lockup, black (square-ish placements) |
| `jjf-logo-stacked-inverse.svg` | Stacked lockup, white on black (avatars, social) |
| `png/` | High-resolution PNG exports of each variant (4×) |

## Usage notes

- The one-line wordmark is the primary mark; use the stacked lockup where
  horizontal space is tight or a squarer footprint is needed.
- Keep clear space around the mark of at least the cap height of the letters.
- Don't recolor, condense the letterspacing, or add effects — the restraint is
  the identity.

## Regenerating

```sh
pip install fonttools cairosvg
python3 generate.py .        # rebuild the SVGs
```

`generate.py` converts the type to outline paths and writes each variant; PNGs
are exported from the SVGs with cairosvg.

# Photos: the failure and the passing build

Every photo here is of the actual failure on the actual hardware, not a mock-up.
Background: [README.md](../README.md) and [root-cause.md](root-cause.md).

## The wrong driver, in different rotations

| | |
|---|---|
| ![A white fill with a maroon strip surviving down the left side, and the wipe-test caption printed twice, once upside down](img/wipe-fail-stale-strip.jpg) | ![A white fill with the previous fill colour surviving on the left and a mirrored duplicate of the caption at the bottom](img/wipe-fail-wrapped-text.jpg) |
| Another rotation, same build: now the stale strip is on the **left**, holding the *previous* wipe colour. The caption appears twice — the wrap, printing it a second time. | The wrap again, from a different angle: a second, inverted copy of the caption along the bottom edge. |
| ![Colour bands stop short of the right-hand side, where the previous screen's text is still legible](img/wipe-fail-bands-blocked.jpg) | ![The report page drawn twice, overlapping itself, one copy upside down](img/wrong-wrapped-doubled.jpg) |
| The four-band fill cannot reach the right-hand strip either — the previous screen's text is still readable there. | Wrapping in the diagnosis page: it is drawn over itself, one copy inverted. |

## Every marker passes while the panel is broken

![The diagnosis page on the wrong driver: RIGHT-EDGE OK, LAST-ROW OK and the ruler's 239 label all render correctly while a strip of the panel still shows the previous screen](img/wrong-rot0-residual.jpg)

*Every marker passes. `tft.width()` returns `240`, the ruler's `239` label is
there, `RIGHT-EDGE OK` and `LAST-ROW OK` both read cleanly — and a strip of the
panel is still showing the previous screen. This photo is why the wipe test
exists. (`LAST-ROW OK` is drawn at the bottom of the canvas and appears in the
header here; that is the wrap.)*

## What it looks like when it's right

| | |
|---|---|
| ![A full-screen navy fill covering the entire panel evenly, with no leftover patch anywhere](img/right-wipe-pass.jpg) | ![The diagnosis page at rotation 0, complete: ruler to 239, RIGHT-EDGE OK, LAST-ROW OK at the bottom, BL and BR in the corners](img/right-rot0-full.jpg) |
| `ILI9341_2_DRIVER`, same board, same wiring. The wipe covers the whole panel — this is a pass. | `rotation=0`, `240x320`. The whole page fits, the ruler reaches `239`, `FR7` reads left to right, and `BL` / `BR` are in the bottom corners where they belong. |

![The diagnosis page at rotation 3, 320x240, ruler running to 319, everything inside the panel](img/right-rot3-full.jpg)

*`rotation=3`, `320x240`. Landscape works too, ruler out to `319`, nothing
wrapping.*

**Note the colours in those last two.** The sketch clears to `TFT_BLACK` and
draws `FR7` in green; the panel shows a white background and a purple `FR7`.
That is side effect 1 in [fix.md](fix.md) — **this particular module also needs
`TFT_INVERSION_ON`**. The geometry is fixed and the colours are not, which is the
cleanest illustration of why those are two separate problems. The flag is left
commented out in `platformio.ini` on purpose: enable it if your module shows
this, leave it alone if your colours already look right.

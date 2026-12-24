# What the demo draws

One PlatformIO project, **identical `src/main.cpp`**, two environments. Only the
driver variant differs, so anything you see on the glass is caused by the init
sequence and nothing else.

| Environment | Driver flag | Expected result |
|---|---|---|
| `nodemcu_wrong` | `ILI9341_DRIVER` | ~25% of the panel never updates |
| `nodemcu_right` | `ILI9341_2_DRIVER` | whole panel addressed correctly |

The sketch reports its compiled driver over serial and on screen, so the build
and the physical panel can be compared directly.

## The pages, in order

1. **Wipe test**, in all four rotations — the pass/fail check described in
   [README.md](../README.md#the-one-check-that-matters). Everything below this
   line is diagnosis.
2. **Four-band fill** (red / green / blue / magenta, full width) — an unreachable
   region is obvious without reading anything, and whatever survives from the
   previous screen proves the wipe could not clear it.
3. **Edge frame + corner ticks.**
4. **Column ruler**, labelled every 40 px, with the last addressable column marked
   in red — catches a driver that disagrees with *itself* about the canvas size.
5. **`RIGHT-EDGE OK` and `LAST-ROW OK`** — same purpose. Read them as "the canvas
   is internally consistent", never as "the panel is fine".
6. **`FR7` + `BL` / `BR` corner labels** — mirror detection.

## The wipe test

It fills the entire canvas with a flat colour, several times, alternating white
and navy, in all four rotations.

> If the driver and the panel agree on the geometry, the whole physical panel
> changes colour together, every time. Any patch that keeps showing the previous
> screen is outside the addressable window, and nothing you draw will ever reach
> it.

The driver's own 240×320 canvas stays perfectly self-consistent while the display
is failing like this. Any marker drawn in driver coordinates will report a pass. What is
wrong is not the canvas; it is where the canvas lands on the glass. Only a
full-screen wipe tests that.

Photos of both states: [evidence.md](evidence.md).

## Build configuration

The whole TFT_eSPI configuration lives in `build_flags` with `USER_SETUP_LOADED`,
so the library's own `User_Setup.h` is never edited and a `pio pkg update` cannot
silently revert it.

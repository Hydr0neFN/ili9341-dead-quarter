# The fix, in full

This is the long version of "The fix" in [README.md](../README.md).

## The flag

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

TFT_eSPI includes the clone's register set as a dedicated driver. That is all it
takes.

## Other libraries

| Library | Clone variant |
|---|---|
| **TFT_eSPI** (bodmer) | `ILI9341_2_DRIVER` — this is the path confirmed working here |
| **LovyanGFX** | the `Panel_ILI9341_2` class (but read the MADCTL note below) |
| **Adafruit_ILI9341** | **none — there is no flag.** Migrating to TFT_eSPI or LovyanGFX is part of the fix. |

## What does not fix it

**Initialising at a different rotation.** Because `setRotation()` rewrites
`MADCTL`, it is a natural thing to try, and it *looks* like progress: on a CYD it
got the panel to come up at all when it otherwise would not. But it stops there.
The panel initialises; drawing into it is still broken. Treat a different
rotation as a way to get a first sign of life out of a board, not as a fix — the
register set is still wrong, and only the driver variant addresses that.

## Two side effects you might hit next

Neither means the flag was wrong. They are secondary effects of the same hardware
mismatch.

**1. Colours may be inverted.** Green comes out purple, white backgrounds come out
black or navy. The clone's default inversion state differs from the standard one.
**Only if you actually see this**, add:

```ini
-D TFT_INVERSION_ON=1
```

If your colours are already correct, leave it out — on a panel with standard
polarisers this flag would invert them.

**2. Text may read backwards after `setRotation()`.** This was seen with LovyanGFX. In TFT_eSPI
both drivers share one rotation table ([`ILI9341_Rotation.h`](https://github.com/Bodmer/TFT_eSPI/blob/master/TFT_Drivers/ILI9341_Rotation.h)): the
`_2` init writes `MADCTL` = `0x08`, but `init()` calls `setRotation()` right after and overwrites it,
so the flag alone does not change which way a rotation index reads. If your library or panel does
mirror, try all four indices, `setRotation(0)` through `setRotation(3)`, and use the one where text
reads left to right.

> **A centred, symmetric test pattern cannot detect a mirrored display.**
> Under a mirror, every point of a centred square still lands on the square. The
> test passes. The panel is wrong.

That is why this demo prints an asymmetric label (`FR7`) and marks the
bottom-left (`BL`) and bottom-right (`BR`) corners rather than a tidy centred
colour square. The trap is real: on a CYD, LovyanGFX's `Panel_ILI9341_2` fixed
the dead region but produced a mirrored `setRotation(1)`; the correct rotation
index was never found and that project moved to TFT_eSPI instead.

## The two flags are independent

On the bare module, `ILI9341_2_DRIVER` alone fixed the geometry completely — the
wipe covered the whole panel, the ruler reached `239` at rotation 0 and `319` at
rotation 3 — while the colours stayed inverted: the sketch clears to `TFT_BLACK`
and draws `FR7` green, and the panel showed a white background with a purple
`FR7`. Geometry fixed, colours not: the cleanest illustration of why these are
two separate problems. The inversion flag is left commented out in
`platformio.ini` on purpose — enable it if your module shows this, leave it alone
if your colours already look right.

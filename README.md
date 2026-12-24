**English** · [繁體中文](README.zh-TW.md)

# The Dead Quarter

A quarter of my cheap 2.8" ILI9341 panel would not update. It kept the previous screen there, whatever I drew. The wiring, the panel and its size were all ruled out. The cause was a driver mismatch: the build used the driver for one chip on a panel that carries a different one. One build flag switches to the matching driver. Which chip this module has is not tested. My CYD board had the same problem; its chip is an ST7789.

![A white full-screen fill on the wrong driver: most of the panel is white, but a strip down the right-hand side still shows the whole previous screen](docs/img/wipe-fail-old-page-survives.jpg)

*`ILI9341_DRIVER`, after `fillScreen(TFT_WHITE)`. The strip on the right still holds the previous report page, `FR7` and all.*

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

This repo shows the fault and the fix on one NodeMCU v3, from one source file, built two ways.

## The one check that matters

Fill the whole screen with a flat colour, alternate white and navy a few times, and do it in all four rotations.

> If the driver and the panel agree, the whole glass changes colour together. Any patch that keeps the previous screen is outside the addressable window, and nothing you draw will reach it.

Do not trust anything else. The library's own 240×320 canvas stays self-consistent while the display is failing like this, so markers drawn in its coordinates all pass. Here `RIGHT-EDGE OK`, `LAST-ROW OK` and the ruler's `239` are all present, with stale green and blue beside them:

<img src="docs/img/wrong-rot0-residual.jpg" width="560" alt="The diagnosis page on the wrong driver: every OK marker renders, LAST-ROW OK sits in the header, and a strip on the right still shows old colour bands">

## What is actually wrong

That photo is rotation 0, which should be portrait. It came out sideways. The glass is behaving as 320 wide by 240 tall while the library writes 240 by 320:

![The 240x320 page lands on a 320x240 window: the last 80 columns are never written and rows 240 to 319 wrap over the header](docs/img/stock-driver-layout.png)

So 80 columns are never written (that is the dead quarter), and the last 80 rows wrap around to the top. That is why `LAST-ROW OK` turns up in the header. The strip moves to another edge when you call `setRotation()`, so checking one rotation can fool you.

**What I did not find out** is which register does it. The two init sequences in TFT_eSPI differ in power, VCOM, gamma and frame-rate values and a few commands, and I never put a logic analyser on the bus. The behaviour and the fix are observed. The explanation of why is inference. More: [root cause](docs/root-cause.md).

## Telling it apart from a wiring problem

| | Wrong init sequence | Bad wiring / SPI too fast |
|---|---|---|
| The affected region | straight-edged, **never updates** | no clean boundary |
| Over time | perfectly stable | sparkles, flickers, changes |
| Between rotations | moves to a different edge | unrelated |
| Lowering `SPI_FREQUENCY` | no effect | improves or disappears |

If going from 40 MHz to 27 MHz helps, you have the other problem, and no driver flag will fix it.

## The fix, per library

| Library | What to use |
|---|---|
| **TFT_eSPI** | `ILI9341_2_DRIVER`, the path confirmed here |
| **LovyanGFX** | `Panel_ILI9341_2`, but check for mirroring ([notes](docs/fix.md)) |
| **Adafruit_ILI9341** | no variant to switch to; move to one of the above |

Changing the rotation is not a fix. After changing the driver you may meet one of these, neither of which means the flag was wrong:

- **Inverted colours** (green shows purple, black shows white). My bare module does this, as the photo of the [passing build](docs/evidence.md) shows. Add `-D TFT_INVERSION_ON=1` only if you see it.
- **Mirrored text.** It bit me on an ESP32-2432S028 (the "Cheap Yellow Display") with LovyanGFX: the dead region was gone, but `setRotation(1)` came out mirrored. That project moved to TFT_eSPI. Test with text, since a centred square looks the same mirrored.

## Run both builds

```sh
pio run -e nodemcu_wrong -t upload && pio device monitor   # a quarter stays stale
pio run -e nodemcu_right -t upload && pio device monitor   # whole panel
```

The sketch loops through the wipe test, a four-colour band fill and a diagnosis page per rotation, about half a minute a round ([page by page](docs/demo.md)). All TFT_eSPI settings are in `platformio.ini`, so you never edit the library's `User_Setup.h`.

Wiring table and the ESP32 port (same flags, different pins): [hardware](docs/hardware.md). More photos of both builds: [evidence](docs/evidence.md). [`docs/AI_CONTEXT.md`](docs/AI_CONTEXT.md) is the same knowledge written for an LLM.

## Open

- The register-level cause.
- The mirrored `setRotation(1)` under LovyanGFX was never resolved.
- Touch is not part of this demo.

Seen on two boards: a bare 2.8" module on a NodeMCU v3, and an ESP32-2432S028. MIT, see [LICENSE](LICENSE).

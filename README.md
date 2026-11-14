**English** · [繁體中文](README.zh-TW.md)

# The Dead Quarter

**A quarter of your cheap 2.8" ILI9341 panel never updates — and the one build
flag that fixes it.**

A minimal PlatformIO project for the NodeMCU v3 (ESP8266) that shows the failure
and its fix **on one board, with one source file, in two builds**. The demo proves
it in two minutes; if you came from a search, skip to
[the explanation](#what-is-actually-wrong).

![A full-screen white fill on the wrong driver: most of the panel is white, but a strip down the right-hand side still shows the entire previous screen and never updates](docs/img/wipe-fail-old-page-survives.jpg)

*`ILI9341_DRIVER` on a clone panel, mid-way through a `fillScreen(TFT_WHITE)`.
The right-hand strip still shows the **entire previous screen** — header text,
`FR7`, everything. `fillScreen()` cannot reach it, and no amount of drawing will.*

---

## At a glance

| | |
|---|---|
| Problem | On a cheap ILI9341-clone panel, **roughly a quarter** of the glass never updates and content near the end of the canvas wraps to the top. |
| What I built | Two PlatformIO environments over one `src/main.cpp`, on one board; only the driver flag differs. |
| Result | `ILI9341_DRIVER`: ~25% of the panel never updates. `ILI9341_2_DRIVER`: the whole panel is addressed correctly. |
| Stack | NodeMCU v3 (ESP8266), PlatformIO, TFT_eSPI, bare 2.8" 240×320 SPI TFT module. |

---

## How it works

```
   library writes a 240 x 320 canvas
              |
              v
   panel accepts it into a region of a different shape
              |
              +---------------------------+
              |                           |
              v                           v
   along one axis the canvas       along the other it runs
   is SHORTER than the panel       PAST the end of the panel
              |                           |
              v                           v
   ~25% of the glass is never      the overflow wraps around
   written -> keeps showing        -> bottom-of-canvas content
   the previous screen             appears at the top
```

The library keeps writing a 240-wide, 320-tall canvas; the panel accepts those
writes into a differently-shaped region. `240 / 320 = 75%`, which is where the
missing quarter comes from, and it is the same proportion reported on the CYD.
Register detail and mechanism: [docs/root-cause.md](docs/root-cause.md).

---

## The symptom

After `tft.init()`, most of the panel draws correctly, but **roughly a quarter of
it never updates**. It keeps showing whatever was on screen before — old text
under new graphics, old colour bands beside new text.

It is not a wiring fault, not a bad panel, not SPI running too fast, and not a
buffer-size problem in your sketch. It is the wrong controller init sequence.

**Content wraps around.** Anything drawn near the end of the canvas turns up near
the *start* of the panel. In the photo above, `LAST-ROW OK` and the `BL` / `BR`
corner labels are drawn at the bottom of a 320-pixel-tall canvas, and they appear
in the header area instead.

**The dead strip moves between rotations.** `setRotation()` rewrites `MADCTL`,
which changes the scan direction, so the unreachable region jumps to a different
physical edge. It is *not* fixed to one side of the board — if you check only one
rotation you can easily conclude the panel is fine.

Photos of the strip on each edge: [docs/evidence.md](docs/evidence.md).

---

## The one check that matters

The demo opens with a **wipe test**: it fills the entire canvas with a flat
colour, several times, alternating white and navy, in all four rotations.

> If the driver and the panel agree on the geometry, the whole physical panel
> changes colour together, every time. Any patch that keeps showing the previous
> screen is outside the addressable window, and nothing you draw will ever reach
> it.

**Everything else on screen is diagnosis, not a verdict.** This is worth being
blunt about, because it is the trap this demo was rebuilt to avoid: the driver's
own 240×320 canvas stays perfectly self-consistent while the panel is broken. Any
marker drawn in driver coordinates will report a pass. What is wrong is not the
canvas; it is where the canvas lands on the glass. Only a full-screen wipe tests
that. See [docs/evidence.md](docs/evidence.md) for a photo where every marker
passes and a strip is still stale.

---

## What is actually wrong

Cheap 2.8" 240×320 modules — including the all-in-one boards built around this
same panel, such as the **ESP32-2432S028**, known in the hobby community as the
"CYD" (*Cheap Yellow Display*) — almost never carry a genuine Ilitek ILI9341
controller. They carry a clone.

The clone understands the same *commands*. Send it `0x2A` and it knows you mean
"set the column address window". That is why the display isn't simply dead: a lot
of it works. What the clone does **not** share is the startup sequence. It needs
different internal power settings (registers `PWCTR1` and `PWCTR2`), different
liquid-crystal voltage levels (VCOM, via `VMCTR1` and `VMCTR2`), different
colour-curve corrections (the gamma tables), and a different default for
`MADCTL` — the register that defines orientation and memory scan direction.

After a stock ILI9341 init, the clone does not lay its memory out the way the
driver assumes, and the two consequences are exactly what the photos show: along
one axis the canvas is shorter than the panel, so roughly a quarter of the glass
is never written; along the other it runs past the end, so the overflow wraps.

> **Scope note.** The register-level cause was not traced — no logic analyser was
> put on the bus. What is confirmed is the behaviour above, on two different
> boards, and that switching the driver variant fixes it. The geometry
> explanation is the reading that accounts for all of the observations; treat the
> mechanism as inference and the symptoms and the fix as fact.

Why the dead region shows old content rather than black, and why the
microcontroller cannot detect any of this: [docs/root-cause.md](docs/root-cause.md).

---

## Telling it apart from a wiring problem

Both can produce a mess on screen, and the fixes have nothing in common. Check
this *before* you start re-seating jumper wires.

| | Wrong init sequence | Bad wiring / SPI too fast |
|---|---|---|
| The affected region | a clean, straight-edged area that **never updates** | no clean boundary |
| Behaviour over time | perfectly stable | sparkles, flickers, changes |
| Between rotations | the region moves to a different edge | unrelated to rotation |
| Effect of lowering `SPI_FREQUENCY` | none at all | improves or disappears |

A stable, hard-edged region that refuses to update is the signature of this bug.
If dropping the SPI clock from 40 MHz to 27 MHz helps, you have the *other*
problem — signal integrity on long jumper wires, and no driver flag will fix it.

---

## The fix

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

TFT_eSPI includes the clone's register set as a dedicated driver.

| Library | Clone variant |
|---|---|
| **TFT_eSPI** (bodmer) | `ILI9341_2_DRIVER` — this is the path confirmed working here |
| **LovyanGFX** | the `Panel_ILI9341_2` class (but read the MADCTL note in [docs/fix.md](docs/fix.md)) |
| **Adafruit_ILI9341** | **none — there is no flag.** Migrating to TFT_eSPI or LovyanGFX is part of the fix. |

A different rotation does not fix it. After the driver change, two side effects
may show up next. Neither means the flag was wrong; they are secondary effects of
the same hardware mismatch.

**1. Colours may be inverted.** Green comes out purple, white backgrounds come
out black or navy. **Only if you actually see this**, add:

```ini
-D TFT_INVERSION_ON=1
```

If your colours are already correct, leave it out — on a panel with standard
polarisers this flag would invert them.

**2. Text may read backwards after `setRotation()`.** The `_2` variant
initialises `MADCTL` (command `0x36`) with byte `0x08` instead of the `0x48` the
standard driver uses, so a given rotation index can come out mirrored. Try all
four indices, `setRotation(0)` through `setRotation(3)`, and use the one where
text reads left to right. A centred, symmetric test pattern cannot detect a
mirrored display; the full text, including the mirror case that hit the CYD, is
in [docs/fix.md](docs/fix.md).

---

## Build / run

Two environments, **identical `src/main.cpp`**. Only the driver variant differs.

| Environment | Driver flag | Expected result |
|---|---|---|
| `nodemcu_wrong` | `ILI9341_DRIVER` | ~25% of the panel never updates |
| `nodemcu_right` | `ILI9341_2_DRIVER` | whole panel addressed correctly |

```sh
pio run -e nodemcu_wrong -t upload && pio device monitor
pio run -e nodemcu_right -t upload && pio device monitor
```

### What the demo draws

A wipe test in all four rotations, a four-band fill, then a diagnosis page (edge
frame, column ruler, `RIGHT-EDGE OK` / `LAST-ROW OK`, `FR7` and corner labels) per
rotation. Item by item, with the passing build: [docs/demo.md](docs/demo.md).

---

## Wiring and porting

`MOSI`, `SCK` and `MISO` are the ESP8266's fixed HSPI pins; `CS`, `DC` and `RST`
are free choices picked so none fights the boot strapping. The module pin table,
the touch note and the ESP32/CYD port (same flags, different pin map; 55 MHz only
on PCB traces): [docs/hardware.md](docs/hardware.md).

---

## Repo layout

| Path | What it is |
|---|---|
| `src/main.cpp` | The sketch; identical in both environments. |
| `platformio.ini` | The two environments and the whole TFT_eSPI `build_flags`. |
| `docs/` | `AI_CONTEXT.md`, the deep-dive docs linked above, and `img/` photos. |
| `LICENSE` | MIT. This README pair is `README.md` and `README.zh-TW.md`. |

---

## Limits and open items

- **The register-level cause is open.** No logic analyser was put on the bus; the
  geometry explanation is inference (see the scope note above).
- **One mirror case was never resolved.** On a CYD, LovyanGFX's `Panel_ILI9341_2`
  fixed the dead region but produced a mirrored `setRotation(1)`; the correct
  rotation index was never found and that project moved to TFT_eSPI instead.
- **Touch is out of scope here.** The touch header is left unconnected; touch is
  a separate XPT2046 controller and adds nothing to whether the panel initialises.
- Everything stated here was observed on physical hardware: the bare module on a
  NodeMCU v3, and previously an ESP32-2432S028. Where something is inference
  rather than observation, it says so.
- [`docs/AI_CONTEXT.md`](docs/AI_CONTEXT.md) is the same knowledge written for an
  LLM, including a diagnosis priority order. Photos in [`docs/img/`](docs/img/)
  are of the actual failure on the actual hardware, not mock-ups.

## License

MIT — see [LICENSE](LICENSE).

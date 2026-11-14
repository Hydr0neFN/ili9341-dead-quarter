# The root cause, in full

This is the long version of "What is actually wrong" in [README.md](../README.md).

The symptom: after `tft.init()`, most of the panel draws correctly, but a quarter
of it never updates — no matter what the program draws.

## The controller isn't really an ILI9341

Cheap 2.8" 240×320 modules — including the all-in-one boards built around this
same panel, such as the **ESP32-2432S028**, known in the hobby community as the
"CYD" (*Cheap Yellow Display*) — almost never carry a genuine Ilitek ILI9341
controller. They carry a clone.

The clone understands the same *commands*. Send it `0x2A` and it knows you mean
"set the column address window". That is why the display isn't simply dead: a lot
of it works.

What the clone does **not** share is the startup sequence. It needs different
internal power settings (registers `PWCTR1` and `PWCTR2`), different
liquid-crystal voltage levels (VCOM, via `VMCTR1` and `VMCTR2`), different
colour-curve corrections (the gamma tables), and a different default for
`MADCTL` — the register that defines orientation and memory scan direction.

## The driver and the panel disagree about the geometry

After a stock ILI9341 init, the clone does not lay its memory out the way the
driver assumes. The library keeps writing a 240-wide, 320-tall canvas; the panel
accepts those writes into a differently-shaped region. Two consequences follow,
and they are exactly what the photos show:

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

`240 / 320 = 75%`, which is where the missing quarter comes from, and it is the
same proportion reported on the CYD.

> **Scope note.** The register-level cause was not traced — no logic analyser was
> put on the bus. What is confirmed is the behaviour above, on two different
> boards, and that switching the driver variant fixes it. The geometry
> explanation is the reading that accounts for all of the observations; treat the
> mechanism as inference and the symptoms and the fix as fact.

## Why the unreachable region shows old content, not black

GRAM (Graphics RAM) is the video memory inside the display controller itself, not
in the microcontroller. It is never cleared unless something writes to it, so a
region your sketch cannot reach simply keeps displaying whatever was last written
there — or, right after power-on, undefined noise.

That is the whole reason this bug is so confusing: it doesn't look like an error.
It looks like the display is showing a *different program's* output, or like the
panel is physically damaged, or like a data line has a bad solder joint. It is
none of those.

## Why the microcontroller can't just detect it

It cannot ask the panel. ILI9341-class displays do not reliably report their
identifier over SPI: some clones return nothing, some return random values, some
return a genuine ILI9341 ID despite having incompatible internals.

So every graphics library on every platform picks its register set from a
compile-time `#define` and simply trusts it. The firmware genuinely believes it is
addressing the whole panel, and every self-check it can perform agrees with it.

**You are the detector.** There is no software check the MCU can run on its own;
the fault can only be seen by looking at the physical screen.

## Where this is visible

The photos of the failure, and the build that passes, are in
[evidence.md](evidence.md). The discriminator against a wiring problem is in
[README.md](../README.md#telling-it-apart-from-a-wiring-problem).

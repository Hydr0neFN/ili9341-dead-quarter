# Wiring and porting

The pin tables and the ESP32 notes referenced from [README.md](../README.md).

## Wiring — NodeMCU v3 → module

`MOSI`, `SCK` and `MISO` are the ESP8266's fixed HSPI pins and cannot be moved.
`CS`, `DC` and `RST` are free choices; these three were picked because none of
them fights the ESP8266's boot strapping.

| Module pin | NodeMCU | GPIO | Note |
|---|---|---|---|
| `VCC` | `3V3` | — | 3.3 V only. Do **not** feed 5 V unless the module has a regulator *and* level shifters. |
| `GND` | `GND` | — | |
| `CS` | `D1` | 5 | |
| `RESET` | `D4` | 2 | GPIO2 has an onboard pull-up, so it idles HIGH through boot. |
| `DC` / `RS` | `D2` | 4 | |
| `SDI` / `MOSI` | `D7` | 13 | HSPI, fixed |
| `SCK` | `D5` | 14 | HSPI, fixed |
| `LED` | `3V3` | — | The series resistor is usually already on the module. Wire to a GPIO instead if you want PWM dimming. |
| `SDO` / `MISO` | `D6` | 12 | HSPI, fixed. Optional — only needed for register readback. |

The touch header (`T_CLK` / `T_CS` / `T_DIN` / `T_DO` / `T_IRQ`) is left
unconnected. This demo is display-only on purpose: touch is a separate XPT2046
controller and adds nothing to the question of whether the panel initialises.

If you see sparkle or intermittent noise, drop `SPI_FREQUENCY` from `40000000` to
`27000000`. That is signal integrity on long jumper wires — a different problem
from the one above, and it moves and flickers where an unreachable region does
not.

## Carrying this to an ESP32

Only the pin map changes. `ILI9341_2_DRIVER` and `TFT_INVERSION_ON` are
properties of *the panel*, not of the microcontroller, so they carry over
untouched.

Two practical differences:

- SPI pins can be mapped to almost any GPIO on an ESP32, unlike the ESP8266 which
  relies on its dedicated hardware SPI pins (the HSPI bus: `MOSI` on GPIO13 /
  silkscreen D7, `SCK` on GPIO14 / D5, `MISO` on GPIO12 / D6).
- You can raise `SPI_FREQUENCY`, but only over short electrical paths. A CYD
  handles 55 MHz because its connections are traces on the PCB; jumper-wire
  setups should stay between 27 and 40 MHz regardless of the MCU's rated speed.

### Known-good CYD configuration (ESP32-2432S028)

That board *is* this panel soldered to an ESP32, so everything above applies to it
unchanged.

```ini
-D USER_SETUP_LOADED=1
-D USE_HSPI_PORT
-D ILI9341_2_DRIVER=1
-D TFT_INVERSION_ON=1
-D TFT_MISO=12 -D TFT_MOSI=13 -D TFT_SCLK=14
-D TFT_CS=15   -D TFT_DC=2    -D TFT_RST=-1
-D TFT_BL=21   -D TFT_BACKLIGHT_ON=HIGH
-D SPI_FREQUENCY=55000000
-D SPI_READ_FREQUENCY=20000000
-D SPI_TOUCH_FREQUENCY=2500000
```

- `tft.setRotation(1)` — confirmed unmirrored, and matches the touch mapping.
- Touch is XPT2046 on a **separate VSPI bus**: `CLK=25 MOSI=32 MISO=39 CS=33
  IRQ=36`, `touchscreen.setRotation(1)`, raw ADC calibration x 200–3700,
  y 240–3800.
- `LGFX_AUTODETECT` does **not** cover this board (the panel ID is unreadable) —
  manual configuration only.
- The board has **no PSRAM** and **no TE (tearing-effect) pin**.

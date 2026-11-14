# 接線與移植

[README.zh-TW.md](../README.zh-TW.md) 連過來的腳位表和 ESP32 說明。

## 接線 —— NodeMCU v3 → 模組

`MOSI`、`SCK`、`MISO` 是 ESP8266 固定的 HSPI 腳位，不能改。`CS`、`DC`、`RST` 可以自由
選；這三個是刻意挑的，都不會和 ESP8266 的開機腳位設定衝突。

| 模組腳位 | NodeMCU | GPIO | 說明 |
|---|---|---|---|
| `VCC` | `3V3` | — | **只能 3.3 V**。除非模組同時有穩壓器**和**電平轉換，否則不要接 5 V。 |
| `GND` | `GND` | — | |
| `CS` | `D1` | 5 | |
| `RESET` | `D4` | 2 | GPIO2 有 onboard pull-up，開機期間維持高電位。 |
| `DC` / `RS` | `D2` | 4 | |
| `SDI` / `MOSI` | `D7` | 13 | HSPI，固定 |
| `SCK` | `D5` | 14 | HSPI，固定 |
| `LED` | `3V3` | — | 限流電阻通常已在模組上。想做 PWM 調光就改接 GPIO。 |
| `SDO` / `MISO` | `D6` | 12 | HSPI，固定。可不接 —— 只有回讀暫存器才需要。 |

觸控排針（`T_CLK` / `T_CS` / `T_DIN` / `T_DO` / `T_IRQ`）刻意不接。這個 demo 只做顯示：
觸控是獨立的 XPT2046 控制器，對「面板有沒有正確初始化」這個問題毫無幫助。

如果你看到閃爍或間歇性雜訊，把 `SPI_FREQUENCY` 從 `40000000` 降到 `27000000`。那是長
杜邦線的訊號完整性問題 —— 和上面講的是不同的病：它會動、會閃，而碰不到的區域不會。

## 移植到 ESP32

只有腳位對照表要改。`ILI9341_2_DRIVER` 和 `TFT_INVERSION_ON` 是**面板**的屬性，不是
微控制器的屬性，所以原封不動帶過去。

兩個實務差異：

- ESP32 上 SPI 腳位幾乎可以映射到任何 GPIO，不像 ESP8266 得靠專用的硬體 SPI 腳位
  （HSPI bus：`MOSI` 在 GPIO13／絲印 D7，`SCK` 在 GPIO14／D5，`MISO` 在 GPIO12／D6）。
- 你可以把 `SPI_FREQUENCY` 拉高，但僅限於電氣路徑很短的情況。CYD 能跑 55 MHz 是因為
  它的連接是 PCB 上的走線；用杜邦線的話，不管 MCU 標稱能跑多快，都留在 27 到 40 MHz
  之間。

### 已驗證的 CYD 設定（ESP32-2432S028）

那塊板**就是**這片面板焊在 ESP32 上，所以以上全部原樣適用。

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

- `tft.setRotation(1)` —— 已確認非鏡像，且與觸控映射一致。
- 觸控是 XPT2046，在**獨立的 VSPI bus** 上：`CLK=25 MOSI=32 MISO=39 CS=33 IRQ=36`，
  `touchscreen.setRotation(1)`，原始 ADC 校正 x 200–3700，y 240–3800。
- `LGFX_AUTODETECT` **不**支援這塊板（panel ID 讀不到）—— 只能手動設定。
- 這塊板**沒有 PSRAM**，也**沒有 TE（tearing-effect）腳位**。

[English](README.md) · **繁體中文**

# 死掉的那一角

我手上便宜的 2.8" ILI9341 面板有四分之一的畫面就是不會更新，不管畫什麼，那一塊都停在上一個畫面。接線、面板、尺寸都查過，沒問題。問題出在 driver 跟晶片對不上：編譯時選的是某顆晶片的 driver，面板上裝的卻是另一顆。改一個 build flag 換成對的 driver 就好。至於這片模組上到底是哪顆晶片，我沒有實測過。我的 CYD 板子遇過同樣的問題，它的晶片是 ST7789。

![錯誤 driver 上的全螢幕白色填滿：大部分面板變白，右側一條仍完整顯示上一個畫面](docs/img/wipe-fail-old-page-survives.jpg)

*`ILI9341_DRIVER` 執行完 `fillScreen(TFT_WHITE)`。右側那一條還留著上一頁的診斷畫面，`FR7` 也在。*

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

這個 repo 用一片 NodeMCU v3、一份原始碼、兩種 build，把故障和修法都重現出來。

## 唯一算數的檢查

用純色填滿整個畫面，白色和深藍交替幾次，四個 rotation 各做一遍。

> driver 和面板認知一致的話，整片面板會一起換色。還停在上一個畫面的區塊就是在可定址範圍之外，畫什麼都到不了。

其他檢查方式都不能信。畫面出這個問題的時候，單看函式庫自己那塊 240×320 畫布，座標完全沒問題，所以照它的座標畫的標記每個都會「過關」。下面這張照片裡 `RIGHT-EDGE OK`、`LAST-ROW OK` 和尺規上的 `239` 都在，旁邊卻留著沒清掉的綠色和藍色：

<img src="docs/img/wrong-rot0-residual.jpg" width="560" alt="錯誤 driver 的診斷頁：所有 OK 標記都顯示，LAST-ROW OK 跑到標題區，右側一條還留著舊色帶">

## 到底哪裡壞了

這張照片是 rotation 0，本來應該是直向，出來卻是橫的。這時面板表現得像是 320 寬、240 高，函式庫寫的卻是 240 寬、320 高：

![240x320 的頁面落在 320x240 的視窗上：最後 80 欄永遠寫不到，第 240 到 319 列繞回標題區](docs/img/stock-driver-layout.png)

所以有 80 欄從來沒被寫入（就是死掉的那四分之一），最後 80 列則繞回頂端，`LAST-ROW OK` 才會出現在標題區。呼叫 `setRotation()` 後，壞掉那條會換到另一邊，只看一個 rotation 很容易被騙。

**到底是哪個暫存器造成的，沒查出來。** TFT_eSPI 的兩套初始化序列在電源、VCOM、gamma、更新率的數值和少數幾個指令上不同，我沒有接邏輯分析儀。現象和修法都在實機上確認過，成因是推論。詳見[成因](docs/root-cause.zh-TW.md)。

## 怎麼跟接線問題區分

| | 初始化序列錯誤 | 接線不良 / SPI 太快 |
|---|---|---|
| 受影響的區域 | 邊緣筆直，**永遠不更新** | 沒有清楚的界線 |
| 隨時間 | 完全穩定 | 閃爍、跳動、會變 |
| 換 rotation | 跳到另一個邊 | 沒有關係 |
| 降低 `SPI_FREQUENCY` | 沒差 | 改善或消失 |

從 40 MHz 降到 27 MHz 有改善的話，你遇到的是另一個問題，改 driver flag 沒用。

## 各函式庫的修法

| 函式庫 | 用什麼 |
|---|---|
| **TFT_eSPI** | `ILI9341_2_DRIVER`，本專案實測過的做法 |
| **LovyanGFX** | `Panel_ILI9341_2`，但要檢查有沒有鏡像（[說明](docs/fix.zh-TW.md)） |
| **Adafruit_ILI9341** | 沒有可以切換的版本，改用上面兩者之一 |

換 rotation 修不好。改完 driver 之後可能遇到下面兩件事，都不代表 flag 下錯了：

- **顏色反相**（綠變紫、黑變白）。我這片裸模組就是，看[通過版本的照片](docs/evidence.zh-TW.md)。有看到才加 `-D TFT_INVERSION_ON=1`。
- **文字鏡像。** 我在 ESP32-2432S028（俗稱 CYD，Cheap Yellow Display）上用 LovyanGFX 踩過：壞掉的區域好了，`setRotation(1)` 卻是鏡像的，那個專案後來改用 TFT_eSPI。要用文字測，置中的方塊鏡像了看起來一樣。

## 兩種 build 都跑跑看

```sh
pio run -e nodemcu_wrong -t upload && pio device monitor   # 四分之一停在舊畫面
pio run -e nodemcu_right -t upload && pio device monitor   # 整片正常
```

程式會輪流跑 wipe test、四色橫帶和每個 rotation 的診斷頁，一輪大約半分鐘（[逐頁說明](docs/demo.zh-TW.md)）。TFT_eSPI 的設定全寫在 `platformio.ini`，不用改函式庫的 `User_Setup.h`。

接線表和移植到 ESP32（flag 一樣，腳位不同）：[硬體](docs/hardware.zh-TW.md)。兩種 build 的更多照片：[照片](docs/evidence.zh-TW.md)。[`docs/AI_CONTEXT.md`](docs/AI_CONTEXT.md) 是寫給 LLM 讀的版本。

## 還沒解決

- 暫存器層級的成因。
- LovyanGFX 底下鏡像的 `setRotation(1)` 一直沒解掉。
- 這個 demo 不含觸控。

在兩塊板子上看過：裸 2.8" 模組接 NodeMCU v3，以及 ESP32-2432S028。MIT 授權，見 [LICENSE](LICENSE)。

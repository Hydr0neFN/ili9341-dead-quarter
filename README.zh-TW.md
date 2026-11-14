[English](README.md) · **繁體中文**

# 死掉的那一角

**便宜的 2.8" ILI9341 面板有四分之一永遠不會更新 —— 以及修好它的那一個 build
flag。**

一個給 NodeMCU v3（ESP8266）的極簡 PlatformIO 專案，用**同一塊板、同一份原始碼、
兩個 build**，把這個故障和它的修法直接演示出來。兩分鐘就能自己驗一次；如果你是
搜尋進來的，直接看[下面的解釋](#到底哪裡壞了)。

![錯誤 driver 上的全螢幕白色填滿：大部分面板變白，但右側一條仍完整顯示著上一頁畫面，而且永遠不更新](docs/img/wipe-fail-old-page-survives.jpg)

*Clone 面板配 `ILI9341_DRIVER`，`fillScreen(TFT_WHITE)` 執行到一半。右側那一條還完整
顯示著**上一整頁畫面** —— 標題文字、`FR7`，全部都在。`fillScreen()` 到不了那裡，你畫什麼都到不了。*

---

## 重點速覽

| | |
|---|---|
| 問題 | 便宜的 ILI9341 clone 面板，**大約四分之一**的玻璃永遠不更新，畫布尾端的內容會繞回頂端。 |
| 我做了什麼 | 同一份 `src/main.cpp`、同一塊板，開兩個 PlatformIO environment，只差 driver flag。 |
| 結果 | `ILI9341_DRIVER`：約 25% 的面板永遠不更新。`ILI9341_2_DRIVER`：整片面板正確定址。 |
| 技術組成 | NodeMCU v3（ESP8266）、PlatformIO、TFT_eSPI、裸 2.8" 240×320 SPI TFT 模組。 |

---

## 運作原理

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

函式庫一直寫一塊 240 寬、320 高的畫布，面板卻把這些寫入收進一塊形狀不同的區域。
`240 / 320 = 75%`，少掉的那四分之一就是從這裡來的，也和 CYD 上回報的比例相同。
暫存器細節和機制：[docs/root-cause.zh-TW.md](docs/root-cause.zh-TW.md)。

---

## 症狀

`tft.init()` 之後，面板大部分正常繪製，但**大約四分之一永遠不會更新**。它一直顯示著
先前畫面上的東西 —— 新圖形底下壓著舊文字、新文字旁邊留著舊色帶。

接線沒問題，面板也沒壞，SPI 沒有跑太快，sketch 的 buffer 大小也不是問題。問題出在
控制器的初始化序列用錯了。

**內容會繞回來。** 任何畫在畫布尾端的東西會跑到面板的**開頭**。上面那張照片裡，
`LAST-ROW OK` 和 `BL` / `BR` 角標是畫在 320 px 高的畫布底部的，結果出現在標題區。

**壞掉那條會隨 rotation 換邊。** `setRotation()` 會改寫 `MADCTL`，掃描方向跟著變，
碰不到的區域就跳到另一個實體邊緣。它**不是**固定在板子的某一側 ——
如果你只檢查一個 rotation，很容易誤判面板是好的。

每一種邊緣的照片：[docs/evidence.zh-TW.md](docs/evidence.zh-TW.md)。

---

## 唯一算數的檢查

Demo 一開始是 **wipe test**：用純色把整個畫布填滿，白色和深藍交替數次，四個 rotation
各跑一遍。

> 如果 driver 和面板對幾何的認知一致，整片實體面板會一起換色，每一次都是。
> 任何一塊還顯示著上一頁的區域，就是在可定址範圍之外 —— 你畫什麼都到不了那裡。

**螢幕上其他東西都只是診斷用的，不能當結論。** 這點值得說白，因為這正是這個 demo 重做過
一次才避開的陷阱：面板壞著的時候，driver 自己那塊 240×320 畫布**依然完全自洽**。
任何畫在 driver 座標系裡的 marker 都會回報通過。畫布本身沒錯，錯的是它落在玻璃上的
位置。只有整片填色測得出來。有一張照片是全部 marker 都通過、面板卻還有一條沒更新：
[docs/evidence.zh-TW.md](docs/evidence.zh-TW.md)。

---

## 到底哪裡壞了

便宜的 2.8" 240×320 模組 —— 包括用同一片面板做成的整合板，例如 **ESP32-2432S028**，
社群通稱 **CYD**（*Cheap Yellow Display*）—— 幾乎都不是原廠 Ilitek ILI9341，而是
clone。

Clone 認得同一套**指令**。送 `0x2A` 給它，它知道你是要「設定欄位位址視窗」。這正是
為什麼螢幕不是整片死掉：大部分功能是正常的。Clone **不**共用的是啟動序列。它需要不同
的內部電源設定（暫存器 `PWCTR1`、`PWCTR2`）、不同的液晶電壓（VCOM，透過 `VMCTR1`、
`VMCTR2`）、不同的色彩曲線修正（gamma 表），以及不同的 `MADCTL` 預設值 ——
那是決定方向與記憶體掃描方向的暫存器。

送完一份原廠 ILI9341 的初始化之後，clone 的記憶體排列方式和 driver 假設的不同。兩條
軸上各出一個問題：一邊畫布比面板短，大約四分之一的玻璃從沒被寫入；另一邊畫布超出
面板尾端，多出來的部分就繞回開頭。

> **範圍聲明。** 暫存器層級的成因**沒有**追到底 —— 沒有把邏輯分析儀接上 bus。
> 已確認的是上述行為（在兩塊不同的板子上），以及換 driver 變體就能修好。
> 幾何解釋是唯一能同時解釋所有觀察的說法；把**機制當成推論**，把**症狀和修法當成事實**。

為什麼碰不到的區域顯示舊內容、為什麼微控制器自己偵測不了：
[docs/root-cause.zh-TW.md](docs/root-cause.zh-TW.md)。

---

## 怎麼跟接線問題區分

兩者都會讓畫面一團亂，但修法毫無共通之處。在你開始重插杜邦線**之前**先做這個判別。

| | 初始化序列錯誤 | 接線不良 / SPI 太快 |
|---|---|---|
| 受影響的區域 | 邊緣筆直乾淨、**永遠不更新**的一塊 | 沒有乾淨的界線 |
| 隨時間的表現 | 完全穩定 | 閃爍、跳動、會變 |
| 換 rotation 時 | 那塊區域跳到另一個邊緣 | 和 rotation 無關 |
| 降低 `SPI_FREQUENCY` 的效果 | 完全沒有影響 | 改善或消失 |

一塊穩定、邊緣銳利、就是不更新的區域，就是這個 bug 的特徵。如果把 SPI clock 從 40 MHz
降到 27 MHz 有幫助，那你遇到的是**另一個**問題 —— 長杜邦線的訊號完整性，任何 driver
flag 都救不了。

---

## 修法

```ini
-D ILI9341_2_DRIVER=1     ; instead of  -D ILI9341_DRIVER=1
```

TFT_eSPI 把 clone 的暫存器組包成一個獨立的 driver。改這一個 flag 就好。

| 函式庫 | Clone 變體 |
|---|---|
| **TFT_eSPI**（bodmer） | `ILI9341_2_DRIVER` —— 本專案實測可行的路徑 |
| **LovyanGFX** | `Panel_ILI9341_2` 類別（MADCTL 的注意事項見 [docs/fix.zh-TW.md](docs/fix.zh-TW.md)） |
| **Adafruit_ILI9341** | **沒有，也沒有任何 flag。** 換函式庫到 TFT_eSPI 或 LovyanGFX 本身就是修復的一部分。 |

換 rotation 不能修好它。改完 driver 之後，可能會接著遇到兩個副作用。兩者都不代表 flag
下錯了；它們是同一個硬體不相容衍生出來的問題。

**1. 顏色可能會反相。** 綠色變紫色，白色背景變黑色或深藍。**只有在你真的看到這個症狀
時**才加上：

```ini
-D TFT_INVERSION_ON=1
```

如果你的顏色本來就正常，就別加 —— 在偏光片是標準規格的面板上，這個 flag 會把正確的
顏色弄反。

**2. `setRotation()` 之後文字可能變成鏡像。** `_2` 變體把 `MADCTL`（指令 `0x36`）初始化
成位元組 `0x08`，而不是標準 driver 用的 `0x48`，所以某個旋轉索引可能會出來是鏡像的。
四個索引 `setRotation(0)` 到 `setRotation(3)` 都試一遍，用文字能從左讀到右的那一個。
置中對稱的測試圖案抓不到鏡像；完整說明（包括 CYD 上踩到的那個案例）在
[docs/fix.zh-TW.md](docs/fix.zh-TW.md)。

---

## 建置與執行

兩個 environment，**`src/main.cpp` 完全相同**，只有 driver 變體不同。

| Environment | Driver flag | 預期結果 |
|---|---|---|
| `nodemcu_wrong` | `ILI9341_DRIVER` | 約 25% 的面板永遠不更新 |
| `nodemcu_right` | `ILI9341_2_DRIVER` | 整片面板正確定址 |

```sh
pio run -e nodemcu_wrong -t upload && pio device monitor
pio run -e nodemcu_right -t upload && pio device monitor
```

### Demo 畫了什麼

四個 rotation 各跑一次 wipe test，接著四色橫帶填滿，再逐個 rotation 畫診斷頁（邊框、
column ruler、`RIGHT-EDGE OK` / `LAST-ROW OK`、`FR7` 與角落標籤）。逐項說明和通過時的
樣子：[docs/demo.zh-TW.md](docs/demo.zh-TW.md)。

---

## 接線與移植

`MOSI`、`SCK`、`MISO` 是 ESP8266 固定的 HSPI 腳位；`CS`、`DC`、`RST` 可以自由選，這三個
是刻意挑的，都不會和開機腳位設定衝突。模組腳位表、觸控排針的說明，以及 ESP32／CYD 的
移植（flag 不變、腳位表要改；55 MHz 只在 PCB 走線上成立）：
[docs/hardware.zh-TW.md](docs/hardware.zh-TW.md)。

---

## 專案結構

| 路徑 | 內容 |
|---|---|
| `src/main.cpp` | Sketch；兩個 environment 完全同一份。 |
| `platformio.ini` | 兩個 environment，以及整份 TFT_eSPI `build_flags`。 |
| `docs/` | `AI_CONTEXT.md`、上面連過去的深入文件、`img/` 照片。 |
| `LICENSE` | MIT；README 則有 `README.md` 和 `README.zh-TW.md` 一對。 |

---

## 限制與未解問題

- **暫存器層級的成因還沒有答案。** 沒有把邏輯分析儀接上 bus；幾何解釋是推論（見上面的
  範圍聲明）。
- **有一個鏡像案例沒解掉。** 在一塊 CYD 上，LovyanGFX 的 `Panel_ILI9341_2` 修好了壞區，
  卻產生一個鏡像的 `setRotation(1)`，正確的旋轉索引始終沒找到，那個專案最後改用 TFT_eSPI。
- **觸控不在範圍內。** 觸控排針刻意不接；觸控是獨立的 XPT2046 控制器，對「面板有沒有
  正確初始化」沒有幫助。
- 本文所述全部經實體硬體驗證：裸模組接 NodeMCU v3，以及先前的 ESP32-2432S028。
  凡是推論而非觀察的部分，文中都有標明。
- [`docs/AI_CONTEXT.md`](docs/AI_CONTEXT.md) 是同一套知識，但寫給 LLM 讀，內含診斷優先
  順序。[`docs/img/`](docs/img/) 裡的照片拍的是實際硬體上的實際故障，沒有示意圖。

## 授權

MIT —— 見 [LICENSE](LICENSE)。

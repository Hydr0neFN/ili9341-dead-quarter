# 根本原因，完整版

這一篇是 [README.zh-TW.md](../README.zh-TW.md) 裡「到底哪裡壞了」的長版。

症狀是這樣：`tft.init()` 之後，面板大部分正常繪製，但四分之一永遠不會更新 ——
不管程式往那裡畫什麼。

## 那顆控制器不是真的 ILI9341

便宜的 2.8" 240×320 模組 —— 包括用同一片面板做成的整合板，例如 **ESP32-2432S028**，
社群通稱 **CYD**（*Cheap Yellow Display*）—— 幾乎都不是原廠 Ilitek ILI9341，而是
clone。

Clone 認得同一套**指令**。送 `0x2A` 給它，它知道你是要「設定欄位位址視窗」。這正是
為什麼螢幕不是整片死掉：大部分功能是正常的。

Clone **不**共用的是啟動序列。它需要不同的內部電源設定（暫存器 `PWCTR1`、`PWCTR2`）、
不同的液晶電壓（VCOM，透過 `VMCTR1`、`VMCTR2`）、不同的色彩曲線修正（gamma 表），
以及不同的 `MADCTL` 預設值 —— 那是決定方向與記憶體掃描方向的暫存器。

## Driver 和面板對「幾何」的認知不一致

送完一份原廠 ILI9341 的初始化之後，clone 的記憶體排列方式和 driver 假設的不同。函式庫
照樣寫一塊 240 寬、320 高的畫布，面板卻把這些寫入收進一塊形狀不同的區域。後果有兩個，
而且正好就是照片上看到的：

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

`240 / 320 = 75%`，少掉的那四分之一就是這麼來的，也和 CYD 上回報的比例相同。

> **範圍聲明。** 暫存器層級的成因**沒有**追到底 —— 沒有把邏輯分析儀接上 bus。
> 已確認的是上述行為（在兩塊不同的板子上），以及換 driver 變體就能修好。
> 幾何解釋是唯一能同時解釋所有觀察的說法；把**機制當成推論**，把**症狀和修法當成事實**。

## 為什麼碰不到的區域顯示舊內容，而不是黑色

**GRAM**（Graphics RAM）是顯示控制器**自己內部**的顯示記憶體，不在微控制器裡。
除非有人寫入，否則它不會自己清空 —— 所以你 sketch 碰不到的區域，就只是繼續顯示
最後被寫進去的東西；剛開機時則是未定義的雜訊。

這就是這個 bug 難纏的全部原因：它不像個錯誤。它看起來像是螢幕在顯示**另一個程式**的
輸出、或是面板實體受損、或是某條資料線虛焊。三者都不是。

## 為什麼微控制器無法自己偵測

它問不到面板。ILI9341 這類顯示器透過 SPI 回報識別碼並不可靠：有些 clone 什麼都不回，
有些回隨機值，有些明明內部完全不相容卻回報一個貨真價實的 ILI9341 ID。

所以每個平台上的每個繪圖函式庫，都是從編譯期的 `#define` 挑一組暫存器設定，然後就這麼
信了。韌體是真心認為自己正在定址整片面板，而且它能做的每一項自我檢查都同意它。

**偵測器是你。** 沒有任何軟體檢查能讓 MCU 自己跑出結果；這個故障只能靠看實體螢幕來
確認。

## 這些現象在哪裡看得到

故障的照片、以及通過的那個 build，都在 [evidence.zh-TW.md](evidence.zh-TW.md)。
要跟接線問題區分，看
[README.zh-TW.md](../README.zh-TW.md#怎麼跟接線問題區分)。

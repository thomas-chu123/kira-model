# Kira Model — KIRA Mini
KIRA AI Assistant 自製小型外殼系列。每版獨立，保留可編輯 CAD 原始碼、STL、STEP、裝配說明與數位驗證。

| 版本 | 用途 | 本體長 × 寬 × 厚 | 含掛耳長 |
|---|---|---|---|
| [v1.0](versions/v1.0/README_zh-TW.md) | 喇叭與功放並排、較易接線 | 57 × 44.5 × 39.5 mm | 67 mm |
| [v1.1](versions/v1.1/README_zh-TW.md) | 三層堆疊窄版 | 57 × 40.5 × 39.5 mm | 67 mm |
| [v1.2](versions/v1.2/README_zh-TW.md) | 新增 XIAO ESP32-S3 Sense 攝影機，獨立 USB-C | 62 × 40.5 × 39.5 mm | 72 mm |
| [v1.3](versions/v1.3/README_zh-TW.md) | v1.1 試裝校正、三活動按鍵、螺絲後蓋 | 60 × 40.5 × 40.5 mm | 68.5 mm |
| [v1.38](versions/v1.38/README_zh-TW.md) | Fusion 原生驅動參數、35 獨立元件、三螺絲壓板 | 60 × 41.1 × 40.5 mm | 68.5 mm |

**目前最新版：[v1.38](versions/v1.38/README_zh-TW.md)**（278 個原生使用者參數、35 個具名元件；尺寸維持 v1.36 三螺絲版）。先以 F3D 修改參數、檢查干涉、局部試印，再匯出正式列印檔。

**v1.3 先印前半部試裝件，確認主板實測偏差後再印正式殼。**

![v1.3 外觀](versions/v1.3/preview/01_front.jpg)

![v1.2 裝配比較](versions/v1.2/preview/Kira_v1.2_preview.png)

## 結構
- `versions/v1.x/stl/`：v1.0–v1.2 主體和滑蓋；v1.3 主體、螺絲蓋及兩種按鍵。
- `versions/v1.x/step/`：各零件及閉合裝配 STEP。
- `versions/v1.x/src/`：參數化 CadQuery 2.7 原始碼。
- `versions/v1.x/qa/`：測試程式和實測數位日誌。
- 各版預覽和繁中文件：版本目錄的 README。

建議用 Bambu Studio 同時匯入同一版本的 STL；PETG 適合滑動止退結構。請先試印、空殼測配，再安裝電子零件。所有模型目前都是數位原型，尚未驗收實物、電氣、熱管理及長期耐用性。v1.2 的 Sense 舊版官方 CAD 已數位驗證，現行 OV5640 請先確認實物。

## 基礎硬體
Seeed Studio XIAO 1.14" IPS Display ESP32-S3 Plus、MAX98357A、2030 8Ω 1W、523450 3.7V 1000mAh。v1.2 增加 XIAO ESP32-S3 Sense，以獨立 USB-C 供電，I²C 通訊需另寫韌體。原廠 CAD 參考由官方頁下載，未將原廠 STEP 檔收錄於此；渲染使用其形狀作裝配示意。各版外殼為本專案獨立參數化設計，未包含 MakerWorld 原模型。

## Grove Dock 擴充底座
Seeeduino v3.0 + Grove Base Shield V2.1 的一體式開放外殼，供 Kira 串接外部 Grove 感測器。[查看三版機構設計與最新版 v1.2](grove/README.md)。

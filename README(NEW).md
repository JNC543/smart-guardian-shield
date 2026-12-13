# Smart Guardian Shield｜智慧防偵測盾牌

> 結合 Raspberry Pi 邊緣 AI 人員辨識與筆電自動畫面切換的個人隱私防護系統

## 課程資訊

| 項目 | 內容 |
| --- | --- |
| 課號 | BA5077 |
| 課程名稱 | AIoT產品發展實作 |
| 學號 | 113401004 |
| 姓名 | 莊芷寧 |
| 指導老師 | 劉書銘、陳炫碩 |


---

## 1. 作品說明

Smart Guardian Shield 是一套由 **Raspberry Pi 5** 與 **Windows 筆電**組成的 AIoT 防護系統。Raspberry Pi 搭配官方 Camera Module V3 廣角鏡頭，放置在使用者後方，持續擷取影像，並以 **OpenCV + MobileNet SSD** 辨識是否有人靠近。偵測結果透過 **Flask HTTP API** 經區域網路提供給筆電；筆電端程式一發現有人靠近，就自動以全螢幕顯示一個 **Power BI 風格的數據儀表板**，模擬正在處理工作資料的情境，達到即時切換畫面的效果。使用者可按 `Esc` 回到原本畫面，也可隨時從控制視窗暫停或停止防護。

### 核心功能

- **手動啟動／暫停／停止**：由使用者在筆電的控制視窗決定是否開啟防護
- **邊緣 AI 人員辨識**：Raspberry Pi 本機使用 MobileNet SSD 辨識畫面中的 `person`
- **指定區域偵測**：Pi 鏡頭朝向後方，預設整個畫面都是監測範圍；可在程式中調整左右邊界
- **連續畫面確認**：需連續多個畫面偵測到才觸發，降低誤判
- **兩台裝置協作**：Pi 負責「看」，筆電負責「反應」，以 HTTP API 溝通
- **自動切換畫面**：觸發後全螢幕顯示預先設計的 Power BI 風格儀表板
- **手動恢復**：按 `Esc` 回到原本畫面，並有冷卻時間避免立刻再次觸發

## 2. AI 相關性

- 使用深度學習物件偵測模型 **MobileNet SSD**（Caffe 格式）進行即時人員辨識
- 在 Raspberry Pi 5 上以 OpenCV 的 `dnn` 模組載入模型並推論，屬於**邊緣 AI（Edge AI）**：影像不必傳到雲端或筆電，直接在 Pi 本機完成辨識
- 以偵測框的中心位置判斷人員是否進入監測區域，並將 AI 辨識結果透過網路連結到實際行動（切換筆電畫面），構成完整的 AIoT 應用

## 3. 與課程內容的關聯

本作品依 Design Thinking 三階段進行：

1. **定義問題**：在公司上班或在開放空間（如：咖啡廳）使用電腦時，旁人常會因為好奇而瞄一眼螢幕。有時是自己剛好在休息，卻怕被誤會在偷懶；有時則是單純不想讓別人看到自己正在做什麼。
2. **創意發想**：後方的人常常無聲無息就走近，使用者很難及時反應。與其手動切換視窗，不如讓系統自動偵測並切換畫面，既能保護隱私，也不會被抓到在「當薪水小偷」。
3. **快速模型與測試**：以 Python + OpenCV 製作原型，先測試鏡頭與人員辨識，再加入監測區域與連續畫面確認，最後以 Power BI 風格儀表板作為切換畫面。過程中依測試結果調整參數，逐步改善誤判情況。

**對應課程目標**：本作品使用 **Raspberry Pi + OpenCV** 開發 AIoT 產品原型，並以 Flask API 讓嵌入式裝置與電腦互相通訊。開發過程中曾先以筆電鏡頭完成單機版驗證（保留於 `legacy/`），再依課程要求整合 Raspberry Pi，成為目前的雙裝置架構。

## 4. 系統架構與使用技術

```
┌───────────────────────────┐        同一個 Wi-Fi／手機熱點        ┌────────────────────────────┐
│  Raspberry Pi 5           │                                      │  Windows 筆電              │
│  ・Camera Module V3 廣角   │   ◄── GET /status（每 0.3 秒輪詢）── │  ・Tkinter 控制視窗         │
│  ・OpenCV + MobileNet SSD │                                      │  ・啟動／暫停／停止          │
│  ・Flask HTTP API         │   ◄── POST /start /pause /stop ───── │  ・有人靠近 → 全螢幕儀表板   │
│  ・判斷是否有人靠近         │                                      │  ・按 Esc 恢復              │
└───────────────────────────┘                                      └────────────────────────────┘
```

| 項目 | 使用技術 |
| --- | --- |
| 邊緣運算裝置 | Raspberry Pi 5（8GB），Raspberry Pi OS（Debian 13 trixie） |
| 攝影設備 | Raspberry Pi Camera Module V3 廣角版（以 Picamera2 讀取） |
| AI 辨識 | MobileNet SSD（Caffe） |
| 影像處理 | OpenCV 4.10（Pi 端） |
| 裝置間通訊 | Flask HTTP API（區域網路） |
| 筆電作業系統 | Windows 11 |
| 程式語言 | Python 3 |
| 使用者介面 | Tkinter |
| 畫面繪製 | Tkinter Canvas（自行繪製 Power BI 風格儀表板，不需額外套件） |

運作流程：

```
筆電按「啟動防護」→ Pi 開始辨識鏡頭畫面 → MobileNet SSD 偵測 person
   → 連續數個畫面偵測到 → Pi 的 alert_count 增加
   → 筆電輪詢發現 alert_count 增加 → 全螢幕顯示儀表板 → 使用者按 Esc 恢復
```

## 5. 環境需求

**Raspberry Pi 端**
- Raspberry Pi 5 + Camera Module V3（已測試）、Raspberry Pi OS（Debian 13 trixie）
- 套件：`python3-opencv`、`python3-numpy`、`python3-flask`（以 apt 安裝）；`picamera2` 於系統中已預裝

**筆電端**
- Windows 10／11、Python 3.12（其他 3.x 版本應也可執行）
- 套件：見 `requirements.txt`（`requests`）

**網路**
- Pi 與筆電必須連到**同一個 Wi-Fi 或手機熱點**

## 6. 安裝與執行方式

### 6.1 Raspberry Pi 端

在 Pi 的終端機（或從筆電以 SSH 連入：`ssh pi@<Pi 的 IP>`）執行：

```bash
# 1. 安裝套件
sudo apt update
sudo apt install -y python3-opencv python3-numpy python3-flask git

# 2. 下載本專案（內含 AI 模型）
git clone https://github.com/JNC543/smart-guardian-shield
cd smart-guardian-shield

# 3. 查詢 Pi 的 IP（稍後在筆電端輸入）
hostname -I

# 4. 啟動 Pi 伺服器（保持開啟，Ctrl+C 結束）
python3 pi/pi_server.py
```

看到「Pi 伺服器啟動，監聽 0.0.0.0:5000」即成功。

### 6.2 筆電端

**步驟 1：下載本專案**：點選本頁綠色 **Code** → **Download ZIP**，解壓縮後進入資料夾。

**步驟 2：建立虛擬環境並安裝套件**（於命令提示字元 cmd 執行）

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**步驟 3：執行**（請在專案根目錄執行）

```
python source/guardian.py
```

在控制視窗的 **Pi IP** 欄位輸入剛才查到的 IP（手機熱點重新連線後 IP 可能改變，需重新查詢），狀態列顯示 Pi 的狀態即代表連線成功。

### 6.3 AI 模型

模型檔已放在 `models/` 資料夾中，Pi 端 `git clone` 後即可使用，不需另外下載：

- `models/MobileNetSSD_deploy.caffemodel`
- `models/MobileNetSSD_deploy.prototxt`

模型來源：[chuanqi305/MobileNet-SSD](https://github.com/chuanqi305/MobileNet-SSD)。模型之著作權與授權屬於原作者，請依原專案規定使用。

## 7. 操作方式

1. 先在 Pi 啟動 `pi_server.py`，再在筆電執行 `source/guardian.py`
2. 控制視窗確認顯示 Pi 的狀態後，按 **啟動防護**
3. 狀態列會顯示「防護中」，並即時顯示 Pi 的辨識速度（FPS）與偵測人數
4. 當有人靠近 Pi 鏡頭的監測範圍，筆電自動切換為全螢幕的數據儀表板
5. 按鍵盤 **Esc** 回到原本畫面
6. 可隨時按 **暫停／繼續** 或 **停止防護**

### 可調整參數

**Pi 端：`pi/pi_server.py` 開頭**

| 參數 | 說明 | 預設值 |
| --- | --- | --- |
| `CONF_THRESHOLD` | 辨識信心度門檻 | 0.5 |
| `ZONE_LEFT` / `ZONE_RIGHT` | 監測區左右邊界（畫面比例） | 0.0 / 1.0 |
| `HITS_NEEDED` | 連續幾個畫面偵測到才觸發 | 3 |
| `ALERT_INTERVAL` | 兩次警報最短間隔（秒） | 2.0 |

**筆電端：`source/guardian.py` 開頭**

| 參數 | 說明 | 預設值 |
| --- | --- | --- |
| `DEFAULT_PI_IP` | 預設的 Pi IP | 172.20.10.4 |
| `POLL_INTERVAL` | 向 Pi 詢問狀態的間隔（秒） | 0.3 |
| `COOLDOWN_SEC` | 關閉儀表板後的冷卻秒數 | 3 |

### Pi 的 HTTP API

| 路徑 | 說明 |
| --- | --- |
| `/status` | 回傳 `mode`、`persons`、`fps`、`alert_count`、`error` |
| `/start` | 開始防護 |
| `/pause`、`/resume` | 暫停、繼續 |
| `/stop` | 停止防護 |

## 8. 成果證據（EVIDENCE）

所有截圖與影片放在 [`evidence/`](evidence/) 資料夾。

**Raspberry Pi 辨識結果**（實測平均 FPS：（請填入實測數字））

<!-- ![Pi 辨識](evidence/pi_snapshot.jpg) -->

**Pi 伺服器與筆電控制視窗**

<!-- ![Pi 終端機](evidence/pi_server.png) -->
<!-- ![筆電控制視窗](evidence/laptop_control.png) -->

**自動切換畫面**（儀表板）

<!-- ![儀表板](evidence/dashboard.png) -->

**Demo 影片**

（請填入影片檔名，例如 `evidence/demo_pi.mp4`，或 YouTube 連結）

**早期單機版驗證**（筆電鏡頭，綠框＝使用者在中間；紅框＝進入監測區）

![單機版辨識](evidence/detect_test.png)

## 9. 專案結構

```
smart-guardian-shield/
├── README.md                  作品說明（本檔）
├── REFLECTION.md              反思與學習心得
├── requirements.txt           筆電端 Python 套件需求
├── models/                    MobileNet SSD 模型（Pi 端使用）
├── pi/                        Raspberry Pi 端
│   ├── pi_server.py           鏡頭 + AI 辨識 + Flask API（主程式）
│   └── pi_detect_test.py      Pi 鏡頭與辨識速度測試
├── source/                    筆電端
│   ├── guardian.py            控制視窗 + 輪詢 Pi + 畫面切換（主程式）
│   ├── dashboard.py           Power BI 風格儀表板繪製
│   └── preview_dashboard.py   儀表板預覽（不需連線）
├── legacy/                    早期單機版（僅用筆電鏡頭）
│   ├── guardian_local.py
│   ├── detect_test.py
│   └── camera_test.py
└── evidence/                  執行畫面與 Demo
```

## 10. 隱私與安全說明

- 影像僅在 Raspberry Pi 本機即時處理，**不儲存、不上傳**；筆電只接收「有沒有人靠近」的結果，不接收影像
- Pi 的 HTTP API 為示範用途，**沒有身分驗證**，僅限在自己的區域網路（如手機熱點）中使用，請勿開放到公開網路
- 本專案不包含任何密碼、API Key 或 Token

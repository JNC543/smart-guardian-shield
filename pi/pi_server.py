"""Raspberry Pi 端：鏡頭 + MobileNet SSD 人員辨識 + Flask HTTP API。

在專案根目錄執行：
    python3 pi/pi_server.py

API（筆電透過區域網路呼叫；為了方便測試，控制指令 GET / POST 都可以）：
    /status   目前狀態（mode、是否有人、FPS、alert_count）
    /start    開始防護
    /pause    暫停
    /resume   繼續
    /stop     停止
"""
import threading
import time

import cv2
import numpy as np
from flask import Flask, jsonify
from picamera2 import Picamera2

# ===== 設定 =====
PROTOTXT = "models/MobileNetSSD_deploy.prototxt"
MODEL = "models/MobileNetSSD_deploy.caffemodel"
CONF_THRESHOLD = 0.5    # 辨識信心度門檻
PERSON_ID = 15          # person 的類別編號
ZONE_LEFT = 0.0         # 監測區左邊界（畫面比例，0.0 = 最左）
ZONE_RIGHT = 1.0        # 監測區右邊界（1.0 = 最右）。鏡頭朝向後方時預設整個畫面都監測
HITS_NEEDED = 3         # 連續幾張畫面都偵測到才算有人靠近
ALERT_INTERVAL = 2.0    # 兩次警報之間至少間隔幾秒
HOST = "0.0.0.0"        # 允許區域網路內的筆電連入
PORT = 5000
# ================

app = Flask(__name__)
lock = threading.Lock()
state = {
    "mode": "stopped",   # stopped / running / paused
    "persons": 0,        # 目前監測區內的人數
    "fps": 0.0,
    "alert_count": 0,    # 累計警報次數；筆電發現數字增加就觸發畫面切換
    "error": None,
}
last_alert_time = 0.0


def count_persons(net, frame):
    h, w = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                 0.007843, (300, 300), 127.5)
    net.setInput(blob)
    detections = net.forward()
    left, right = w * ZONE_LEFT, w * ZONE_RIGHT
    count = 0
    for i in range(detections.shape[2]):
        conf = detections[0, 0, i, 2]
        cls = int(detections[0, 0, i, 1])
        if cls == PERSON_ID and conf > CONF_THRESHOLD:
            x1, y1, x2, y2 = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            cx = (x1 + x2) / 2
            if left <= cx <= right:
                count += 1
    return count


def detect_loop():
    global last_alert_time
    try:
        net = cv2.dnn.readNetFromCaffe(PROTOTXT, MODEL)
        picam2 = Picamera2()
        picam2.configure(picam2.create_preview_configuration(
            main={"size": (640, 480), "format": "RGB888"}))
        picam2.start()
        time.sleep(1)  # 等鏡頭自動曝光穩定
    except Exception as e:
        with lock:
            state["error"] = f"初始化失敗：{e}"
        return

    hits = 0
    frames = 0
    window_start = time.time()
    while True:
        # 鏡頭一直開著、持續取畫面；只有「防護中」才跑 AI 辨識
        frame = picam2.capture_array()
        with lock:
            mode = state["mode"]

        if mode != "running":
            hits = 0
            frames = 0
            window_start = time.time()
            with lock:
                state["persons"] = 0
                state["fps"] = 0.0
            time.sleep(0.05)
            continue

        persons = count_persons(net, frame)
        hits = hits + 1 if persons > 0 else 0
        frames += 1
        now = time.time()
        fps = frames / max(now - window_start, 1e-6)
        if now - window_start >= 2:   # 每 2 秒重新計算一次 FPS
            frames = 0
            window_start = now

        with lock:
            state["persons"] = persons
            state["fps"] = round(fps, 1)
            if hits >= HITS_NEEDED and now - last_alert_time >= ALERT_INTERVAL:
                state["alert_count"] += 1
                last_alert_time = now
                print(f"[{time.strftime('%H:%M:%S')}] 偵測到人員靠近！"
                      f"alert_count={state['alert_count']}")


def snapshot():
    with lock:
        return dict(state)


@app.route("/status")
def status():
    return jsonify(snapshot())


@app.route("/start", methods=["GET", "POST"])
def start():
    with lock:
        state["mode"] = "running"
    return jsonify(snapshot())


@app.route("/pause", methods=["GET", "POST"])
def pause():
    with lock:
        if state["mode"] == "running":
            state["mode"] = "paused"
    return jsonify(snapshot())


@app.route("/resume", methods=["GET", "POST"])
def resume():
    with lock:
        if state["mode"] == "paused":
            state["mode"] = "running"
    return jsonify(snapshot())


@app.route("/stop", methods=["GET", "POST"])
def stop():
    with lock:
        state["mode"] = "stopped"
    return jsonify(snapshot())


if __name__ == "__main__":
    threading.Thread(target=detect_loop, daemon=True).start()
    print(f"Pi 伺服器啟動，監聽 {HOST}:{PORT}（按 Ctrl+C 結束）")
    app.run(host=HOST, port=PORT, threaded=True)

"""Raspberry Pi 端：鏡頭 + MobileNet SSD 人員辨識測試。

用法（在專案根目錄執行）：
    python3 pi/pi_detect_test.py          # 只在終端機印出結果（透過 SSH 也能用）
    python3 pi/pi_detect_test.py --show   # 另外在 Pi 桌面顯示即時畫面，按 q 離開
"""
import sys
import time

import cv2
import numpy as np
from picamera2 import Picamera2

# ===== 設定 =====
PROTOTXT = "models/MobileNetSSD_deploy.prototxt"
MODEL = "models/MobileNetSSD_deploy.caffemodel"
CONF_THRESHOLD = 0.5
PERSON_ID = 15
DURATION = 20          # 測試秒數
SNAPSHOT = "pi_snapshot.jpg"
SHOW = "--show" in sys.argv
# ================

net = cv2.dnn.readNetFromCaffe(PROTOTXT, MODEL)

picam2 = Picamera2()
config = picam2.create_preview_configuration(
    main={"size": (640, 480), "format": "RGB888"})
picam2.configure(config)
picam2.start()
time.sleep(1)  # 等鏡頭自動曝光穩定

print(f"開始測試 {DURATION} 秒，請在鏡頭前走動…")
start = time.time()
last_print = start
frames = 0
max_persons = 0
frame = None

try:
    while time.time() - start < DURATION:
        frame = picam2.capture_array()
        h, w = frame.shape[:2]

        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                     0.007843, (300, 300), 127.5)
        net.setInput(blob)
        detections = net.forward()

        persons = 0
        for i in range(detections.shape[2]):
            conf = detections[0, 0, i, 2]
            cls = int(detections[0, 0, i, 1])
            if cls == PERSON_ID and conf > CONF_THRESHOLD:
                x1, y1, x2, y2 = (detections[0, 0, i, 3:7]
                                  * np.array([w, h, w, h])).astype(int)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"person {conf:.0%}", (x1, max(y1 - 8, 15)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                persons += 1

        frames += 1
        max_persons = max(max_persons, persons)
        now = time.time()
        if now - last_print >= 1:
            print(f"[{now - start:4.1f}s] FPS≈{frames / (now - start):.1f}  "
                  f"目前偵測到 {persons} 人")
            last_print = now

        if SHOW:
            cv2.imshow("Pi Detect Test (press q to quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
finally:
    picam2.stop()
    if SHOW:
        cv2.destroyAllWindows()

elapsed = time.time() - start
print(f"\n測試結束：共 {frames} 張畫面，平均 FPS≈{frames / elapsed:.1f}，"
      f"最多同時偵測到 {max_persons} 人")
if frame is not None:
    cv2.imwrite(SNAPSHOT, frame)
    print(f"最後一張畫面已存成 {SNAPSHOT}")

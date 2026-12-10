import os
import time
import cv2

# 저장 위치: 이 파일(cam.py)이 있는 폴더 기준 data\mouse
# -> C:\task\Arduino\data\mouse  (어디서 실행해도 동일)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR = os.path.join(BASE_DIR, "data", "ng_mouse")
os.makedirs(SAVE_DIR, exist_ok=True)

cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)  # 0번 카메라 (안 되면 1, 2로 변경)
if not cap.isOpened():
    print("카메라를 열 수 없습니다.")
    exit()

# ── 자동 노출 끄기 ── (자동 노출로 쓰려면 아래 두 줄을 주석 처리)
EXPOSURE = -11                               # 수동 노출 값 (카메라마다 다름, 작을수록 어두움)
cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)   # DSHOW: 0.25 = 수동, 0.75 = 자동
cap.set(cv2.CAP_PROP_EXPOSURE, EXPOSURE)

print("SPACE: 사진 찍기 / q: 종료")

while True:
    ret, frame = cap.read()
    if not ret:
        print("프레임을 읽을 수 없습니다.")
        break

    cv2.imshow("cam", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord(' '):
        filename = time.strftime("%Y%m%d_%H%M%S") + ".jpg"
        path = os.path.join(SAVE_DIR, filename)
        cv2.imwrite(path, frame)
        print("저장:", path)
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

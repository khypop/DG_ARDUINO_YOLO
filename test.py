import os
import time
import serial
import cv2
from ultralytics import YOLO

# ── 설정 ──────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "data","weights", "best.pt")   # 팀원에게 받은 모델 파일 위치로 바꾸기

PORT = "COM6"
BAUD = 9600
CAM_INDEX = 1           # cam.py, predict.py와 같은 카메라 번호
CONF_MIN = 0.5          # 신뢰도가 이보다 낮으면 판정 불가(X)
FLUSH_FRAMES = 5        # 촬영 전에 버릴 오래된 프레임 수
CAPTURE_DELAY = 1.5     # 감지 후 촬영까지 기다릴 시간(초), 손이 빠질 시간

# 모델 클래스 이름 → 아두이노로 보낼 번호 (아두이노 switch 문과 같은 순서)
CLASS_TO_CODE = {
    "cookie_ok": 0, "cookie_ng": 1,
    "eraser_ok": 2, "eraser_ng": 3,
    "airpods_ok": 4, "airpods_ng": 5,
}


# ── 기능 ──────────────────────────────
def check_classes(model):
    """모델의 클래스 이름이 CLASS_TO_CODE와 모두 맞는지 확인한다."""
    names = set(model.names.values())
    missing = set(CLASS_TO_CODE) - names
    if missing:
        print("모델 클래스:", model.names)
        print("CLASS_TO_CODE에 있지만 모델에 없는 이름:", missing)
        return False
    return True


def wait_settle(ser, delay):
    """delay초 동안 기다린다. 그 사이 CLEAR가 오면 False를 반환한다."""
    end = time.time() + delay
    while time.time() < end:
        if ser.in_waiting:
            line = ser.readline().decode(errors="ignore").strip()
            if line == "CLEAR":
                return False
        time.sleep(0.01)
    return True


def capture(cap):
    """버퍼에 쌓인 오래된 프레임을 버리고 지금 화면 한 장을 찍는다."""
    for _ in range(FLUSH_FRAMES):
        cap.grab()
    ret, frame = cap.read()
    return frame if ret else None


def classify(model, frame):
    """사진을 판단해 (번호, 클래스 이름, 신뢰도)를 반환한다. 판정 불가면 번호는 None."""
    r = model(frame, verbose=False)[0]

    if r.probs is not None:                 # 분류(classify) 모델
        idx = r.probs.top1
        conf = float(r.probs.top1conf)
    elif r.boxes is not None and len(r.boxes) > 0:   # 검출(detect) 모델
        best = int(r.boxes.conf.argmax())
        idx = int(r.boxes.cls[best])
        conf = float(r.boxes.conf[best])
    else:
        return None, None, 0.0

    name = r.names[idx]
    if conf < CONF_MIN:
        return None, name, conf
    return CLASS_TO_CODE.get(name), name, conf


def send_result(ser, code):
    """번호(0~5) 또는 X를 아두이노로 보낸다."""
    msg = "X" if code is None else str(code)
    ser.write((msg + "\n").encode())
    return msg


# ── 메인 ──────────────────────────────
def main():
    model = YOLO(MODEL_PATH)
    if not check_classes(model):
        return

    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return

    # 첫 추론은 느리므로 미리 한 번 돌려 둔다
    frame = capture(cap)
    if frame is not None:
        model(frame, verbose=False)

    ser = serial.Serial(PORT, BAUD, timeout=1)
    time.sleep(2)
    ser.reset_input_buffer()
    print("준비 완료: 센서 감지를 기다립니다.")

    while True:
        try:
            text = ser.readline().decode(errors="ignore").strip()

            if text == "DETECT":
                if not wait_settle(ser, CAPTURE_DELAY):
                    print("촬영 전에 물체가 빠졌습니다.")
                    continue          # 아두이노는 CLEAR로 이미 LED를 껐으므로 보내지 않음

                frame = capture(cap)
                if frame is None:
                    code, name, conf = None, None, 0.0
                else:
                    code, name, conf = classify(model, frame)

                sent = send_result(ser, code)
                print(f"감지 → {name} ({conf:.2f}) → 전송: {sent}")

        except serial.SerialException:
            print("아두이노 연결이 끊어졌습니다.")
            break
        except KeyboardInterrupt:
            break

    cap.release()
    ser.close()


if __name__ == "__main__":
    main()

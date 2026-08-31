import cv2
import config
from models import ocr_model
from collections import deque
from threading import Thread,Event


frame_slot = deque(maxlen = 1) #takes 1 frame max deque data type
stop_flag = Event()

def grabber():   #grabber thread
    cap = None
    fail = 0
    while not stop_flag.is_set():
        if cap is None:
            cap = cv2.VideoCapture(config.CAMERA_SETTING)
            if not cap.isOpened():
                cap = None
                fail += 1
                if fail >= config.MAX_FAIL:
                    stop_flag.set()
                    continue

                stop_flag.wait(2)
                continue
        ret , frame = cap.read()
        if not ret:
            cap.release()
            cap = None
            fail += 1
            if fail >= config.MAX_FAIL:
                stop_flag.set()
                continue

            stop_flag.wait(2)
            continue
        else:
            fail = 0
            frame_slot.append(frame)
    if cap is not None:
        cap.release()
            


def main():
    readings = []
    fail = 0
    x1,x2 = config.CROP_X
    y1,y2 = config.CROP_Y
    t = Thread(target=grabber, daemon=True)
    t.start()
    while not stop_flag.is_set():
        if frame_slot:
            frame = frame_slot.popleft()
            roi = frame[y1:y2 , x1:x2]
            res = ocr_model.predict(roi)[0]
            texts = res["rec_texts"]
            scores = res["rec_scores"]
            readings.append((texts,scores))

        else:
            fail += 1
            if fail >= config.MAX_FAIL:
                fail = 0
                stop_flag.set()
            stop_flag.wait(2)
            continue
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
            cap = cv2.VideoCapture(config.RTSP_URL)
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
    pass
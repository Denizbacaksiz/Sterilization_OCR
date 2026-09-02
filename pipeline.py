import cv2
import config
import winsound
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
    readings = deque(maxlen = 1)
    fail = 0
    t = Thread(target=grabber, daemon=True)
    t.start()
    while not stop_flag.is_set():
        if frame_slot:
            fail = 0
            frame = frame_slot.popleft()
            res = ocr_model.predict(frame)[0]
            texts = res["rec_texts"]
            scores = res["rec_scores"]
            if texts:
                if readings and texts == readings[0][0]:
                    print("Gosterilmis Alet!")
                    winsound.Beep(config.SOUND_FAIL_FREQUENCY,config.SOUND_FAIL_TIME)
                    #uygulamaya stringi gönderme ve verilmiş eski stringi ekranda göster
     
                else:
                    readings.append((texts,scores))
                    print("yeni alet okundu")
                    winsound.Beep(config.SOUND_SUCCESS_FREQUENCY,config.SOUND_SUCCESSFUL_TIME)
                    #okumayı ekrana bas

            else:
                print("Okuma yapilamadi")
                #Ekrana hata bas

        else:
            fail += 1
            if fail >= config.MAX_FAIL:
                fail = 0
                stop_flag.set()
            stop_flag.wait(2)
            continue
    t.join()

if __name__ == "__main__":
    main()
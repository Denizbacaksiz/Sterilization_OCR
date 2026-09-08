import config
import controller
from models import ocr_model
from collections import deque
from threading import Thread,Event


frame_slot = deque(maxlen = 1) #takes 1 frame max deque data type
stop_flag = Event()
standby_flag = Event()

def main():
    t = None
    try:
        readings = deque(maxlen = 1)
        fail = 0
        t = Thread(target=controller.grabber , args=(stop_flag,frame_slot) , daemon=True)
        t.start()
        while not stop_flag.is_set():
            if frame_slot:
                fail = 0
                frame = frame_slot.popleft()
                cropped_frame = controller.frame_crop(frame)
                texts,scores = controller.run_ocr(cropped_frame,ocr_model) 
                controller.reading_control(readings,texts,scores)
            else:
                fail += 1
                if fail >= config.MAX_FAIL:
                    fail = 0
                    stop_flag.set()
                stop_flag.wait(2)
                continue

    except KeyboardInterrupt:
        pass

    finally:
        stop_flag.set()
        if t is not None and t.is_alive():
            t.join(timeout=2)
            if t.is_alive():
                print("kamera threadi zamaninda kapanmadi")

if __name__ == "__main__":
    main()
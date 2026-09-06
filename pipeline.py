import config
import controller
from models import ocr_model
from collections import deque
from threading import Thread,Event


frame_slot = deque(maxlen = 1) #takes 1 frame max deque data type
stop_flag = Event()
            

def main():
    readings = deque(maxlen = 1)
    fail = 0
    t = Thread(target=controller.grabber , args=(stop_flag,frame_slot) , daemon=True)
    t.start()
    while not stop_flag.is_set():
        if frame_slot:
            fail = 0
            frame = frame_slot.popleft()
            texts,scores = controller.run_ocr(frame,ocr_model) 
            controller.reading_control(readings,texts,scores)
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
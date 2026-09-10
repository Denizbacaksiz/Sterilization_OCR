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
        frame_fail = 0
        ocr_fail = 0
        t = Thread(target=controller.grabber , args=(stop_flag,frame_slot) , daemon=True)
        t.start()
        while not stop_flag.is_set():
            if frame_slot:
                frame_fail = 0
                frame = frame_slot.popleft()
                cropped_frame = controller.frame_crop(frame)

                if stop_flag.is_set():
                    break

                texts,scores = controller.run_ocr(cropped_frame,ocr_model)

                if stop_flag.is_set():
                    break
                
                ocr_fail = controller.reading_control(readings,texts,scores,ocr_fail)
                if ocr_fail >= config.MAX_FAIL:
                    ret = controller.enter_standby(standby_flag,stop_flag,ocr_model,frame,frame_slot)
                    if ret:
                        texts,scores = ret 
                        ocr_fail = controller.reading_control(readings,texts,scores,ocr_fail)
                    else:
                        continue
                else:
                    continue
            else:
                frame_fail += 1
                if frame_fail >= config.MAX_FAIL:
                    stop_flag.set()
                if stop_flag.wait(3):
                    break

                continue

    except KeyboardInterrupt:
        pass

    finally:
        stop_flag.set()
        standby_flag.clear()
        if t is not None and t.is_alive():
            t.join(timeout=2)
            if t.is_alive():
                print("kamera threadi zamaninda kapanmadi")






if __name__ == "__main__":
    main()
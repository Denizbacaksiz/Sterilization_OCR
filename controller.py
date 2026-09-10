import winsound
import config
import cv2


def run_ocr(frame,model):
    predict = model.predict(frame)
    if not predict :
        return [],[]

    res = predict[0]
    texts = []
    scores = []

    for text,score in zip(res["rec_texts"],res["rec_scores"]):
        text = text.strip()
        if text and score >= config.MIN_OCR_PASS_SCORE:
            texts.append(text)
            scores.append(score)

    return texts,scores



def reading_control(readings,texts,scores,ocr_fail):
    if texts:
        if readings and texts == readings[0][0]:
            ocr_fail = 0
            print("Gosterilmis Alet!")
            winsound.Beep(config.SOUND_FAIL_FREQUENCY,config.SOUND_FAIL_TIME)
            #uygulamaya stringi gönderme ve verilmiş eski stringi ekranda göster
     
        else:
            ocr_fail = 0
            readings.append((texts,scores))
            print("yeni alet okundu")
            winsound.Beep(config.SOUND_SUCCESS_FREQUENCY,config.SOUND_SUCCESSFUL_TIME)
    
    else:
        ocr_fail += 1
        print("Okuma yapilamadi")
        #Ekrana hata bas
    
    return ocr_fail



def grabber(stop_flag,frame_slot):   #grabber thread
    cap = None
    fail = 0
    try:
        while not stop_flag.is_set():
            if cap is None:
                cap = cv2.VideoCapture(config.CAMERA_SETTING)
                cap.set(cv2.CAP_PROP_FRAME_WIDTH,1920)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT,1080)
                if not cap.isOpened():
                    cap.release()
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

    except Exception as error:
        print(f"Kamera hatasi {error}")
        stop_flag.set()

    finally:
        if cap is not None:
            cap.release()



def frame_crop(frame):
    x1,x2 = config.CROP_X
    y1,y2 = config.CROP_Y
    height,width = frame.shape[:2]
    if (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
        frame = frame[config.CROP_Y[0]:config.CROP_Y[1] , config.CROP_X[0]:config.CROP_X[1]]
        return frame
    else:
        raise ValueError("Gecersiz ROI")



def enter_standby(standby_flag,stop_flag,ocr_model,frame,frame_slot):
    try:
        standby_flag.set()
        success_counter = 0
        fail_counter = 0
        reference_frame = frame_crop(frame)
        reference_gray = cv2.cvtColor(reference_frame,cv2.COLOR_BGR2GRAY)
        reference_blurred = cv2.GaussianBlur(reference_gray,(5,5),0)
        while standby_flag.is_set() and not stop_flag.is_set():
            if frame_slot:
                fail_counter = 0
                new_frame = frame_slot.popleft()
                new_frame = frame_crop(new_frame)
                new_frame_gray = cv2.cvtColor(new_frame,cv2.COLOR_BGR2GRAY)
                new_frame_blurred = cv2.GaussianBlur(new_frame_gray,(5,5),0)
                difference = cv2.absdiff(reference_blurred,new_frame_blurred)
                non_zero_pix = cv2.countNonZero(difference)
                if (non_zero_pix / new_frame_gray.size) >= config.STANDBY_PIXEL_DIFF:

                    if stop_flag.is_set():
                        break

                    texts,scores = run_ocr(new_frame,ocr_model)

                    if stop_flag.is_set():
                        break

                    if texts:
                        success_counter += 1
                        if success_counter >= config.STANDBY_SUCCESS_COUNTER:
                            success_counter = 0
                            standby_flag.clear()
                            return texts,scores
                    else:
                        success_counter = 0
                else:
                    success_counter = 0
            else:
                success_counter = 0
                fail_counter += 1
                if fail_counter >= config.STANDBY_FAIL_COUNTER:
                    stop_flag.set()

            stop_flag.wait(config.STANDBY_FRAME_CONTROL_TIME)
            continue

    finally:
        standby_flag.clear()
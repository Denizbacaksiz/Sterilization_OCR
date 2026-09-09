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
    standby_flag.set()
    last_frame = frame_crop(frame)
    while standby_flag.is_set() and not stop_flag.is_set():
        pass

    standby_flag.clear()



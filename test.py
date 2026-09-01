import time
from pathlib import Path
from paddleocr import PaddleOCR

ocr_model = PaddleOCR(text_detection_model_name="PP-OCRv6_medium_det",
                      text_recognition_model_name="PP-OCRv6_medium_rec",
                      use_doc_orientation_classify=False,
                      use_doc_unwarping=False,
                      use_textline_orientation=False)

foto_klasor = Path(__file__).parent / "jpeg_ornek"
cikti = Path(__file__).parent / "basari.txt"

fotolar = sorted(foto_klasor.glob("*.jpg"))
toplam_sure = 0

with open(cikti, "w", encoding="utf-8") as f:
    for foto in fotolar:
        baslangic = time.perf_counter()
        res = ocr_model.predict(str(foto))[0]
        sure = time.perf_counter() - baslangic
        toplam_sure += sure

        texts = res["rec_texts"]
        scores = [round(s, 3) for s in res["rec_scores"]]

        f.write(f"{foto.name} | sure: {sure:.2f}s | okunan: {texts} | skor: {scores}\n")
        print(f"{foto.name} bitti ({sure:.2f}s)")

    f.write(f"\ntoplam foto: {len(fotolar)} | toplam sure: {toplam_sure:.2f}s | ortalama: {toplam_sure/len(fotolar):.2f}s\n")

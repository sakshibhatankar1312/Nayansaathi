import pytesseract
import config

pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_PATH

def extract_text(image):
    return pytesseract.image_to_string(image).strip()
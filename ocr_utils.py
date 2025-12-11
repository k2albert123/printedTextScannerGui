import cv2
import pytesseract
import numpy as np
import os
from PIL import Image

# Tesseract Configuration
# Check common Windows installation path if not already in PATH
possible_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(possible_path):
    pytesseract.pytesseract.tesseract_cmd = possible_path


def preprocess_image(image):
    """
    Applies grayscale, gaussian blur, and adaptive thresholding 
    to prepare the image for OCR.
    """
    # Check if image is loaded (not None)
    if image is None:
        return None

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian Blur to reduce noise
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Apply Adaptive Thresholding
    # This is often better for printed text where lighting might vary
    thresh = cv2.adaptiveThreshold(
        blur, 255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 11, 2
    )

    return thresh

def run_ocr(image, preprocess=True):
    """
    Runs Tesseract OCR on the given image (numpy array BGR).
    If preprocess is True, it applies the preprocessing steps first.
    """
    if image is None:
        return ""

    if preprocess:
        processed_img = preprocess_image(image)
        # Tesseract works well with PIL images or numpy arrays
        # Passing the processed binary image
        text = pytesseract.image_to_string(processed_img, lang='eng')
    else:
        # If no preprocessing, pass original (convert to RGB for Tesseract correctness)
        rgb_img = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        text = pytesseract.image_to_string(rgb_img, lang='eng')

    return text.strip()

# Printed Text Scanner GUI

A PyQt5-based GUI application for extracting text from images and live camera feeds using Tesseract OCR.

## Features

- **Load Image**: Open local image files (JPG, PNG, BMP).
- **Live Camera**: Connect to your webcam to scan documents in real-time.
- **ROI Selection**: Interactive "rubber-band" selection to specify exactly which part of the image to scan.
- **Preprocessing**: Automatic image enhancement (grayscale, adaptive thresholding) for better OCR results.

## Prerequisites

1. **Python 3.x**
2. **Tesseract-OCR Engine**:
   - You must have Tesseract installed on your system.
   - [Download for Windows](https://github.com/UB-Mannheim/tesseract/wiki)
   - Ensure the tesseract executable is in your system PATH, or modify the code to point to it if necessary.

## Installation

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```
2. **Scan an Image**:
   - Click "Load Image From File".
   - Drag your mouse over the text you want to read (Green box appears).
   - Click "Run OCR on ROI".
3. **Scan with Camera**:
   - Click "Start Live Camera".
   - Align your document.
   - Click "Capture / Freeze Frame".
   - Select the text region and click "Run OCR on ROI".

## Troubleshooting

- **Tesseract Not Found**: If you see an error about Tesseract not being found, verify your installation so that `tesseract` command works in your terminal.

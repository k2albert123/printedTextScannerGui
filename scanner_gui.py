import cv2
import numpy as np
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTextEdit, QLabel, QFileDialog, QGraphicsView, QGraphicsScene, QGraphicsRectItem, QMessageBox)
from PyQt5.QtCore import QTimer, Qt, QRectF
from PyQt5.QtGui import QImage, QPixmap, QPen, QColor
from ocr_utils import run_ocr

class ROIScene(QGraphicsScene):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selection_rect = None
        self.start_point = None
        self.is_selecting = False
        self.roi_coords = None # (x, y, w, h)

    def mousePressEvent(self, event):
        # only start selection if valid image is present (scene rect size > 0)
        if event.button() == Qt.LeftButton:
            self.start_point = event.scenePos()
            self.is_selecting = True
            if self.selection_rect:
                self.removeItem(self.selection_rect)
                self.selection_rect = None
            
            self.selection_rect = QGraphicsRectItem()
            self.selection_rect.setPen(QPen(QColor(0, 255, 0), 2))
            self.addItem(self.selection_rect)
            self.roi_coords = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.is_selecting and self.start_point:
            current_point = event.scenePos()
            rect = QRectF(self.start_point, current_point).normalized()
            self.selection_rect.setRect(rect)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.is_selecting:
            self.is_selecting = False
            current_point = event.scenePos()
            rect = QRectF(self.start_point, current_point).normalized()
            self.selection_rect.setRect(rect)
            self.roi_coords = (int(rect.x()), int(rect.y()), int(rect.width()), int(rect.height()))
        super().mouseReleaseEvent(event)

class ScannerMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Printed Text Scanner (OCR) using PyQt5")
        self.setGeometry(100, 100, 1200, 800)

        # Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Left Side: Graphics View for Image/Camera
        self.scene = ROIScene()
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(True)
        main_layout.addWidget(self.view, stretch=2)

        # Right Side: Controls and Output
        right_panel = QVBoxLayout()
        main_layout.addLayout(right_panel, stretch=1)

        # Buttons
        self.btn_load = QPushButton("Load Image From File")
        self.btn_load.clicked.connect(self.load_image)
        right_panel.addWidget(self.btn_load)

        self.btn_cam_toggle = QPushButton("Start Live Camera")
        self.btn_cam_toggle.clicked.connect(self.toggle_camera)
        right_panel.addWidget(self.btn_cam_toggle)

        self.btn_capture = QPushButton("Capture / Freeze Frame")
        self.btn_capture.setEnabled(False)
        self.btn_capture.clicked.connect(self.capture_frame)
        right_panel.addWidget(self.btn_capture)

        self.btn_ocr = QPushButton("Run OCR on ROI")
        self.btn_ocr.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; font-size: 14px;")
        self.btn_ocr.clicked.connect(self.perform_ocr)
        right_panel.addWidget(self.btn_ocr)

        # Results Label
        right_panel.addWidget(QLabel("Extracted Text:"))

        # Text Output
        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        right_panel.addWidget(self.text_output)

        # State Variables
        self.current_image = None # This will hold the numpy image (BGR)
        self.camera = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.is_camera_active = False

    def load_image(self):
        # If camera is on, stop it first
        if self.is_camera_active:
            self.toggle_camera()

        file_path, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Image Files (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            image = cv2.imread(file_path)
            if image is not None:
                self.set_image(image)
                self.text_output.append(f"Loaded: {file_path}")
            else:
                QMessageBox.critical(self, "Error", "Failed to load image.")

    def toggle_camera(self):
        if not self.is_camera_active:
            # Start Camera
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                QMessageBox.warning(self, "Error", "Could not connect to webcam.")
                return
            self.timer.start(30) # 30ms ~ 33fps
            self.btn_cam_toggle.setText("Stop Camera")
            self.btn_capture.setEnabled(True)
            self.is_camera_active = True
        else:
            # Stop Camera
            self.timer.stop()
            if self.camera:
                self.camera.release()
            self.camera = None
            self.btn_cam_toggle.setText("Start Live Camera")
            self.btn_capture.setEnabled(False)
            self.is_camera_active = False
            
    def update_frame(self):
        if self.camera and self.camera.isOpened():
            ret, frame = self.camera.read()
            if ret:
                self.current_image = frame
                self.display_image(frame)

    def capture_frame(self):
        # Just stop the timer so we freeze on the current frame
        if self.is_camera_active:
             # Stop updating but keep camera open (or close it? usually easier to close it logic-wise or just pause)
             # Let's effectively "pause" by stopping timer and changing state, but not releasing cap yet if we want to resume?
             # For simplicity: Turn off camera mode effectively, treat as static image now.
             self.timer.stop()
             self.camera.release()
             self.is_camera_active = False
             self.btn_cam_toggle.setText("Start Live Camera")
             self.btn_capture.setEnabled(False)
             self.text_output.append("Frame captured. You can now select an ROI.")

    def set_image(self, image_bgr):
        self.current_image = image_bgr
        self.display_image(image_bgr)
        # Reset previous selection
        if self.scene.selection_rect:
            self.scene.removeItem(self.scene.selection_rect)
            self.scene.selection_rect = None
            self.scene.roi_coords = None

    def display_image(self, image_bgr):
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        h, w, ch = image_rgb.shape
        bytes_per_line = ch * w
        q_image = QImage(image_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)

        self.scene.clear()
        # Re-add selection rect if it exists and we are just updating the backing image?
        # Actually for video feed we want to clear previous frames. 
        # But if we are drawing ROI on video, clearing every frame removes the ROI.
        # So we should be careful. 
        # Better approach for efficiency: Update a PixmapItem instead of clearing/adding.
        
        # However, `scene.clear()` destroys everything. 
        # Let's fix this efficient rendering loop:
        
        # Check if we have an item
        if not hasattr(self, 'pixmap_item') or self.pixmap_item not in self.scene.items():
            self.pixmap_item = self.scene.addPixmap(pixmap)
        else:
            self.pixmap_item.setPixmap(pixmap)
            
        self.scene.setSceneRect(0, 0, w, h)
        
        # Ensure ROI rect stays on top if it exists
        if self.scene.selection_rect and self.scene.selection_rect not in self.scene.items():
            self.scene.addItem(self.scene.selection_rect)

    def perform_ocr(self):
        if self.current_image is None:
            QMessageBox.warning(self, "Warning", "No image loaded.")
            return

        coords = self.scene.roi_coords
        
        try:
            if coords:
                x, y, w, h = coords
                # Ensure coords are within bounds
                img_h, img_w = self.current_image.shape[:2]
                x = max(0, x)
                y = max(0, y)
                w = min(w, img_w - x)
                h = min(h, img_h - y)
                
                if w <= 0 or h <= 0:
                    QMessageBox.warning(self, "Msg", "Invalid ROI size.")
                    return

                roi = self.current_image[y:y+h, x:x+w]
                text = run_ocr(roi)
                self.text_output.append(f"--- ROI OCR Result ---\n{text}\n")
            else:
                # Full image
                text = run_ocr(self.current_image)
                self.text_output.append(f"--- Full Image OCR Result ---\n{text}\n")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"OCR Failed: {str(e)}")
            self.text_output.append(f"Error: {str(e)}")


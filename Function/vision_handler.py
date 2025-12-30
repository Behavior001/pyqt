import cv2
import numpy as np
from PyQt5.QtCore import QThread, pyqtSignal, Qt
from PyQt5.QtGui import QImage, QPixmap
from ultralytics import YOLO


# 1. 视频流处理线程
class VideoThread(QThread):
    change_pixmap_signal = pyqtSignal(np.ndarray)

    def __init__(self, model_path="best.pt"):
        super().__init__()
        self._run_flag = True
        self.cap = None
        self.model_path = model_path

    def run(self):
        # 使用 CAP_DSHOW 提高 Windows 下摄像头启动的稳定性

        try:
            self.model = YOLO(self.model_path)
        except Exception as e:
            print(f"模型加载失败：{e}")
            return

        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        while self._run_flag:
            ret, frame = self.cap.read()
            if ret:
                results = self.model(frame, conf=0.5, verbose=False)
                annotated_frame = results[0].plot()
                self.change_pixmap_signal.emit(annotated_frame)

        if self.cap:
            self.cap.release()

    def stop(self):
        self._run_flag = False
        self.wait()


# 2. 视觉处理控制类
class VisionHandler:
    def __init__(self, main_window):
        self.ui = main_window
        self.thread = None

    def start_detection(self):
        """显式开启摄像头线程"""
        if self.thread is None or not self.thread.isRunning():
            self.thread = VideoThread(model_path="./yolov8n.pt")
            # 将子线程信号连接到 UI 更新函数
            self.thread.change_pixmap_signal.connect(self.update_image)
            self.thread.start()

    def update_image(self, cv_img):
        """在主线程中刷新 UI 画面"""
        try:
            # 颜色转换 BGR -> RGB
            rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb_image.shape
            bytes_per_line = ch * w
            qt_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)

            # 缩放图像以适应 Label 尺寸，保持比例并平滑处理
            p = QPixmap.fromImage(qt_img).scaled(
                self.ui.label_live_video.width(),
                self.ui.label_live_video.height(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.ui.label_live_video.setPixmap(p)
        except Exception as e:
            print(f"画面更新异常: {e}")
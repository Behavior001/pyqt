from views.mainWindow import Ui_MainWindow
from PyQt5.QtWidgets import QMainWindow
from Function.vision_handler import VisionHandler
from PyQt5.QtCore import QTimer, QDateTime # 导入日期时间模块


class mainWindow(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(mainWindow, self).__init__()
        self.setupUi(self)

        self.label_time.setStyleSheet("""
            color: #34495e;
            font-size: 12px;
            font-family: 'Consolas', 'Microsoft YaHei';
            padding-fight: 15px;
        """)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.show_current_time)
        self.timer.start(1000)
        self.show_current_time()


        self.vision_module = VisionHandler(self)
        self.vision_module.start_detection()

        self.nav_list.setCurrentRow(0)
        self.content_stack.setCurrentIndex(0)
        self.nav_list.currentRowChanged.connect(self.switch_page)

    def show_current_time(self):
        current_datetime = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
        self.label_time.setText(current_datetime)

    def switch_page(self, index):
        self.content_stack.setCurrentIndex(index)

        if index == 0:
            self.init_vision_module()
        elif index == 1:
            self.init_data_module()

    def init_vision_module(self):
        print("切换到视觉检测页面")
    def init_data_module(self):
        print("切换到数据分析页面")
    def closeEvent(self, event):
        if hasattr(self, 'vision_module') and self.vision_module.thread:
            self.vision_module.thread.stop()
        event.accept()

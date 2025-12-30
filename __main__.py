import sys
import traceback
from PyQt5 import QtCore  # 导入 QtCore 模块
from PyQt5.QtWidgets import QMainWindow, QApplication
from PyQt5.QtCore import QTimer, QDateTime
from views.mainWindow import Ui_MainWindow

# 注意：如果 VisionHandler 内部有死循环或直接修改 UI，仍可能导致闪退
from Function.vision_handler import VisionHandler
from data_test import MockDataGenerator

# 导入逻辑模块
from modules.vision_page import VisionPage
from modules.data_page import DataPage


def load_global_style(app):
    """全局加载QSS"""
    try:
        with open("styles/industrial_light.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("警告: 未找到QSS文件，将使用默认样式")


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)

        # 1. 实例化子页面逻辑类
        self.vision_page_logic = VisionPage(self.page_11)
        self.data_page_logic = DataPage(self.page_12)

        # 2. 初始化模拟数据生成器
        self.data_simulator = MockDataGenerator()

        # 3. 启动定时器：每5秒生成一条测试数据
        self.test_timer = QTimer(self)
        self.test_timer.timeout.connect(self.update_mock_data)
        self.test_timer.start(5000)

        # 4. 启动全局时间刷新
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.show_current_time)
        self.timer.start(1000)
        self.show_current_time()

        # 5. 初始化后台视觉检测线程
        try:
            # 如果 VisionHandler 导致闪退，通常是因为它内部直接操作了 UI 控件
            # 建议检查 vision_handler.py 是否使用了 pyqtSignal
            self.vision_module = VisionHandler(self)
            self.vision_module.start_detection()
        except Exception as e:
            print(f"视觉模块启动失败: {e}")

        # 6. 导航栏设置
        self.nav_list.currentRowChanged.connect(self.switch_page)
        self.nav_list.setCurrentRow(0)
        self.content_stack.setCurrentIndex(0)

        # 初始化第一页逻辑
        self.vision_page_logic.init_logic()

    def show_current_time(self):
        current_datetime = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
        self.label_time.setText(current_datetime)

    def switch_page(self, index):
        """切换页面路由"""
        self.content_stack.setCurrentIndex(index)
        if index == 0:
            self.vision_page_logic.init_logic()
        elif index == 1:
            self.data_page_logic.init_logic()

    def update_mock_data(self):
        """获取模拟数据并推送到 VisionPage 渲染"""
        try:
            new_data = self.data_simulator.generate_result()
            print(f"DEBUG: 生成新数据成功 -> 车号: {new_data.get('car_id')}")
            self.vision_page_logic.update_ui_results(new_data)
        except Exception as e:
            print(f"更新数据到表格时出错: {e}")
            traceback.print_exc()

    def closeEvent(self, event):
        """关闭窗口时清理资源"""
        try:
            if hasattr(self, 'vision_module') and hasattr(self.vision_module, 'thread'):
                self.vision_module.thread.stop()
        except:
            pass
        event.accept()


if __name__ == "__main__":
    # 修正点：使用 QtCore.Qt 而不是 sys.Qt
    QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    load_global_style(app)

    try:
        window = MainWindow()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        print("程序运行过程中发生致命错误：")
        traceback.print_exc()
        input("按回车键退出...")
from PyQt5.QtWidgets import QWidget

class DataPage(QWidget):
    def __init__(self, ui_container):
        super().__init__()
        # ui_container 传入的是 self.page_12
        self.ui = ui_container

    def init_logic(self):
        """当切换到此页面时执行的初始化，例如从数据库加载最新记录"""
        print("数据分析模块：正在加载历史记录...")
        # self.ui.label_1.setText("数据分析中心 - 正在统计数据...")

    def export_report(self):
        """示例：导出报表的方法"""
        print("正在导出 Excel 报表...")
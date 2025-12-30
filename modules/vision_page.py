# modules/vision_page.py

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import QPixmap, QColor, QBrush

class VisionPage(QtWidgets.QWidget):
    def __init__(self, ui_container):
        super().__init__()
        # ui_container 传入的是 self.page_11
        self.ui = ui_container
        self.page =ui_container

        self.table = self.page.findChild(QtWidgets.QTableWidget, "tableWidget_6")
        self.big_pic_label = self.page.findChild(QtWidgets.QLabel, "label_pic")

        if self.table is None:
            raise RuntimeError("未在 page_11 中找到 tableWidget_6")

    def init_logic(self):
        # 1. 获取水平和垂直表头对象
        h_header = self.table.horizontalHeader()
        v_header = self.table.verticalHeader()

        # 2. 列宽处理：设置为固定或拉伸（这样列宽就不会随内容变动）
        # 模式可以选择 Stretch(拉伸) 或 Fixed(固定)
        h_header.setSectionResizeMode(QtWidgets.QHeaderView.Stretch)

        # 3. 行高处理：关键步骤！设置为根据内容自动调整
        v_header.setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        # 设置默认行高（可选，防止初始太扁）
        v_header.setDefaultSectionSize(40)

        # 4. 其他 UI 细节
        v_header.setVisible(False)  # 隐藏行号，但自适应逻辑依然有效
        self.table.setShowGrid(True)

        print("逻辑已就绪：行高将随图片大小自动撑开，列宽保持固定。")

    def update_ui_results(self, data):
        # self.ui.tableWidget_6.insertRow(0)
        self.table.insertRow(0)

        # 1. 处理文字数据 (注意索引，跳过图片列)
        # 假设：0:时间, 1:照片, 2:台车号, 3:缺失数, 4:面积比, 5:完好度, 6:严重程度
        self.table.setItem(0, 0, QtWidgets.QTableWidgetItem(data.get('time', '')))
        self.table.setItem(0, 2, QtWidgets.QTableWidgetItem(str(data.get('car_id', ''))))
        self.table.setItem(0, 3, QtWidgets.QTableWidgetItem(str(data.get('miss_count', ''))))
        self.table.setItem(0, 4, QtWidgets.QTableWidgetItem(data.get('area_ratio', '')))
        self.table.setItem(0, 5, QtWidgets.QTableWidgetItem(data.get('integrity', '')))

        # 严重程度带颜色逻辑
        severity_item = QtWidgets.QTableWidgetItem(data.get('severity', ''))
        if '严重' in data.get('severity', ''):
            severity_item.setForeground(QtGui.QBrush(QtGui.QColor("#FF4D4D")))
        self.table.setItem(0, 6, severity_item)

        # 2. 核心：在表格第 2 列 (索引1) 插入图片
        if 'image_path' in data:
            img_label = QtWidgets.QLabel()
            path = data['image_path']
            pix = QtGui.QPixmap(data['image_path'])

            # 1. 创建一个小 Label 显示在表格单元格里
            img_label = QtWidgets.QLabel()
            img_label.setPixmap(pix.scaledToWidth(80, QtCore.Qt.SmoothTransformation))
            img_label.setAlignment(QtCore.Qt.AlignCenter)
            # 2. 设置光标样式，提示用户可以点击
            img_label.setCursor(QtCore.Qt.PointingHandCursor)
            # 3. 绑定点击事件 (使用 lambda 传递当前图片的路径)
            img_label.mousePressEvent = lambda event, p=path: self.show_preview(p)
            self.table.setCellWidget(0, 1, img_label)

    def show_preview(self, image_path):
        """弹出或在指定区域显示预览图"""
        pix = QtGui.QPixmap(image_path)
        if pix.isNull():
            return

        # 弹出一个独立的预览对话框（可选）
        preview_dialog = QtWidgets.QDialog(self)
        preview_dialog.setWindowTitle("图片预览")
        layout = QtWidgets.QVBoxLayout()
        lab = QtWidgets.QLabel()
        # 限制预览窗最大尺寸为 800x600
        lab.setPixmap(pix.scaled(800, 600, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        layout.addWidget(lab)
        preview_dialog.setLayout(layout)
        preview_dialog.exec_()
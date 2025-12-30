# data_test.py
import random
from PyQt5.QtCore import QDateTime

class MockDataGenerator:
    """模拟算法后台生成检测结果的类"""
    def __init__(self):
        # 预设一些模拟数据源
        self.car_ids = [f"T-{i:03d}" for i in range(1, 100)]
        self.severities = ["正常", "一般", "严重预警"]
        # 请确保该路径下有一张真实图片，否则界面图片位会留黑
        self.test_image_path = r"C:\Users\Admin\Desktop\2.png"

    def generate_result(self):
        """生成一包符合 VisionPage 要求的 data 字典"""

        # 模拟计算逻辑
        miss_count = random.randint(0, 10)
        area_ratio = round(random.uniform(0, 30), 2)
        integrity = 100 - area_ratio

        # 根据数值自动判定严重程度
        if miss_count > 7 or area_ratio > 20:
            severity = "严重预警"
        elif miss_count > 3:
            severity = "一般"
        else:
            severity = "正常"

        # 构造最终发送给 UI 的字典
        data = {
            'time': QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss"),
            'image_path': self.test_image_path,
            'car_id': random.choice(self.car_ids),
            'miss_count': miss_count,
            'area_ratio': f"{area_ratio}%",
            'integrity': f"{integrity}%",
            'severity': severity
        }

        return data


# 如果直接运行此脚本，可以用来打印测试
if __name__ == "__main__":
    generator = MockDataGenerator()
    for _ in range(3):
        print(generator.generate_result())
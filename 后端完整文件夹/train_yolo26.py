
from ultralytics import YOLO
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei']  # 优先使用系统中文字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
# 加载上次中断的权重
model = YOLO("runs/detect/exp/weights/last.pt")

#dir runs\detect\

# 必须加上这一行，解决 Windows 多进程问题
if __name__ == '__main__':
    # 加载断点权重
    model = YOLO("runs/detect/yolov26_strawberry/weights/last.pt")
    
    # 继续训练，参数和之前保持一致
    results = model.train(
        data="data.yaml",
        epochs=50,
        imgsz=640,
        batch=16,
        exist_ok=True
    )

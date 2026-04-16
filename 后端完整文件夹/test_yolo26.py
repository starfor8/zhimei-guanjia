from ultralytics import YOLO

# 直接加载本地完整文件
model = YOLO("yolo26s.pt")

# 测试推理
results = model.predict(
    source="https://ultralytics.com/images/bus.jpg",
    save=True,
    conf=0.5
)

print("✅ 识别成功！")
for r in results:
    for box in r.boxes:
        cls = model.names[int(box.cls)]
        conf = float(box.conf)
        print(f"类别: {cls}, 置信度: {conf:.2f}")
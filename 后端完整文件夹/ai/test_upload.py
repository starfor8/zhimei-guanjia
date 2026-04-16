import requests

# 你的AI接口地址
url = "http://127.0.0.1:5000/detect"

# 你已经有的图片路径（直接用你给我的！）
image_path = r"D:\D\草莓病害AI接口\微信图片_20260407202006_437_3.jpg"

# 上传图片
with open(image_path, "rb") as f:
    files = {"image": f}
    response = requests.post(url, files=files)

# 打印识别结果
print("✅ 上传成功！")
print("===== 草莓病害AI识别结果 =====")
print(response.json())
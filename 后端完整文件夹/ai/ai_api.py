from flask import Flask, request, jsonify
import json
import os
from ultralytics import YOLO
from flask_cors import CORS
from openai import OpenAI

app = Flask(__name__)
CORS(app)

# ===================== 路径配置 =====================
model_path = r"C:\ai_data_analyzer\best.pt"
disease_db_path = r"C:\ai_data_analyzer\ai\disease_db.json"

# ===================== DeepSeek API 配置 =====================
DEEPSEEK_API_KEY = "sk-1af16c475f5f4913a888c1dc96d96c5a"
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

# 加载病害库
try:
    with open(disease_db_path, "r", encoding="utf-8") as f:
        disease_db = json.load(f)
    print("✅ 病害知识库加载成功")
except:
    disease_db = []

# 加载YOLO
try:
    model = YOLO(model_path)
    print("✅ YOLO模型加载成功")
except:
    print("❌ YOLO加载失败")
    exit()

# ===================== AI回答（严格控制表格输出） =====================
def get_ai_answer(prompt):
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {
                    "role": "system",
                    "content": """你是专业草莓种植与病害防治专家。
严格遵守以下规则：
1. 只讲专业知识，不闲聊，不做多余解释，只给答案
2. 不使用任何emoji、表情符号、#、*、-、=等无关符号
3. 所有回答必须以标准Markdown表格形式输出，结构清晰
4. 只回答草莓病害、防治、种植相关问题
5. 无关问题直接回复：抱歉，仅提供草莓病害相关专业解答
6. 表格必须包含对应模块，无冗余内容"""
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=2048,
            timeout=30
        )
        return response.choices[0].message.content

    except Exception as e:
        print(f"DeepSeek API 错误: {e}")
        return "AI服务暂时不可用，请稍后重试。"

# ===================== 统一AI接口 =====================
@app.route("/ai_advice", methods=["POST"])
def ai_advice():
    data = request.get_json()

    question = data.get("question", "")
    if question:
        prompt = f"""
用户问题：{question}
请以标准Markdown表格形式输出专业解答，只讲知识，不闲聊，无多余内容。
"""
        advice = get_ai_answer(prompt)
        return jsonify({"advice": advice})

    disease = data.get("disease", "")
    level = data.get("level", "")
    if not disease or not level:
        return jsonify({"advice": "请选择病害和等级"})

    prompt = f"""
病害名称：{disease}
发病等级：{level}
请以标准Markdown表格形式输出以下内容，表格列名为：模块、详细说明：
1. 典型症状
2. 发病原因
3. 易发环境
4. 农业防治措施
5. 药剂防治（药名+稀释倍数+用法）
6. 注意事项（安全间隔期、配伍禁忌、使用时机）

严格遵守规则：只讲专业知识，不闲聊，不解释，表格格式标准，无多余符号。
"""
    advice = get_ai_answer(prompt)
    return jsonify({"advice": advice})

# ===================== 图片检测接口 =====================
@app.route("/detect", methods=["POST"])
def detect():
    file = request.files.get("image")
    if not file:
        return jsonify({"msg": "请上传图片"}), 400

    temp_img = "temp.jpg"
    file.save(temp_img)
    disease, level = predict_disease(temp_img)
    os.remove(temp_img)

    return jsonify({
        "disease": disease,
        "level": level
    })

def predict_disease(img_path):
    results = model(img_path, verbose=False)
    if len(results[0].boxes) == 0:
        return "未检测到病害", "无"

    box = results[0].boxes[0]
    disease = results[0].names[int(box.cls[0].item())]
    conf = box.conf[0].item()

    if conf < 0.5:
        level = "轻度"
    elif conf < 0.8:
        level = "中度"
    else:
        level = "重度"

    return disease, level

if __name__ == "__main__":
    print("🚀 草莓AI系统（DeepSeek大模型）启动成功！")
    app.run(host="0.0.0.0", port=5000, debug=True)
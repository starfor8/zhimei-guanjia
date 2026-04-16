from flask import Flask, request, make_response
import pandas as pd
import os
import json
import requests
from datetime import datetime

# ==============================================
# 初始化 & 中文配置
# ==============================================
app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
app.config['JSONIFY_MIMETYPE'] = 'application/json; charset=utf-8'

# 上传文件夹
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# 严重程度映射
SEVERITY_MAP = {"轻度": 1, "中度": 2, "重度": 3}

# ==============================================
# DeepSeek 配置（把这里换成你的API Key）
# ==============================================
DEEPSEEK_API_KEY = "sk-1af16c475f5f4913a888c1dc96d96c5a"
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"

# ==============================================
# 统一中文JSON返回
# ==============================================
def json_response(data, code=200):
    response = make_response(
        json.dumps(data, ensure_ascii=False, indent=2, default=str)
    )
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    return response, code

# ==============================================
# 1. 首页
# ==============================================
@app.route("/", methods=["GET"])
def index():
    return json_response({
        "code": 200,
        "msg": "智莓管家后端运行成功",
        "tips": "已支持：上传CSV + 统计分析 + DeepSeek AI智能诊断"
    })

# ==============================================
# 2. 单文件上传
# ==============================================
@app.route("/api/upload/csv", methods=["POST"])
def upload_csv():
    if "file" not in request.files:
        return json_response({"code":400,"msg":"未上传文件"},400)
    file = request.files["file"]
    if file.filename == "":
        return json_response({"code":400,"msg":"文件名为空"},400)
    if not file.filename.endswith(".csv"):
        return json_response({"code":400,"msg":"仅支持CSV"},400)

    path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(path)
    return json_response({
        "code":200,
        "msg":"上传成功",
        "file":file.filename
    })

# ==============================================
# 3. 批量上传
# ==============================================
@app.route("/api/upload/batch", methods=["POST"])
def upload_batch():
    if "files" not in request.files:
        return json_response({"code":400,"msg":"未上传文件"},400)
    files = request.files.getlist("files")
    success = []
    for f in files:
        if f.filename.endswith(".csv"):
            path = os.path.join(app.config["UPLOAD_FOLDER"], f.filename)
            f.save(path)
            success.append(f.filename)
    return json_response({
        "code":200,
        "msg":f"成功上传{len(success)}个文件",
        "files":success
    })

# ==============================================
# 4. 病害类型统计
# ==============================================
@app.route("/api/stats/type", methods=["GET"])
def stats_type():
    df_list = []
    for f in os.listdir(UPLOAD_FOLDER):
        if f.endswith(".csv"):
            try:
                df = pd.read_csv(os.path.join(UPLOAD_FOLDER, f))
                req = ["date","region","disease","count","severity","temperature","humidity"]
                if all(c in df.columns for c in req):
                    df_list.append(df)
            except:
                pass
    if not df_list:
        return json_response({"code":400,"msg":"无有效数据"},400)
    df = pd.concat(df_list, ignore_index=True)
    df["severity_num"] = df["severity"].map(SEVERITY_MAP).fillna(1)
    stat = df.groupby("disease").agg({
        "count":"sum",
        "severity_num":"mean",
        "temperature":"mean",
        "humidity":"mean"
    }).reset_index()
    stat["level"] = stat["severity_num"].apply(lambda x:
        "轻度为主" if x<1.5 else "中度为主" if x<2.5 else "重度为主"
    )
    stat.columns = ["病害名","总数量","严重指数","平均温度","平均湿度","发生程度"]
    return json_response({
        "code":200,"msg":"统计成功","data":stat.to_dict("records")
    })

# ==============================================
# 5. 日期趋势
# ==============================================
@app.route("/api/stats/date", methods=["GET"])
def stats_date():
    df_list = []
    for f in os.listdir(UPLOAD_FOLDER):
        if f.endswith(".csv"):
            try:
                df = pd.read_csv(os.path.join(UPLOAD_FOLDER, f))
                req = ["date","region","disease","count","severity","temperature","humidity"]
                if all(c in df.columns for c in req):
                    df["date"] = pd.to_datetime(df["date"], errors="coerce")
                    df = df.dropna(subset=["date"])
                    df_list.append(df)
            except:
                pass
    if not df_list:
        return json_response({"code":400,"msg":"无有效数据"},400)
    df = pd.concat(df_list, ignore_index=True)
    df["severity_num"] = df["severity"].map(SEVERITY_MAP).fillna(1)
    stat = df.groupby(df["date"].dt.date).agg({
        "count":"sum",
        "severity_num":"mean",
        "temperature":"mean",
        "humidity":"mean"
    }).reset_index()
    stat.columns = ["日期","总数量","严重指数","平均温度","平均湿度"]
    stat["日期"] = stat["日期"].astype(str)
    return json_response({
        "code":200,"msg":"统计成功","data":stat.to_dict("records")
    })

# ==============================================
# 6. 区域统计
# ==============================================
@app.route("/api/stats/region", methods=["GET"])
def stats_region():
    df_list = []
    for f in os.listdir(UPLOAD_FOLDER):
        if f.endswith(".csv"):
            try:
                df = pd.read_csv(os.path.join(UPLOAD_FOLDER, f))
                req = ["date","region","disease","count","severity","temperature","humidity"]
                if all(c in df.columns for c in req):
                    df_list.append(df)
            except:
                pass
    if not df_list:
        return json_response({"code":400,"msg":"无有效数据"},400)
    df = pd.concat(df_list, ignore_index=True)
    df["severity_num"] = df["severity"].map(SEVERITY_MAP).fillna(1)
    stat = df.groupby("region").agg({
        "count":"sum",
        "severity_num":"mean",
        "temperature":"mean",
        "humidity":"mean"
    }).reset_index()
    stat["level"] = stat["severity_num"].apply(lambda x:
        "轻度为主" if x<1.5 else "中度为主" if x<2.5 else "重度为主"
    )
    stat.columns = ["区域","总数量","严重指数","平均温度","平均湿度","发生程度"]
    return json_response({
        "code":200,"msg":"统计成功","data":stat.to_dict("records")
    })

# ==============================================
# 7. DeepSeek 超级AI智能诊断（你要的版本）
# ==============================================
# ==============================================
# 7. DeepSeek 超级AI智能诊断（超时修复版）
# ==============================================
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 配置会话 + 重试机制
session = requests.Session()
retry_strategy = Retry(
    total=3,  # 最多重试3次
    backoff_factor=1,  # 重试间隔1s
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["POST"]
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)

@app.route("/api/ai/deepseek", methods=["GET"])
def ai_deepseek():
    df_list = []
    for f in os.listdir(UPLOAD_FOLDER):
        if f.endswith(".csv"):
            try:
                df = pd.read_csv(os.path.join(UPLOAD_FOLDER, f))
                req = ["date","region","disease","count","severity","temperature","humidity"]
                if all(c in df.columns for c in req):
                    df_list.append(df)
            except:
                pass
    if not df_list:
        return json_response({"code":400,"msg":"请先上传CSV数据"},400)

    df = pd.concat(df_list, ignore_index=True)
    df["severity_num"] = df["severity"].map(SEVERITY_MAP).fillna(1)

    # 汇总数据给AI
    main = df["disease"].value_counts().idxmax()
    total = df["count"].sum()
    avg_temp = df["temperature"].mean()
    avg_humid = df["humidity"].mean()
    avg_level = df["severity_num"].mean()

    # 构造病害概览
    overview = f"""
草莓病害监测数据概览：
- 主要病害：{main}
- 总发生量：{total}
- 平均温度：{avg_temp:.1f}℃
- 平均湿度：{avg_humid:.1f}%
- 整体严重程度：{avg_level:.1f}（1轻度/2中度/3重度）
    """

    # 给DeepSeek的专业prompt
    prompt = f"""
你是国家级草莓种植与植保专家，根据以下大棚监测数据，给出专业、可落地、详细的防控方案。

监测数据：
{overview}

要求：
1. 专业、科学、农业规范
2. 给出具体用药、管理、环境调控
3. 分点说明，清晰易懂
4. 语言正式，适合项目展示与农户使用
5. 不要多余废话，直接给方案
"""

    # 请求DeepSeek（延长超时到30s，用带重试的session）
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }

    try:
        # 用session.post，超时30s
        resp = session.post(DEEPSEEK_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        result = resp.json()
        advice = result["choices"][0]["message"]["content"]

        return json_response({
            "code": 200,
            "msg": "DeepSeek AI 智能诊断完成",
            "data": {
                "主要病害": main,
                "总数量": int(total),
                "平均温度": round(avg_temp,1),
                "平均湿度": round(avg_humid,1),
                "严重指数": round(avg_level,2),
                "AI专家建议": advice
            }
        })
    except Exception as e:
        return json_response({
            "code": 500,
            "msg": "AI调用失败，请检查网络或稍后重试",
            "error": str(e)
        }, 500)
# ==============================================
# 启动
# ==============================================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
 
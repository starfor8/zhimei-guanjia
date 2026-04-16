from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image
import io
import os
import uuid
import sqlite3
from datetime import datetime
import uvicorn
import asyncio
from typing import List
import requests  # 我帮你加好了

# 1. 初始化FastAPI应用
app = FastAPI(
    title="草莓病害检测接口",
    description="使用YOLO进行草莓病害识别，支持前端上传图片调用（新增批量上传）",
    version="3.1"
)

# 2. 解决跨域问题（前端必须配置）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. 加载模型
model = YOLO("best.pt")

# 4. 全局状态（日志、可视化）
train_status = {
    "running": False,
    "progress": 0.0,
    "current_epoch": 0,
    "total_epochs": 0,
    "loss": {},
    "metrics": {},
    "log_lines": []
}

def add_log(msg):
    train_status["log_lines"].append(msg)
    if len(train_status["log_lines"]) > 200:
        train_status["log_lines"] = train_status["log_lines"][-200:]

# 5. 数据库初始化（历史记录）
DB_PATH = "history.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS detect_history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  filename TEXT,
                  disease_type TEXT,
                  confidence REAL,
                  level TEXT,
                  created_at TEXT)''')
    conn.commit()
    conn.close()

init_db()

def save_detect_history(filename, disease_type, confidence, level):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO detect_history
                 (filename, disease_type, confidence, level, created_at)
                 VALUES (?,?,?,?,?)''',
              (filename, disease_type, confidence, level, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_detect_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM detect_history ORDER BY id DESC LIMIT 100")
    rows = c.fetchall()
    conn.close()
    return [
        {"id": r[0], "filename": r[1], "disease_type": r[2],
         "confidence": r[3], "level": r[4], "time": r[5]}
        for r in rows
    ]

# 6. 病害等级判定
def get_disease_level(confidence: float) -> str:
    if confidence >= 0.9:
        return "重度"
    elif 0.7 <= confidence < 0.9:
        return "中度"
    else:
        return "轻度"

# 7. 提取公共检测逻辑（单图检测，供单图/批量接口复用）
async def single_image_detect(file: UploadFile) -> dict:
    allowed_ext = ["jpg", "jpeg", "png"]
    file_ext = file.filename.split(".")[-1].lower()
    if file_ext not in allowed_ext:
        return {"status": "error", "detail": f"仅支持{allowed_ext}格式", "filename": file.filename}

    img_bytes = await file.read()
    if len(img_bytes) > 10 * 1024 * 1024:
        return {"status": "error", "detail": "图片不能超过10MB", "filename": file.filename}

    try:
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        w, h = img.size
        if w < 224 or h < 224 or w > 4096 or h > 4096:
            return {"status": "error", "detail": "图片尺寸不符合要求", "filename": file.filename}
    except:
        return {"status": "error", "detail": "图片无法识别或已损坏", "filename": file.filename}

    try:
        results = model(img, conf=0.5, iou=0.6)
        detect_result = []
        best_type = "未识别"
        best_conf = 0.0
        best_level = "无"

        for res in results[0].boxes:
            conf = float(res.conf)
            dtype = model.names[int(res.cls)]
            level = get_disease_level(conf)
            detect_result.append({
                "disease_type": dtype,
                "confidence": round(float(res.conf), 3),
                "bbox": [round(float(x), 2) for x in res.xyxy[0]],
                "level": level
            })
            if conf > best_conf:
                best_conf = conf
                best_type = dtype
                best_level = level

        save_detect_history(file.filename, best_type, round(best_conf, 3), best_level)

        return {
            "status": "success",
            "filename": file.filename,
            "data": detect_result
        }
    except Exception as e:
        return {"status": "error", "detail": f"识别失败：{str(e)}", "filename": file.filename}

# ====================== 新闻接口（我帮你加好了） ======================
@app.get("/api/news")
def get_agri_news():
    try:
        url = "https://api.qq.com/sosoapi_news?apikey=demo&cid=农业"
        res = requests.get(url, timeout=3)
        data = res.json()
        return {"code": 200, "data": data.get("data", [])}
    except:
        return {"code": 200, "data": []}

# ====================== 原有接口 ======================
@app.get("/health", summary="服务健康状态检查")
async def health_check():
    return {"code": 200, "msg": "服务正常运行", "status": "online"}

@app.post("/detect/strawberry", summary="上传图片识别草莓病害（单图）")
async def detect_strawberry_disease(file: UploadFile = File(...)):
    result = await single_image_detect(file)
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["detail"])
    return {
        "code": 200,
        "msg": "识别成功",
        "data": result["data"],
        "filename": result["filename"]
    }

# ====================== 【已修复乱码】批量上传接口 ======================
@app.post("/detect/strawberry/batch", summary="批量上传图片识别草莓病害")
async def batch_detect_strawberry_disease(files: List[UploadFile] = File(..., description="批量上传图片")):
    if len(files) == 0:
        raise HTTPException(status_code=400, detail="请选择至少一张图片")
    if len(files) > 50:
        raise HTTPException(status_code=400, detail="单次批量上传不超过50张图片")

    batch_result = {
        "success_count": 0,
        "fail_count": 0,
        "success_list": [],
        "fail_list": []
    }

    for file in files:
        res = await single_image_detect(file)
        if res["status"] == "success":
            batch_result["success_count"] += 1
            batch_result["success_list"].append({
                "filename": res["filename"],
                "data": res["data"]
            })
        else:
            batch_result["fail_count"] += 1
            batch_result["fail_list"].append({
                "filename": res["filename"],
                "detail": res["detail"]
            })

    add_log(f"批量检测完成：共{len(files)}张，成功{batch_result['success_count']}张，失败{batch_result['fail_count']}张")

    return {
        "code": 200,
        "msg": f"批量识别完成，共处理{len(files)}张图片",
        "data": batch_result
    }

# ====================== 历史记录 ======================
@app.get("/history/detect", summary="获取检测历史")
async def history_detect():
    return {"code": 200, "data": get_detect_history()}

@app.get("/visual", summary="可视化图表数据")
async def visual_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT confidence, created_at, disease_type FROM detect_history ORDER BY created_at ASC")
    rows = c.fetchall()
    conn.close()

    records = []
    for idx, (conf, create_time, disease_type) in enumerate(rows, 1):
        records.append({
            "detect_id": idx,
            "time": create_time,
            "confidence": conf,
            "disease_type": disease_type,
            "loss": 1.0 - conf if conf > 0 else 1.0,
            "progress": min(100.0, idx * 2)
        })

    return {
        "code": 200,
        "data": {
            "records": records
        }
    }

@app.get("/logs", summary="实时日志")
async def get_logs():
    return {"code": 200, "logs": train_status["log_lines"]}

#@app.websocket("/ws")
#async def websocket_endpoint(ws: WebSocket):
 #   await ws.accept()
  #  try:
   #     while True:
    #        await asyncio.sleep(0.5)
    #except WebSocketDisconnect:
     #   pass

# ====================== 启动 ======================
if __name__ == "__main__":
    uvicorn.run("detect_api:app", host="0.0.0.0", port=8888, reload=True)
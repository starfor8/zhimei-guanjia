import os
import requests
from dotenv import load_dotenv
from .prompt import format_prompt
from .offline_advice import get_offline_advice

# 加载环境变量
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
AI_TIMEOUT = int(os.getenv("AI_TIMEOUT", 30))

def get_ai_advice(stat_data, disease_type="default"):
    try:
        prompt = format_prompt(stat_data)
        # DeepSeek API 调用
        url = f"{DEEPSEEK_BASE_URL}/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
        }
        data = {
            "model": "deepseek-chat",  # DeepSeek 对话模型
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        response = requests.post(url, headers=headers, json=data, timeout=AI_TIMEOUT)
        response.raise_for_status()  # 抛出HTTP错误
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"DeepSeek API 异常，切换离线模式: {e}")
        return get_offline_advice(disease_type)
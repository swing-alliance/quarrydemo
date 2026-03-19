import base64
import json
import os
import sys
from openai import OpenAI
base_dir = os.path.dirname(os.path.abspath(__file__))

# 强制设置控制台输出为 UTF-8
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')

def check_mine_compliance(image_path):
    client = OpenAI(api_key="sk-c2896cff5333441da18ba5fe387ff3", base_url="https://api.openai.com/v1")

    # 路径检查：先判断文件到底在不在
    if not os.path.exists(image_path):
        return {"is_safe": False, "reason": f"找不到文件: {image_path}"}

    ext = os.path.splitext(image_path)[1].lower().replace(".", "")
    mime_type = "image/jpeg" if ext in ["jpg", "jpeg"] else f"image/{ext}"

    try:
        with open(image_path, "rb") as f:
            base64_img = base64.b64encode(f.read()).decode('utf-8')

        prompt = "请分析矿山图片并判断合规性。严格按以下 JSON 格式回复：{\"is_safe\": true/false, \"reason\": \"详细理由\"}"

        response = client.chat.completions.create(
            model="gpt-4o-mini", 
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_img}"}}
                ]
            }],
            response_format={"type": "json_object"} 
        )
        
        return json.loads(response.choices[0].message.content)

    except Exception as e:
        # 打印原始错误类名，避免编码崩溃
        print(f"发生异常: {type(e).__name__} - {e}")
        return {"is_safe": False, "reason": f"系统错误: {type(e).__name__}"}

if __name__ == "__main__":
    # 使用 r 前缀确保路径原始性
    img_path = r"A:\projects\quarry\static\uploads\1_2026-03-19_屏幕截图 2025-11-30 163213.png"
    print(check_mine_compliance(img_path))
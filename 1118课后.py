import requests
import json

from requests.utils import stream_decode_response_unicode

def call_zhipu_api(messages, model="glm-4-flash"):
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    headers = {
        "Authorization": "7cb17d55d76949e8a1bbc0543bb9e2da.ZGPoSZ9wzGNMLcUJ",
        "Content-Type": "application/json"
    }

    data = {
        "model": model,
        "messages": messages,
        "temperature": 0.5   
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API调用失败: {response.status_code}, {response.text}")

# 多轮对话循环，直到用户输入 '再见' 结束
while True:  # 表示“当条件为真时一直循环”。由于 True 永远为真，这个循环会一直运行，直到遇到 break 才会停止。
    user_input = input("请输入你要说的话：")
    role_system = "你所有的回答都要扮演成一个精神病患者，每次说话结尾加上嘻嘻嘻。当我对你表达结束对话的意图时，你只回复我“再见”，不要有其他任何回答。"
    messages = [
        {"role": "system", "content": role_system},
        {"role": "user", "content": user_input}
    ]
    result = call_zhipu_api(messages)
    reply = result['choices'][0]['message']['content']
    print(reply)
    if reply == "再见":
        print("对话结束。")
        break
from logging import RootLogger
import requests
import json

def call_zhipu_api(messages, model="glm-4.6"):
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

role_system ="你是一个精神病患者，所有回答开头和结尾都要带上嘻嘻嘻嘻嘻"

# 使用示例
messages = [
    {"role": "system", "content": role_system},
    {"role": "user", "content": "你好，介绍一下自己"}
]

result = call_zhipu_api(messages)
print(result['choices'][0]['message']['content'])
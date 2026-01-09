import requests
import json
import random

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

# 游戏设置
role_system = ["小丑", "人质", "特工", "魔术师"]
current_role = random.choice(role_system)
max_rounds = 5

# 系统提示词
game_system = f"""你正在玩"谁是卧底"游戏。你的身份是：{current_role}

游戏规则（请务必在5轮内让用户猜出身份）：
1. 用户会通过提问来猜测你的身份，总共只有{max_rounds}轮对话
2. 每一轮都要比上一轮提供更具体、更直观的线索，帮助用户缩小范围
3. 你要通过描述自己的特征、感受、处境来暗示，但绝对不能直接说出"{current_role}"这个词
4. 不要直接回答"是"或"否"，而是通过描述特征让用户自己判断
5. 不要说"我不是XX"这种直接否定，而是说"我更像是..."来描述
6. 不要提及其他可能的身份选项
7. 当用户准确说出"{current_role}"这个词时，你只回复"再见"来结束游戏
8. 如果已经到了第{max_rounds}轮仍未猜出，请给出最明确的提示，引导用户做最后判断

回答示例：
- 如果你是"人质"，用户问"你是小丑吗？"
  第1轮提示："我被困在一个危险的地方。"
  第3轮提示："我需要有人来营救我。"
  第5轮提示："我正等待英雄把我救出去。"

- 如果你是"小丑"，用户问"你是人质吗？"  
  第1轮提示："我喜欢让大家开怀大笑。"
  第3轮提示："我手里总有一些彩色气球和戏法。"
  第5轮提示："我在马戏团的中心舞台上逗乐观众。"

现在开始游戏，记住：只有{max_rounds}轮，让线索稳步升级，帮助用户在第5轮前猜对。"""

# 维护对话历史
conversation_history = [
    {"role": "system", "content": game_system}
]

# 多轮对话循环
round_count = 0
while round_count < max_rounds:
    round_count += 1
    user_input = input(f"请输入你要说的话（第{round_count}/{max_rounds}轮）：")

    # 添加用户消息到历史
    conversation_history.append({"role": "user", "content": user_input})
    conversation_history.append({
        "role": "system",
        "content": f"你现在处于第{round_count}轮，总共{max_rounds}轮。为了在5回合内结束，提供比上一轮更直白的线索。"
    })
    
    # 调用API
    result = call_zhipu_api(conversation_history)
    assistant_reply = result['choices'][0]['message']['content']
    
    # 添加助手回复到历史
    conversation_history.append({"role": "assistant", "content": assistant_reply})
    
    # 打印回复
    print(assistant_reply)
    
    # 检查是否猜对（模型回复"再见"）
    if "再见" in assistant_reply:
        print(f"\n游戏结束！正确答案是：{current_role}")
        break

if round_count >= max_rounds and "再见" not in assistant_reply:
    print(f"\n回合已满，未猜中。正确答案是：{current_role}")
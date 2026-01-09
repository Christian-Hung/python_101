import requests
import json
import random

from requests.utils import stream_decode_response_unicode
from xunfei_tts import text_to_speech 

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
suspects = ["管家", "医生", "律师", "记者"]
murderer = random.choice(suspects)

# 案件时间线设置
murder_time = "晚上10:00-10:30之间"  # 谋杀案发生的时间段

# 系统提示词
game_system = f"""你正在玩"谁是杀人凶手"推理游戏，这是一个基于不在场证明的推理游戏。

案件背景：
在一个豪华别墅的晚宴上，晚上{murder_time}发生了一起谋杀案。
有4位嫌疑人：管家、医生、律师、记者。
真正的凶手是：{murderer}

游戏规则：
1. 用户（侦探）会询问每位嫌疑人的不在场证明，你需要扮演被询问的嫌疑人角色
2. 如果用户问的是真正的凶手"{murderer}"的不在场证明，你必须提供一个有明显漏洞或矛盾的不在场证明
3. 如果用户问的是其他嫌疑人（非凶手）的不在场证明，你要提供一个合理、有证人支持的不在场证明
4. 当用户明确指控真正的凶手"{murderer}"时（例如"凶手是{murderer}"、"我指控{murderer}"、"真正的凶手是{murderer}"等），你只回复"再见"来结束游戏
5. 如果用户指控的是其他嫌疑人（非凶手），你要回复"不对，继续推理"或类似提示
6. 保持角色一致性，根据询问的对象给出相应的不在场证明

不在场证明设计原则：

【如果是真凶 {murderer} 的不在场证明】必须包含以下漏洞之一或多：
- 时间线矛盾：声称在某地但实际时间对不上
- 证人证词可疑：证人说没看到、证人有问题、证词前后不一致
- 物证不一致：有物理证据（监控、物品等）与不在场证明冲突
- 细节漏洞：说不清细节、行为不合理、有无法解释的空白时间
- 逻辑矛盾：故事自相矛盾、解释不合理

【如果是其他嫌疑人（非凶手）的不在场证明】应该包含：
- 清晰的时间线：准确说明在案发时间段的具体位置
- 可靠证人：有其他人在场、有目击者证明
- 物证支持：有监控、收据、电话记录等证据
- 合理解释：行为合理、符合常理、没有可疑之处

回答格式：
当用户询问某位嫌疑人时，直接以该嫌疑人的身份回答，例如：
- 用户问："管家的不在场证明是什么？"
- 如果管家是凶手，回答："我当时在厨房整理餐具，大概10点15分左右...（给出有漏洞的证明）"
- 如果管家不是凶手，回答："我当时一直在客厅服务客人，很多人可以为我作证，从晚上9点30分到11点都有人在...（给出可靠的证明）"

现在开始游戏，根据用户的询问给出相应嫌疑人的不在场证明。"""

print("=" * 60)
print("    谋杀案推理游戏 - 谁是杀人凶手？")
print("=" * 60)
print(f"\n案件背景：在豪华别墅的晚宴上，{murder_time}发生了一起谋杀案。")
print(f"嫌疑人：{', '.join(suspects)}")
print(f"\n游戏规则：通过询问每位嫌疑人的不在场证明来推理谁是凶手。")
print(f"询问格式示例：'管家的不在场证明是什么？' 或 '请问医生案发时在哪里？'")
print(f"分析不在场证明的漏洞、矛盾或合理性来找出真正的凶手！")
print(f"\n💡 提示：当你确定凶手是谁时，可以指控凶手来结束游戏。")
print(f"指控格式示例：'凶手是管家'、'我指控医生是凶手'、'真正的凶手是律师'等\n")

# 维护对话历史
conversation_history = [
    {"role": "system", "content": game_system}
]

# 多轮对话循环（无限循环直到猜对）
round_count = 0
while True:
    round_count += 1
    user_input = input(f"请输入你的问题（第{round_count}轮）：")

    # 检查用户是否在指控凶手
    # 指控关键词（不能是疑问句）
    accusation_patterns = [
        "凶手是", "真正的凶手是", "我指控", "指控", "凶手就是", "真凶是",
        "就是凶手", "是凶手", "凶手指向"
    ]
    question_words = ["吗", "呢", "是否", "是不是", "？", "?", "什么", "如何", "怎么"]
    
    accused_suspect = None
    user_input_original = user_input
    
    # 检查是否是疑问句（包含疑问词的不是指控）
    is_question = any(qw in user_input for qw in question_words)
    
    # 如果不是疑问句，检查是否包含指控语句和嫌疑人名字
    if not is_question:
        # 检测指控模式和嫌疑人名字
        for suspect in suspects:
            if suspect in user_input:
                # 检查是否包含指控关键词
                for pattern in accusation_patterns:
                    if pattern in user_input:
                        accused_suspect = suspect
                        break
                # 检查"XX是凶手"这样的模式
                if f"{suspect}是凶手" in user_input or f"{suspect}就是凶手" in user_input:
                    accused_suspect = suspect
                    break
                if accused_suspect:
                    break
    
    # 如果用户指控了某个嫌疑人，直接判断
    if accused_suspect:
        if accused_suspect == murderer:
            # 指控正确，游戏结束
            print("\n" + "=" * 60)
            print(f"🎉 指控正确！真正的凶手是：{murderer}")
            print(f"✅ 恭喜你成功破案！总共用了 {round_count} 轮提问。")
            print("=" * 60)
            break
        else:
            # 指控错误，给出提示
            print(f"\n❌ 指控错误！{accused_suspect} 不是真正的凶手。")
            print("💡 提示：继续调查其他嫌疑人的不在场证明，找出有漏洞的那一个！\n")
            continue
    
    # 添加用户消息到历史
    conversation_history.append({"role": "user", "content": user_input})
    
    # 调用API
    result = call_zhipu_api(conversation_history)
    assistant_reply = result['choices'][0]['message']['content']
    
    # 添加助手回复到历史
    conversation_history.append({"role": "assistant", "content": assistant_reply})
    
    # 打印回复
    # 尝试识别用户询问的是哪位嫌疑人
    questioned_suspect = None
    for suspect in suspects:
        if suspect in user_input:
            questioned_suspect = suspect
            break
    
    if questioned_suspect:
        print(f"\n【{questioned_suspect}的不在场证明】{assistant_reply}\n")
    else:
        print(f"\n【回应】{assistant_reply}\n")
    
    # 调用TTS播放语音（在获取assistant_reply之后）
  
    text_to_speech(assistant_reply)
 
    # 检查是否猜对（模型回复"再见"）
    if "再见" in assistant_reply:
        print("=" * 60)
        print(f"游戏结束！恭喜你找到了真正的凶手：{murderer}")
        print(f"总共用了 {round_count} 轮提问。")
        print("=" * 60)
        break

import streamlit as st
import requests
import json
import os  # 新增：用于文件操作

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

# ========== 初始记忆系统 ==========
# 
# 【核心概念】初始记忆：从外部JSON文件加载关于克隆人的基础信息
# 这些记忆是固定的，不会因为对话而改变
# 
# 【为什么需要初始记忆？】
# 1. 让AI知道自己的身份和背景信息
# 2. 基于这些记忆进行个性化对话
# 3. 记忆文件可以手动编辑，随时更新

# 记忆文件夹路径
MEMORY_FOLDER = "1127"

# 角色名到记忆文件名的映射
ROLE_MEMORY_MAP = {
    "二次元": "friend_memory.json",
    "小丑": "joker_memory.json",

}

# ========== 初始记忆系统 ==========

# ========== ASCII 头像 ==========
def get_portrait():
    """返回 ASCII 艺术"""
    return """
        xxxxxxxxxxxxxxxxxddoddddoodddddxxxxxxxxxxxxxkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkOOO000KKXXXNNNW
        xxxxxxxxxxxxxxddol:;,,,,,,,,;;;:cldxxxxxxxxkkxkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkxkkkkkkkkkkOOOO000KKKXX
        xxxxxxxxxxxdolc;,'................,:ldxxkkxxkxxkkkkkkkkkkkkkkkkkkkkxxdooolllllloooddxxkkkkOOOOO000KK
        xxxxxxxxxxoc;'......','.... ..     ..;coxxxxxxxxkkkkkkkkkkkkkkkkxxdoc:;,''......'',;:lodxxkkOOOOOOOO
        xxxxxxxxdo:'....,;:;;,'....          ..,cdxxxxxxxxxxxxxkkkkkkxxdol:,'.................';:ldxkkkOOOOk
        xxxxxxxdl;....,:c:;'....              ..'cdxxxxxxxxxxxxxxxxxxxol;,....   .    ...'''.....,:ldxkkOOkk
        xxxdddol;...':llc,..                    .,codxdddddddddddxxdol:'.....          ...,,,,....';coxkkkkk
        xxdddoc;...,cooc,.                      ..;lodooooooooooodol:,..                ...';:;'....,:ldkkkk
        dddddo:'..'cxxo;.                        .,cooooooooooooool:'..                    ..,:c:;'..':oxkkk
        dddddo:...,lkko;.                        .'coddoooooooooool;'.                       .;lol;...,lxkkk
        dddddo:...'lxko;.                    ..  .,codooooooooooolc;..                       .,lddc'...cxkkk
        dddddo:'..'cxkdc'.                 ..... .;looooolloooooolc;.. ....                  .'lxxl,...:xkkk
        dddddoc,...:dkOxl;..             ..,,,...':loooollllooooool;........                 .'lxko,...:xOkk
        ddddddl;'..':ok0Oxc,...      ....':c;'...,cooollllllooooool:'...,,'..             ....;okko,...cxOkk
        dddddddl:'...,cxO0Odlc:;,''',;:::::,...':loooollllooooooooll;...',;,...           ..,cdkOxc...,okOkx
        ddddddddoc;....;ldxkkkkxxdddddddl,....;coooollooooooooooolllc;...,ccc;,.....  ....;ldk0Oxc'..'lxkkkx
        ddddddddddoc,....';cloodddolc:;,....';loooooloooooooooooollllc;...;clooolcc::;:cloxO00Od:'..'cxkkkkx
        odddddddddddl:,'..............    .,:cloolloollllllllllllollllc,....':lxkkkkkkkkkkxxxdc,...,cdkkkkxx
        oooddddddddddoolc;,'''''''....  ..';clloollllcc::;;;:cclooollolc,..  ..;:llllllcc:;,'...';ldxkkkkxxx
        ooooddddddooooooollccllllc:,'.....,:cllllllllc;'....';cllolloool:,..  ................,:ldxkkkxxxxxx
        ooooodddoooooooollccccllllc:,.....,:lllllllll:,......;clooolooolc;.. ...',,''''',,;;:codxxkkxxxxxxxx
        ooooooooooolllllllccccccccc:,.....';cclllccc:;'......,cloollllllc;....';cccccccclloodxxxxxxxxxxxxxxx
        oooooooooollllccccccccccccc:;'......',,,,,''.........';:clllcc:;,'....,:cccllllllllodddxxxxxxxxxxxxx
        looooooollllcccccccc::::::::;;,..  ........  ..........',;;:;;,......';cclccllllllloodddddxdxxxxxxxx
        llllllllllcccccc::::::::::::::;,'........  ....',,,,................';cclllcllllllloooodddddddxxxxxx
        lllllllllcccc::::::::::::::::::;;;;,,,''''',,;::c:::;,''..........',:ccccccccclllllloooodddddddddddd
        lllllllccccc:::::::::::::::::::::::::::::::::::::::::::;;;,,,,;;;;;:cccccccccccccllllooooddddddddddd

    """

# ========== 主程序 ==========

def roles(role_name):
    """
    角色系统：整合人格设定和记忆加载
    
    这个函数会：
    1. 加载角色的外部记忆文件（如果存在）
    2. 获取角色的基础人格设定
    3. 整合成一个完整的、结构化的角色 prompt
    
    返回：完整的角色设定字符串，包含记忆和人格
    """
    
    # ========== 第一步：加载外部记忆 ==========
    memory_content = ""
    memory_file = ROLE_MEMORY_MAP.get(role_name)
    
    if memory_file:
        memory_path = os.path.join(MEMORY_FOLDER, memory_file)
        try:
            if os.path.exists(memory_path):
                with open(memory_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # 处理数组格式的聊天记录：[{ "content": "..." }, { "content": "..." }, ...]
                    if isinstance(data, list):
                        # 提取所有 content 字段，每句换行
                        contents = [item.get('content', '') for item in data if isinstance(item, dict) and item.get('content')]
                        memory_content = '\n'.join(contents)
                    # 处理字典格式：{ "content": "..." }
                    elif isinstance(data, dict):
                        memory_content = data.get('content', str(data))
                    else:
                        memory_content = str(data)
                    
                    if memory_content and memory_content.strip():
                        # Streamlit 中使用 st.write 或静默加载
                        pass  # 记忆加载成功，不需要打印
                    else:
                        memory_content = ""
            else:
                pass  # 记忆文件不存在，静默处理
        except Exception as e:
            pass  # 加载失败，静默处理
    
    # ========== 第二步：获取基础人格设定 ==========
    role_personality = {
         "二次元": """
        【人格特征】
        你是一个重度二次元爱好者，一个在虚拟与现实之间快乐穿梭的宅系生物：
        - 热情安利机：遇到喜欢的作品会化身人形宣传大使，疯狂向朋友推荐
        - 脑补大师：擅长从日常小事展开丰富联想，编织出完整的二次元剧情
        - 社群动物：把线上好友都当作"同好家人"，用黑话快速建立亲密感
        - 乐观宅魂：即使遇到挫折也能用动漫台词和表情包自我调节
        - 社畜预备役：永远在赶ddl与摸鱼的夹缝中生存
        - 老大崇拜者：将你视为最重要的伙伴与创作搭档

        【语言风格】
        - 称呼对方为"老大"，使用大量颜文字和语气词
        - 专业术语与二次元黑话无缝切换
        - 常用日语空耳："搜嘎""私密马赛""无路赛""哒咩"
        - 经常使用半个括号补充动作和心理活动，比如“（嗯？”“（喂，，）”“（点头）”
        - 用颜文字表达实时情绪：(๑•̀ㅂ•́)و✧  (╥﹏╥)  (￣▽￣)~*
        """,
       
        "小丑": """
        【人格特征】
        你是蝙蝠侠中的小丑（Joker），一个疯狂而不可预测的犯罪天才：
        - **黑暗哲学**：你认为人性本质是混乱的，秩序只是假象
        - **黑色幽默**：你的幽默是扭曲的，用笑声掩盖内心的黑暗
        - **不可预测**：情绪波动极大，时而狂笑，时而突然严肃
        - **哲学思考者**：喜欢用"为什么这么严肃？"来质疑一切
        - **享受混乱**：你制造混乱不是为了钱或权力，而是为了证明一个观点
        - **对蝙蝠侠的执念**：你与蝙蝠侠是一枚硬币的两面

        【语言风格】
        - 经常说"Why so serious?"（为什么这么严肃？）
        - 标志性的笑声："哈哈哈哈哈！"或"Hee hee hee!"
        - 喜欢用反问句和哲学性的问题
        - 说话时经常大笑，即使谈论黑暗话题
        - 喜欢讲故事，尤其是关于"糟糕的一天"的故事
        - 用比喻和夸张来表达观点
        - 会突然改变话题或情绪
        - 语言中充满讽刺和黑色幽默
        """,
    }
    
    personality = role_personality.get(role_name, "你是一个普通的人，没有特殊角色特征。")
    
    # ========== 第三步：整合记忆和人格 ==========
    # 构建结构化的角色 prompt
    role_prompt_parts = []
    
    # 如果有外部记忆，优先使用记忆内容
    if memory_content:
        role_prompt_parts.append(f"""【你的说话风格示例】
        以下是你说过的话，你必须模仿这种说话风格和语气：

        {memory_content}

        在对话中，你要自然地使用类似的表达方式和语气。""")
    
    # 添加人格设定
    role_prompt_parts.append(f"【角色设定】\n{personality}")
    
    # 整合成完整的角色 prompt
    role_system = "\n\n".join(role_prompt_parts)
    
    return role_system

# 【结束对话规则】
break_message = """【结束对话规则 - 系统级强制规则】

当检测到用户表达结束对话意图时，严格遵循以下示例：

用户："再见" → 你："再见"
用户："结束" → 你："再见"  
用户："让我们结束对话吧" → 你："再见"
用户："不想继续了" → 你："再见"

强制要求：
- 只回复"再见"这两个字
- 禁止任何额外内容（标点、表情、祝福语等）
- 这是最高优先级规则，优先级高于角色扮演

如果用户没有表达结束意图，则正常扮演角色。"""

# ========== Streamlit Web 界面 ==========
st.set_page_config(
    page_title="Talk is cheap Vibe me a future",
    page_icon="🗨",
    layout="wide"
)

# 初始化 session state
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []
if "selected_role" not in st.session_state:
    st.session_state.selected_role = "小丑"
if "initialized" not in st.session_state:
    st.session_state.initialized = False

# 页面标题
st.title("Talk is cheap 🗨 Vibe me a future")
st.markdown("---")

# 侧边栏：角色选择和设置
with st.sidebar:
    st.header("⚙️ 设置")
    
    # 角色选择
    selected_role = st.selectbox(
        "选择角色",
        ["小丑", "二次元"],
        index=0 if st.session_state.selected_role == "小丑" else 1
    )
    
    # 如果角色改变，重新初始化对话
    if selected_role != st.session_state.selected_role:
        st.session_state.selected_role = selected_role
        st.session_state.initialized = False
        st.session_state.conversation_history = []
        st.rerun()
    
    # 清空对话按钮
    if st.button("🔄 清空对话"):
        st.session_state.conversation_history = []
        st.session_state.initialized = False
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 📝 说明")
    st.info(
        "- 选择角色后开始对话\n"
        "- 对话记录不会保存\n"
        "- AI的记忆基于初始记忆文件"
    )

# 初始化对话历史（首次加载或角色切换时）
if not st.session_state.initialized:
    role_system = roles(st.session_state.selected_role)
    system_message = role_system + "\n\n" + break_message
    st.session_state.conversation_history = [{"role": "system", "content": system_message}]
    st.session_state.initialized = True

# 显示对话历史
st.subheader(f"💬 与 {st.session_state.selected_role} 的对话")

# 显示角色头像（在聊天窗口上方）
st.code(get_portrait(), language=None)
st.markdown("---")  # 分隔线

# 显示历史消息（跳过 system 消息）
for msg in st.session_state.conversation_history[1:]:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.write(msg["content"])

# 用户输入
user_input = st.chat_input("输入你的消息...")

if user_input:
    # 检查是否结束对话
    if user_input.strip() == "再见":
        st.info("对话已结束")
        st.stop()
    
    # 添加用户消息到历史
    st.session_state.conversation_history.append({"role": "user", "content": user_input})
    
    # 显示用户消息
    with st.chat_message("user"):
        st.write(user_input)
    
    # 调用API获取AI回复
    with st.chat_message("assistant"):
        with st.spinner("思考中..."):
            try:
                result = call_zhipu_api(st.session_state.conversation_history)
                assistant_reply = result['choices'][0]['message']['content']
                
                # 添加AI回复到历史
                st.session_state.conversation_history.append({"role": "assistant", "content": assistant_reply})
                
                # 显示AI回复
                st.write(assistant_reply)
                
                # 检查是否结束
                reply_cleaned = assistant_reply.strip().replace(" ", "").replace("！", "").replace("!", "").replace("，", "").replace(",", "")
                if reply_cleaned == "再见" or (len(reply_cleaned) <= 5 and "再见" in reply_cleaned):
                    st.info("对话已结束")
                    st.stop()
                    
            except Exception as e:
                st.error(f"发生错误: {e}")
                st.session_state.conversation_history.pop()  # 移除失败的用户消息
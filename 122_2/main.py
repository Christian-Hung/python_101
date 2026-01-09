"""
Streamlit 应用程序
请使用以下命令运行：
    streamlit run main.py

不要使用 python main.py 直接运行，否则会出现 ScriptRunContext 警告。
"""

import streamlit as st
from roles import get_role_prompt, get_break_rules, get_portrait
from logic import should_exit_by_user, should_exit_by_ai
from chat import chat_once

# ========== Streamlit Web 界面 ==========
# 必须在最前面调用，且只能调用一次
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
    role_system = get_role_prompt(st.session_state.selected_role)
    system_message = role_system + "\n\n" + get_break_rules()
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
    if should_exit_by_user(user_input):
        st.info("对话已结束")
        st.stop()
    
    # 显示用户消息
    with st.chat_message("user"):
        st.write(user_input)
    
    # 调用API获取AI回复
    with st.chat_message("assistant"):
        with st.spinner("思考中..."):
            try:
                role_prompt = get_role_prompt(st.session_state.selected_role)
                assistant_reply = chat_once(st.session_state.conversation_history, user_input, role_prompt)
                
                # 显示AI回复
                st.write(assistant_reply)
                
                # 检查是否结束
                if should_exit_by_ai(assistant_reply):
                    st.info("对话已结束")
                    st.stop()
                    
            except Exception as e:
                st.error(f"发生错误: {e}")
                # 移除失败的用户消息
                if st.session_state.conversation_history and st.session_state.conversation_history[-1]["role"] == "user":
                    st.session_state.conversation_history.pop()

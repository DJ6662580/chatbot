"""
Chatbot App — 基于 Streamlit 的多轮对话 AI 聊天机器人
"""
import streamlit as st
from chatbot import create_client, test_connection, chat_completion, load_from_env

# ---------------------- 页面配置 ----------------------
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_SYSTEM_PROMPT = "你是一个友善、乐于助人的 AI 助手。请用中文回答，回答要清晰、准确、有条理。"


# ---------------------- 初始化会话状态 ----------------------
def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "👋 你好！我是 AI 助手。有什么可以帮你的吗？"}
        ]
    if "chat_client" not in st.session_state:
        st.session_state.chat_client = None
    if "config_valid" not in st.session_state:
        st.session_state.config_valid = False
    if "test_result" not in st.session_state:
        st.session_state.test_result = None


init_state()

# 从 .env 加载默认值
env_config = load_from_env()


# ====================== 侧边栏：产品化控制面板 ======================
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding-bottom: 0.5rem;">
            <h2 style="margin: 0;">⚙️ 控制面板</h2>
            <p style="color: #888; font-size: 0.85rem; margin: 0;">API 配置与管理</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ---------- API 配置区 ----------
    with st.expander("🔑 API 配置", expanded=True):
        api_key = st.text_input(
            "API Key",
            type="password",
            value=env_config["api_key"],
            help="输入你的 API 密钥",
            placeholder="sk-...",
        )
        base_url = st.text_input(
            "Base URL",
            value=env_config["base_url"],
            help="API 服务地址",
            placeholder="https://api.deepseek.com",
        )
        model = st.text_input(
            "Model",
            value=env_config["model"],
            help="模型名称",
            placeholder="deepseek-chat",
        )
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
            help="控制回复的随机性：较低值更确定，较高值更有创意",
        )

    # ---------- 连接测试 ----------
    with st.expander("🔗 连接测试", expanded=False):
        if st.button("🔌 测试连接", use_container_width=True):
            success, msg = test_connection(api_key, base_url, model)
            st.session_state.test_result = (success, msg)

        if st.session_state.test_result:
            success, msg = st.session_state.test_result
            if success:
                st.success(msg)
            else:
                st.error(msg)

    # ---------- 应用配置按钮 ----------
    col1, col2 = st.columns(2)
    with col1:
        apply_btn = st.button("✅ 应用配置", use_container_width=True, type="primary")
    with col2:
        if st.button("🔁 恢复默认", use_container_width=True):
            api_key = env_config["api_key"]
            base_url = env_config["base_url"]
            model = env_config["model"]
            temperature = 0.7
            st.rerun()

    if apply_btn:
        client, err = create_client(api_key, base_url)
        if client is None:
            st.error(f"配置无效：{err}")
            st.session_state.config_valid = False
            st.session_state.chat_client = None
        else:
            st.session_state.chat_client = client
            st.session_state.config_valid = True
            st.success("✅ 配置已应用！")

    # 配置状态指示
    if st.session_state.config_valid:
        st.markdown(
            """
            <div style="background: #d4edda; color: #155724; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.85rem; text-align: center;">
                ✅ 配置已生效
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div style="background: #fff3cd; color: #856404; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.85rem; text-align: center;">
                ⚠️ 尚未应用配置
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # ---------- 系统提示词 ----------
    with st.expander("📝 系统提示词", expanded=False):
        system_prompt = st.text_area(
            "自定义 System Prompt",
            value=DEFAULT_SYSTEM_PROMPT,
            height=150,
            help="设定 AI 的角色和行为方式",
        )

    # ---------- 对话管理 ----------
    with st.expander("💬 对话管理", expanded=False):
        msg_count = len([m for m in st.session_state.messages if m["role"] == "user"])
        st.caption(f"当前对话：{msg_count} 轮")

        if st.button("🗑️ 清空对话", use_container_width=True):
            st.session_state.messages = [
                {"role": "assistant", "content": "👋 你好！我是 AI 助手。有什么可以帮你的吗？"}
            ]
            st.rerun()

        if st.button("📋 复制日志", use_container_width=True):
            log_text = "\n---\n".join(
                [f"{'👤 用户' if m['role']=='user' else '🤖 AI'}:\n{m['content']}"
                 for m in st.session_state.messages]
            )
            st.code(log_text, language="text")

    # ---------- 使用说明 ----------
    with st.expander("📖 使用说明"):
        st.markdown(
            """
            1. 在侧边栏输入 **API Key** 等信息
            2. 点击 **「测试连接」** 验证配置
            3. 点击 **「应用配置」** 生效
            4. 在底部输入框提问即可开始对话

            ---
            **支持配置：**
            - OpenAI / DeepSeek / 通义千问 等
            - 自定义 Base URL 和 Model
            """,
            unsafe_allow_html=True,
        )


# ====================== 主区域：聊天界面 ======================
st.markdown(
    """
    <div style="text-align: center; padding: 0.5rem 0;">
        <h1 style="font-size: 2.2rem; margin: 0;">💬 AI Chatbot</h1>
        <p style="color: #888; margin: 0.2rem 0 0 0;">
            多轮智能对话 · 支持 OpenAI / DeepSeek / 自定义 API
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")

# 聊天消息显示
chat_container = st.container()
with chat_container:
    for msg in st.session_state.messages:
        role = msg["role"]
        avatar = "🧑" if role == "user" else "🤖"
        with st.chat_message(role, avatar=avatar):
            st.markdown(msg["content"])


# 聊天输入
def handle_input():
    user_text = st.session_state.chat_input
    if user_text:
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": user_text})
        st.session_state.chat_input = ""

        # 检查配置
        if not st.session_state.config_valid or st.session_state.chat_client is None:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "⚠️ 请先在侧边栏配置并应用 API 参数（API Key、Base URL、Model）。"
            })
            return

        # 调用 AI
        with st.spinner("🤖 思考中..."):
            api_messages = [{"role": "system", "content": system_prompt}]
            for m in st.session_state.messages:
                api_messages.append({"role": m["role"], "content": m["content"]})

            reply, err = chat_completion(
                client=st.session_state.chat_client,
                model=model,
                messages=api_messages,
                temperature=temperature,
            )

            if err:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"{err}\n\n💡 请检查侧边栏配置后点击「应用配置」重试。"
                })
            else:
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": reply
                })


st.chat_input(
    placeholder="输入你的问题...",
    key="chat_input",
    on_submit=handle_input,
    disabled=not st.session_state.config_valid,
)

# 未配置时的引导提示
if not st.session_state.config_valid and len(st.session_state.messages) <= 1:
    st.info("👈 请在侧边栏配置 API Key、Base URL 和 Model，然后点击「应用配置」开始对话。")

st.markdown("---")
st.caption("💡 提示：侧边栏可配置 API 参数、测试连接、自定义系统提示词、管理对话记录")
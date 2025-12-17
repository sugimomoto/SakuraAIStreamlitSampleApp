import os
import asyncio
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
from mcp_client import get_mcp_tools

# 環境変数の読み込み
load_dotenv()

# ページ設定
st.set_page_config(
    page_title="さくらのAI チャットアシスタント",
    page_icon="🌸",
    layout="wide"
)

# タイトル
st.title("🌸 さくらのAI チャットアシスタント")
st.markdown("---")

# サイドバー
with st.sidebar:
    st.header("⚙️ 設定")
    temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
    max_tokens = st.slider("Max Tokens", min_value=100, max_value=4000, value=1000, step=100)

    st.markdown("---")

    # MCP Tools設定
    st.markdown("### 🔧 MCP Tools")
    mcp_enabled = os.getenv("MCP_ENABLED", "false").lower() == "true"

    if mcp_enabled:
        mcp_tools = get_mcp_tools()
        if mcp_tools:
            st.success(f"✅ tools available")
            with st.expander("利用可能なツール"):
                for tool in mcp_tools:
                    st.markdown(f"**{tool.name}**")
                    st.caption(tool.description)
        else:
            st.warning("⚠️ MCP Tools not configured")
    else:
        st.info("MCP Tools: Disabled")
        st.caption(".env で MCP_ENABLED=true に設定してください")

    st.markdown("---")
    st.markdown("### 📝 使い方")
    st.markdown("""
    1. 下のチャット入力欄にメッセージを入力
    2. Enterキーまたは送信ボタンで送信
    3. さくらのAIからの回答を待つ
    """)

    if mcp_enabled and mcp_tools:
        st.markdown("""
        4. 必要に応じてAIがツールを自動的に呼び出します
        """)

    if st.button("🗑️ チャット履歴をクリア"):
        st.session_state.messages = []
        st.rerun()

# セッション状態の初期化
if "messages" not in st.session_state:
    st.session_state.messages = []

# LangChainのChatOpenAIを設定（さくらのAI用）
@st.cache_resource
def get_llm(temp, max_tok):
    return ChatOpenAI(
        model=os.getenv("SAKURA_AI_MODEL", "gpt-oss-120b"),
        openai_api_key=os.getenv("SAKURA_AI_TOKEN"),
        openai_api_base=os.getenv("SAKURA_AI_BASE_URL", "https://api.ai.sakura.ad.jp/v1"),
        temperature=temp,
        max_tokens=max_tok
    )

# Agentの作成（MCPツール統合用）
@st.cache_resource
def get_agent(_llm, _tools):
    """ツールを使えるReact Agentを作成"""
    system_message = "あなたは親切なAIアシスタントです。ユーザーの質問に答えるために、必要に応じて利用可能なツールを使用してください。"
    return create_react_agent(_llm, _tools, state_modifier=system_message)

# チャット履歴の表示
for message in st.session_state.messages:
    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(message.content)

# ユーザー入力
if prompt := st.chat_input("メッセージを入力してください..."):
    # ユーザーメッセージを表示
    with st.chat_message("user"):
        st.markdown(prompt)

    # メッセージ履歴に追加
    st.session_state.messages.append(HumanMessage(content=prompt))

    # Generate response from Agent
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        llm = get_llm(temperature, max_tokens)
        mcp_tools = get_mcp_tools()
        agent = get_agent(llm, mcp_tools)

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        async def process_stream():
            async for chunk in agent.astream({"messages": st.session_state.messages}):
                if "agent" in chunk:
                    # Agent step
                    if "messages" in chunk["agent"]:
                        for msg in chunk["agent"]["messages"]:
                            if isinstance(msg, AIMessage) and msg.content:
                                message_placeholder.markdown(msg.content)
                                st.session_state.messages.append(AIMessage(content=msg.content))
            return 

        loop.run_until_complete(process_stream())
    
    st.rerun()

# フッター
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.8em;'>
    Powered by さくらのAI (gpt-oss-120b) | Built with Streamlit & LangChain
    </div>
    """,
    unsafe_allow_html=True
)

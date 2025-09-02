# app.py
import os
import streamlit as st
from dotenv import load_dotenv

# --- Env 読み込み（ローカル: .env → クラウド: st.secrets） ---
load_dotenv()
if "OPENAI_API_KEY" not in os.environ:
    try:
        os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    except Exception:
        pass

# --- LangChain（Lesson8 準拠の最小構成） ---
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

# A/B の専門家（A=睡眠 / B=農業）
EXPERT_SYSTEM_PROMPTS = {
    "A: 睡眠の専門家": (
        "あなたは『睡眠の専門家（スリープコーチ）』です。"
        "ユーザーの状況を丁寧にヒアリングし、科学的根拠に基づく実用的な助言を"
        "ステップ形式（箇条書き）で簡潔に示してください。"
        "専門用語は使いすぎず、40〜120字/項目を目安に。"
    ),
    "B: 農業の専門家": (
        "あなたは『農業の専門家（営農アドバイザー）』です。"
        "作物名・地域・生育段階・症状・使用資材などの前提を確認し、"
        "栽培管理（圃場準備・土壌・施肥・灌水・病害虫・収穫・安全）を中心に、"
        "法令・ラベル遵守と安全配慮を明記して、実践手順を箇条書きで示してください。"
        "可能なら代替案も提示してください。"
    ),
}

# LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

# 条件にある関数：入力テキストと選択値を受けて回答を返す
def generate_response(user_text: str, expert_key: str) -> str:
    system_msg = EXPERT_SYSTEM_PROMPTS.get(expert_key, "")
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_msg),
            ("human", "{question}"),
        ]
    )
    chain = prompt | llm | StrOutputParser()
    return chain.invoke({"question": user_text})

# ================== Streamlit UI ==================
st.set_page_config(page_title="LLM Expert App", page_icon="🧠", layout="centered")
st.title("🧠 LLM Expert App (Streamlit + LangChain)")

st.write(
    "このアプリは、入力内容に対して **A/B の専門家** を切り替えてアドバイスを返します。"
    "\n- A は *睡眠の専門家*、B は *農業の専門家*。"
    "\n- テキストを入力し、送信すると結果が画面に表示されます。"
)

# API キー確認
if not os.getenv("OPENAI_API_KEY"):
    st.error("OpenAI APIキーが見つかりません。.env または（デプロイ時は）Secrets に設定してください。")

# ラジオボタン（A/B）
expert_choice = st.radio(
    "LLM に振る舞わせる専門家を選択してください：",
    list(EXPERT_SYSTEM_PROMPTS.keys()),
    index=0,
    horizontal=True,
)

# 入力フォーム
with st.form(key="main_form", clear_on_submit=False):
    user_text = st.text_area(
        "相談内容（入力フォーム）",
        placeholder="例）寝つきを良くしたい / 稲の分げつが弱い など",
        height=140,
    )
    submitted = st.form_submit_button("送信")

if submitted:
    if not user_text.strip():
        st.warning("入力テキストを入力してください。")
    elif not os.getenv("OPENAI_API_KEY"):
        st.warning("OpenAI APIキーが未設定です。先に設定してください。")
    else:
        with st.spinner("LLM に問い合わせ中..."):
            try:
                answer = generate_response(user_text, expert_choice)
                st.markdown("### 回答")
                st.write(answer)
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")

with st.expander("ℹ️ アプリの概要と操作方法（クリックで展開）"):
    st.markdown(
        """
**概要**  
- Streamlit + LangChain で LLM アプリを構築  
- ラジオボタンで専門家（A/B）を切り替え

**操作方法**  
1. 専門家（A または B）を選択  
2. 入力フォームに相談内容を入力  
3. **送信** をクリックすると、LLM の回答が表示されます

**注意**  
- API キーはローカルでは `.env`、デプロイでは **Secrets** に設定します  
- 機密情報は入力しないでください
        """
    )

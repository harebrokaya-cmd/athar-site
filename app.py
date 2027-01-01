import base64
import json
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="إنّما الإنسانُ أثرٌ", page_icon="✨", layout="centered")

IMAGE_CANDIDATES = ("background.png", "background.jpg", "background.jpeg", "background.webp")
MESSAGES_FILE = Path("messages.json")

# اختياري: لإرسال كل رسالة مباشرة إلى إيميلك عبر Gmail
# حطّي إيميلك و App Password من إعدادات أمان حساب Google
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD", "")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL", SENDER_EMAIL)

QUOTE_LINE = '"آلامك ليست عيبا لتخفيها هي صرخة يجب ان تُسمع ."'
BODY_LINE = (
    "اذكر لنا حادثة او كلمة مؤلمة حدثت معك ولا تزال عالقة في لُبِ عقلك "
    "حتى لو كانت سخيفة في نظر البعض لكننا نؤمن ان كل كلمة لها اثر"
)
ASSURANCE_LINE = "لا تخف اسمك لن يذكر فانت عزيز علينا"

if "opened" not in st.session_state:
    st.session_state.opened = False


def get_image_data_uri() -> str | None:
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }
    for name in IMAGE_CANDIDATES:
        path = Path(name)
        if path.exists():
            mime = mime_map[path.suffix.lower()]
            encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
            return f"data:{mime};base64,{encoded}"
    return None


def save_message(text: str) -> None:
    messages = []
    if MESSAGES_FILE.exists():
        try:
            messages = json.loads(MESSAGES_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            messages = []
    messages.insert(
        0,
        {
            "text": text.strip(),
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        },
    )
    MESSAGES_FILE.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def send_email_if_configured(text: str) -> bool:
    if not (SENDER_EMAIL and SENDER_APP_PASSWORD and RECEIVER_EMAIL):
        return False
    msg = EmailMessage()
    msg["Subject"] = "رسالة مجهولة جديدة من الموقع"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    msg.set_content(f"{text.strip()}\n\nالوقت: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    with smtplib.SMTP_SSL("gmail.com", 465) as smtp:
        smtp.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        smtp.send_message(msg)
    return True


bg_uri = get_image_data_uri()
if bg_uri:
    bg_css = f'#090a0f url("{bg_uri}") center / contain no-repeat fixed'
else:
    bg_css = "#090a0f"

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {bg_css};
        direction: rtl;
        text-align: right;
    }}
    #MainMenu, footer, header {{
        visibility: hidden;
    }}
    .block-container {{
        position: relative;
        z-index: 2;
        max-width: 720px;
        padding-top: 2.2rem;
    }}
    .top-box {{
        background: rgba(12, 14, 22, 0.88);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(142, 162, 214, 0.42);
        border-radius: 18px;
        padding: 1.6rem 1.8rem;
        color: #f3f5fa;
        line-height: 1.95;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.55);
        margin-bottom: 1.3rem;
    }}
    .quote-line {{
        font-size: 1.24rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.7rem;
    }}
    .body-line {{
        font-size: 1.08rem;
        color: #e4e8f3;
        margin-bottom: 0.7rem;
    }}
    .assurance-line {{
        font-size: 0.98rem;
        color: #8ea2d6;
    }}
    .stTextArea textarea {{
        direction: rtl;
        text-align: right;
        background: rgba(12, 14, 22, 0.88) !important;
        color: #f3f5fa !important;
        border: 1px solid rgba(142, 162, 214, 0.45) !important;
        border-radius: 14px !important;
        font-size: 1.05rem !important;
    }}
    .stTextArea textarea::placeholder {{
        color: rgba(190, 200, 225, 0.55) !important;
    }}
    div[data-testid="stFormSubmitButton"] > button,
    .stButton > button {{
        border-radius: 14px;
        font-weight: 700;
        font-size: 1.05rem;
        border: 1px solid rgba(142, 162, 214, 0.55);
        background: #1b2238;
        color: #f5f7fc;
        padding: 0.7rem 1.4rem;
    }}
    div[data-testid="stFormSubmitButton"] > button:hover,
    .stButton > button:hover {{
        background: #273252;
        border-color: #b7c6ee;
        color: #ffffff;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.opened:
    # شاشة البداية: الصورة كاملة وأي نقرة عليها تفتح صفحة الكتابة
    st.markdown(
        """
        <style>
        div[data-testid="stButton"] button {
            position: fixed !important;
            inset: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            background: transparent !important;
            border: none !important;
            border-radius: 0 !important;
            color: transparent !important;
            cursor: pointer !important;
            z-index: 999 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    if st.button("فتح", key="open_page"):
        st.session_state.opened = True
        st.rerun()
else:
    st.markdown(
        """
        <style>
        .stApp::before {
            content: "";
            position: fixed;
            inset: 0;
            background: rgba(6, 7, 12, 0.62);
            pointer-events: none;
            z-index: 1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="top-box">
            <div class="quote-line">{QUOTE_LINE}</div>
            <div class="body-line">{BODY_LINE}</div>
            <div class="assurance-line">{ASSURANCE_LINE}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("secret_form", clear_on_submit=True):
        story = st.text_area(
            "النص",
            placeholder="اكتب هنا بحرية تامة...",
            height=180,
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("ارسال", use_container_width=True)

    if submitted:
        if story.strip():
            save_message(story)
            try:
                send_email_if_configured(story)
            except Exception:
                pass
            st.success("وصلت رسالتك بسرّية تامة، شكراً لثقتك.")
        else:
            st.warning("اكتب نصاً قبل الضغط على ارسال.")

    if st.button("العودة إلى الصورة"):
        st.session_state.opened = False
        st.rerun()
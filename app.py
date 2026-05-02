import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import base64
from PIL import Image
import urllib.parse
import uuid

st.set_page_config(page_title="Anudip Student Bot", layout="wide")

# -------------------------------
# 🔐 GOOGLE SHEETS SETUP (SAFE)
# -------------------------------
@st.cache_resource
def connect_gsheet():
    try:
        scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]

        creds = Credentials.from_service_account_info(
            st.secrets["google"],
            scopes=scope
        )

        client = gspread.authorize(creds)
        sheet = client.open("new responce").worksheet("Sheet1")
        return sheet
    except Exception as e:
        st.error("❌ Google Sheet connection failed")
        return None

sheet = connect_gsheet()

# -------------------------------
# FUNCTIONS
# -------------------------------
def insert_data(name, mobile):
    if sheet:
        sheet.append_row([name, mobile])

@st.cache_data
def load_excel():
    return pd.read_excel("questions_answers.xlsx")

@st.cache_data
def translate_text(text, lang):
    return GoogleTranslator(source='auto', target=lang).translate(text)

# -------------------------------
# HEADER
# -------------------------------
if os.path.exists("Anudip_care_Update_photo.jpg"):
    st.image("Anudip_care_Update_photo.jpg")

st.markdown("<h1 style='color: teal;'>🎓 Anudip Student Bot</h1>", unsafe_allow_html=True)

# -------------------------------
# INPUT SECTION
# -------------------------------
col1, col2, col3 = st.columns([3, 3, 1])

with col1:
    name = st.text_input("👤 Name")

with col2:
    mobile = st.text_input("📱 Mobile Number", max_chars=10)

with col3:
    st.markdown("<br>", unsafe_allow_html=True)
    submitted = st.button("Submit")

# -------------------------------
# SAVE DATA
# -------------------------------
if submitted:
    if not name or not mobile:
        st.warning("⚠️ Fill all fields")
    elif not mobile.isdigit() or len(mobile) != 10:
        st.warning("⚠️ Enter valid 10-digit number")
    else:
        insert_data(name, mobile)
        st.success(f"✅ Saved: {name}")

# -------------------------------
# Q&A SECTION
# -------------------------------
st.divider()
st.subheader("💬 Ask Your Question")

if os.path.exists("questions_answers.xlsx"):
    try:
        df = load_excel()

        selected_question = st.selectbox("Select Question", df['question'])

        if selected_question:
            row = df[df['question'] == selected_question].iloc[0]

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"**Q:** {row['question']}")
                st.markdown(f"**A:** {row['answer']}")

            with col2:
                if pd.notna(row.get('picpath')) and os.path.exists(row['picpath']):
                    try:
                        st.image(row['picpath'])
                    except:
                        st.warning("⚠️ Image load failed")

            # -------------------------------
            # LANGUAGE
            # -------------------------------
            st.subheader("🌍 Translate")

            languages = {
                "English": "en", "Hindi": "hi", "Bengali": "bn",
                "Tamil": "ta", "Telugu": "te", "Marathi": "mr",
                "Gujarati": "gu"
            }

            selected_lang = st.selectbox("Choose Language", list(languages.keys()))
            lang_code = languages[selected_lang]

            if selected_lang != "English":
                translated_q = translate_text(row['question'], lang_code)
                translated_a = translate_text(row['answer'], lang_code)
            else:
                translated_q = row['question']
                translated_a = row['answer']

            st.info(f"🗣 {translated_q}")
            st.success(f"💡 {translated_a}")

            # -------------------------------
            # AUDIO (FIXED UNIQUE FILE)
            # -------------------------------
            text_to_speak = f"{translated_q}. {translated_a}"
            audio_file = f"audio_{uuid.uuid4().hex}.mp3"

            tts = gTTS(text=text_to_speak, lang=lang_code)
            tts.save(audio_file)

            st.audio(audio_file)

    except Exception as e:
        st.error(f"❌ Error loading Q&A: {e}")
else:
    st.error("❌ questions_answers.xlsx not found")

# -------------------------------
# WHATSAPP
# -------------------------------
st.divider()
st.subheader("📞 Contact Support")

whatsapp_number = "8373069599"
msg = "Hi, I need help"
encoded_msg = urllib.parse.quote(msg)

if os.path.exists("whatsapp_logo.png"):
    with open("whatsapp_logo.png", "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(f"""
    <div style="text-align:center;">
        <img src="data:image/png;base64,{encoded}" width="70"><br><br>
        <a href="https://api.whatsapp.com/send?phone=91{whatsapp_number}&text={encoded_msg}" target="_blank">
        <button style="background:#25D366;color:white;padding:10px 20px;border:none;border-radius:5px;">
        Chat on WhatsApp
        </button>
        </a>
    </div>
    """, unsafe_allow_html=True)

# -------------------------------
# FOOTER
# -------------------------------
st.divider()
st.markdown("⏰ **Timing:** 10:30 AM - 5:30 PM")
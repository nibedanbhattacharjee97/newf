import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import io
import base64
from PIL import Image
import urllib.parse

# -------------------------------
# 🔐 GOOGLE SHEETS SETUP
# -------------------------------
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

creds = Credentials.from_service_account_info(
    st.secrets["google"],
    scopes=scope
)

client = gspread.authorize(creds)

# 👉 Sheet Name
sheet = client.open("new responce").worksheet("Sheet1")

# -------------------------------
# 🧠 FUNCTIONS
# -------------------------------
def insert_data(name, mobile):
    sheet.append_row([name, mobile])

def get_all_data():
    data = sheet.get_all_records()
    return pd.DataFrame(data)

# -------------------------------
# HEADER
# -------------------------------
if os.path.exists("Anudip_care_Update_photo.jpg"):
    st.image("Anudip_care_Update_photo.jpg")

st.markdown('<h1 style="color: teal; font-size: 26px;">Anudip Student Bot</h1>', unsafe_allow_html=True)

# -------------------------------
# INPUT
# -------------------------------
col1, col2, col3 = st.columns([3, 3, 1.2])

with col1:
    name = st.text_input("Name")

with col2:
    mobile = st.text_input("CMIS Register Mobile Number", max_chars=10)

with col3:
    st.markdown("<br>", unsafe_allow_html=True)
    submitted = st.button("✅ Submit")

# -------------------------------
# SAVE
# -------------------------------
if submitted:
    if name and mobile:
        insert_data(name, mobile)
        st.success(f"Submitted for {name} with Mobile Number {mobile}")
    else:
        st.error("Please fill in both fields.")

# -------------------------------
# Q&A SECTION
# -------------------------------
st.write("---")
st.markdown('<h1 style="color: teal; font-size: 26px;">Ask Your Question</h1>', unsafe_allow_html=True)

if os.path.exists("questions_answers.xlsx"):
    try:
        df = pd.read_excel("questions_answers.xlsx")

        selected_question = st.selectbox("Select a question", df['question'])

        if selected_question:
            row = df[df['question'] == selected_question].iloc[0]

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Question:** {row['question']}")
                st.write(f"**Answer:** {row['answer']}")

            with col2:
                if pd.notna(row['picpath']) and os.path.exists(row['picpath']):
                    st.image(row['picpath'], use_column_width=True)

            # -------------------------------
            # LANGUAGE
            # -------------------------------
            st.markdown("### 🌍 Select Language")

            language_options = {
                "English": "en", "Hindi": "hi", "Bengali": "bn",
                "Tamil": "ta", "Telugu": "te", "Marathi": "mr",
                "Kannada": "kn", "Gujarati": "gu", "Malayalam": "ml",
                "Punjabi": "pa", "Urdu": "ur"
            }

            selected_language = st.selectbox("Choose language", list(language_options.keys()))
            lang_code = language_options[selected_language]

            # ✅ Translation FIXED
            if selected_language != "English":
                translated_q = GoogleTranslator(source='auto', target=lang_code).translate(row['question'])
                translated_a = GoogleTranslator(source='auto', target=lang_code).translate(row['answer'])
            else:
                translated_q = row['question']
                translated_a = row['answer']

            st.write(f"**Translated Question:** {translated_q}")
            st.write(f"**Translated Answer:** {translated_a}")

            # -------------------------------
            # AUDIO
            # -------------------------------
            text_to_speak = f"Question: {translated_q}. Answer: {translated_a}"

            tts = gTTS(text=text_to_speak, lang=lang_code)

            audio_path = "audio.mp3"
            tts.save(audio_path)

            st.audio(audio_path)

    except Exception as e:
        st.error(f"Error: {e}")
else:
    st.error("questions_answers.xlsx file missing")

# -------------------------------
# WHATSAPP
# -------------------------------
st.write("---")
st.markdown("<h3 style='text-align:center;'>Contact via WhatsApp</h3>", unsafe_allow_html=True)

whatsapp_number = "8373069599"
msg = "Hi! I need help."
encoded_msg = urllib.parse.quote(msg)

if os.path.exists("whatsapp_logo.png"):
    with open("whatsapp_logo.png", "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(f"""
    <div style="text-align:center;">
        <img src="data:image/png;base64,{encoded}" width="60"/>
        <br><br>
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
st.write("---")
st.markdown("⏰ Chat Timing: 10:30 AM - 5:30 PM")
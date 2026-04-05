import streamlit as st
import requests
import os
from database import create_connection, get_all_courses, verify_user
from dotenv import load_dotenv
from export_utils import generate_word_document

load_dotenv()

API_URL = "http://localhost:8000/generate-course"

st.set_page_config(page_title="AI Destekli LMS", layout="wide")

# Session State for Login
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    st.title("🔒 Sisteme Giriş")
    with st.form("login_form"):
        username = st.text_input("Kullanıcı Adı")
        password = st.text_input("Şifre", type="password")
        submit_button = st.form_submit_button("Giriş Yap")

        if submit_button:
            conn = create_connection()
            if conn and verify_user(conn, username, password):
                st.session_state['logged_in'] = True
                st.success("Giriş başarılı! Yönlendiriliyorsunuz...")
                st.rerun() # Refresh sayfa
            else:
                st.error("Hatalı kullanıcı adı veya şifre!")
    st.stop() # Prevents showing the rest of the app

# If logged in:
st.title("🎓 AI Destekli Eğitim/Kurs Yönetim Sistemi")

st.sidebar.header("⚙️ Ayarlar")
model_choice = st.sidebar.selectbox("Yapay Zeka Modeli", ["Gemini", "Groq"])

# Removed api_key text input
st.sidebar.markdown(f"*{model_choice} modeli seçildi (API anahtarları güvenli şekilde doğrudan sisteme gömülüdür).*")

if st.sidebar.button("Çıkış Yap"):
    st.session_state['logged_in'] = False
    st.rerun()

tab1, tab2 = st.tabs(["🚀 Yeni Kurs Oluştur", "📚 Kayıtlı Kurslar"])

with tab1:
    st.subheader("Yapay Zeka ile Kurs Müfredatı Üret")
    
    topic = st.text_input("Kurs Konusu", placeholder="Örn: Yeni başlayanlar için Python")
    target_audience = st.text_input("Hedef Kitle", placeholder="Örn: Lise öğrencileri")
    
    if st.button("Kurs Oluştur"):
        if not topic or not target_audience:
            st.warning("Lütfen konu ve hedef kitleyi doldurun!")
        else:
            with st.spinner(f"{model_choice} ile içerik üretiliyor, lütfen bekleyin..."):
                payload = {
                    "topic": topic,
                    "target_audience": target_audience,
                    "model_choice": model_choice.lower(),
                    "api_key": "" # Empty as it will be fetched from the backend .env
                }
                
                try:
                    response = requests.post(API_URL, json=payload)
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Kurs başarıyla oluşturuldu!")
                        st.markdown("### " + data["title"])
                        st.markdown(data["content"])
                        
                        # Generate DOCX and show download button
                        docx_file = generate_word_document(data["title"], data["content"])
                        st.download_button(
                            label="📄 Word Formatında İndir",
                            data=docx_file,
                            file_name=f"{topic.replace(' ', '_')}_Kursu.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                        
                    else:
                        try:
                            error_msg = response.json().get("detail", response.text)
                        except:
                            error_msg = response.text
                        st.error(f"Hata: {response.status_code} - {error_msg}")
                except requests.exceptions.ConnectionError:
                    st.error("Bağlantı Hatası: FastAPI sunucusuna ulaşılamadı. Lütfen arka planda 'uvicorn ai_service:app --reload' komutunun çalıştığından emin olun.")

with tab2:
    st.subheader("Daha Önce Oluşturulan Kurslar")
    if st.button("Kayıtları Yenile"):
        st.rerun()

    conn = create_connection()
    if conn:
        courses = get_all_courses(conn)
        if not courses:
            st.info("Henüz veritabanında kayıtlı kurs bulunmuyor.")
        else:
            for course in reversed(courses):
                with st.expander(f"📌 {course[1]} (Hedef: {course[2]})"):
                    st.markdown(course[3])
                    
                    docx_file = generate_word_document(f"{course[1]} Kursu", course[3])
                    st.download_button(
                        label="📄 Word Olarak İndir",
                        data=docx_file,
                        file_name=f"{course[1].replace(' ', '_')}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        key=f"download_{course[0]}" # course_id for unique key
                    )
        conn.close()
    else:
        st.error("Veritabanı bağlantısı kurulamadı.")

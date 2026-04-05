import streamlit as st
import os
from database import create_connection, get_all_courses, verify_user, add_user
from dotenv import load_dotenv
from export_utils import generate_word_document
from ai_service import generate_course_content

load_dotenv()

st.set_page_config(page_title="AI Destekli LMS", layout="wide")

# Session State for Login
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = ""

if not st.session_state['logged_in']:
    st.markdown("<h1 style='text-align: center; color: #4A90E2;'>🔒 LMS Sistemine Hoş Geldiniz</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Lütfen devam etmek için giriş yapın veya yeni bir hesap oluşturun.</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab_login, tab_register = st.tabs(["🔑 Giriş Yap", "📝 Kayıt Ol"])
        
        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Kullanıcı Adı")
                password = st.text_input("Şifre", type="password")
                submit_button = st.form_submit_button("Giriş Yap", use_container_width=True)

                if submit_button:
                    conn = create_connection()
                    if conn and verify_user(conn, username, password):
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = username
                        st.success("Giriş başarılı! Yönlendiriliyorsunuz...")
                        st.rerun() # Refresh sayfa
                    else:
                        st.error("Hatalı kullanıcı adı veya şifre!")
                        
        with tab_register:
            with st.form("register_form"):
                new_username = st.text_input("Yeni Kullanıcı Adı")
                new_password = st.text_input("Yeni Şifre", type="password")
                new_password_confirm = st.text_input("Şifreyi Onayla", type="password")
                register_button = st.form_submit_button("Kayıt Ol", use_container_width=True)
                
                if register_button:
                    if not new_username or not new_password:
                        st.warning("Lütfen tüm alanları doldurun.")
                    elif new_password != new_password_confirm:
                        st.error("Şifreler eşleşmiyor!")
                    else:
                        conn = create_connection()
                        if conn:
                            if add_user(conn, new_username, new_password):
                                st.success("Kayıt başarılı! Sol taraftan giriş yapabilirsiniz.")
                            else:
                                st.error("Bu kullanıcı adı zaten sistemde mevcut!")
    st.stop() # Prevents showing the rest of the app

# If logged in:
st.title("🎓 AI Destekli Eğitim/Kurs Yönetim Sistemi")

st.sidebar.markdown(f"### 👤 Hoş Geldiniz, **{st.session_state['username']}**")
st.sidebar.divider()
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
                try:
                    title, content = generate_course_content(
                        topic=topic,
                        target_audience=target_audience,
                        model_choice=model_choice.lower(),
                        api_key=""
                    )
                    
                    st.success("Kurs başarıyla oluşturuldu!")
                    st.markdown("### " + title)
                    st.markdown(content)
                    
                    # Generate DOCX and show download button
                    docx_file = generate_word_document(title, content)
                    st.download_button(
                        label="📄 Word Formatında İndir",
                        data=docx_file,
                        file_name=f"{topic.replace(' ', '_')}_Kursu.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )
                except ValueError as ve:
                    st.error(f"Hata: {str(ve)}")
                except Exception as e:
                    st.error(f"Beklenmeyen bir hata oluştu: {str(e)}")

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

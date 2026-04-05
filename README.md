# LMS Yapay Zeka Final

Bu proje, yapay zeka (Gemini ve Groq) destekli basit bir Eğitim ve Kurs Yönetim Sistemidir (LMS). 

**Teknoloji Yığını:**
- **Kullanıcı Arayüzü:** Streamlit
- **Arka Uç (Backend):** FastAPI
- **Veritabanı:** SQLite
- **Yapay Zeka API'ları:** Google Gemini (`google-generativeai`) ve Groq (`groq`)

## Kurulum ve Çalıştırma

### 1. Gereksinimleri Yükleyin
Proje dizininde bir sanal ortam oluşturmanızı tavsiye ederiz.
```bash
python -m venv venv
venv\Scripts\activate  # Windows için
# source venv/bin/activate # macOS/Linux için
pip install -r requirements.txt
```

### 2. Ortam Değişkenleri
Proje dizinindeki `.env` dosyasını düzenleyerek API anahtarlarınızı ekleyebilirsiniz.
(Uygulama bu dosyadan değerleri otomatik alır ve API anahtarlarınızı dışarıya sızdırmaz.)
```env
GEMINI_API_KEY="sizin_api_anahtariniz"
GROQ_API_KEY="sizin_api_anahtariniz"
```

### 3. Uygulamayı Başlatın
Sistemimiz, Streamlit (arayüz) ve FastAPI (arka plan servisleri) iletişimine dayanır. Bu yüzden **iki ayrı terminal sekmesi** açmanız gerekir:

**Terminal 1 (FastAPI Servisi):**
```bash
uvicorn ai_service:app --reload
```
Bu komut API servisini `http://localhost:8000` üzerinde başlatır.

**Terminal 2 (Streamlit Arayüzü):**
```bash
streamlit run app.py
```
Bu komut kullanıcı arayüzünüzü varsayılan tarayıcınızda açacaktır.

---

### 🔑 Kullanıcı Girişi
Uygulamayı ilk açtığınızda bir giriş ekranı ile karşılaşırsınız. Varsayılan kimlik bilgileri:
- **Kullanıcı Adı:** `admin`
- **Şifre:** `123456`

### 📄 Çıktı Alma (Word)
Sistemde oluşturulan tüm kurslar, Türkçe karakter sorunları yaşanmadan **Word (DOCX)** formatında indirilebilir. Kurs içeriği yüklendikten sonra "Word Olarak İndir" butonunu kullanabilirsiniz.

import os
from fastapi import FastAPI, HTTPException
from google import genai
from groq import Groq
from dotenv import load_dotenv

from models import CourseRequest, CourseResponse
from database import create_connection, insert_course, create_table

load_dotenv()

app = FastAPI(title="LMS AI Service API", version="1.0.0")

# Veritabanını başlat
conn = create_connection()
if conn is not None:
    create_table(conn)

def generate_course_content(topic: str, target_audience: str, model_choice: str, api_key: str = ""):
    if not api_key:
        api_key = os.environ.get(f"{model_choice.upper()}_API_KEY")
        if not api_key:
            raise ValueError(f"Lütfen {model_choice} için API Key sağlayın veya .env dosyasına ekleyin.")

    prompt = f"Konu: {topic}\nHedef Kitle: {target_audience}\nLütfen bu hedef kitleye uygun detaylı bir eğitim müfredatı ve giriş seviyesi kurs içeriği oluştur."
    
    generated_text = ""

    if model_choice.lower() == "gemini":
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            generated_text = response.text
        except Exception as e:
            raise ValueError(f"Gemini API hatası: {str(e)}")

    elif model_choice.lower() == "groq":
        try:
            client = Groq(api_key=api_key)
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "Sen yetkin bir eğitim uzmanısın."
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama-3.3-70b-versatile",
            )
            generated_text = chat_completion.choices[0].message.content
        except Exception as e:
            raise ValueError(f"Groq API hatası: {str(e)}")
    else:
        raise ValueError("Geçersiz model seçimi. (gemini veya groq olmalı)")

    # Veritabanına kaydet
    conn = create_connection()
    if conn:
        insert_course(conn, (topic, target_audience, generated_text))
        conn.close()

    return f"{topic} Kursu", generated_text

@app.post("/generate-course", response_model=CourseResponse)
def generate_course(request: CourseRequest):
    try:
        title, content = generate_course_content(
            topic=request.topic,
            target_audience=request.target_audience,
            model_choice=request.model_choice,
            api_key=request.api_key or ""
        )
        return CourseResponse(title=title, content=content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

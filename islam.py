import os
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai
from langdetect import detect

# API Setup
API_KEY = "AIzaSyAySvOsKpYOr9VqBQXbsRuuhJdW_E0D4uU"
genai.configure(api_key=API_KEY)

app = FastAPI()

# Frontend se connection allow karne ke liye
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class MaslaRequest(BaseModel):
    question: str
    sect: str

@app.post("/ask")
async def get_answer(data: MaslaRequest):
    try:
        # User ki language detect karna
        user_lang = detect(data.question)
        
        # Sect selection logic
        sources = ""
        if data.sect == "Sunni":
            sources = "Quran, Sahih Bukhari, Sahih Muslim, Fatawa Alamgiri"
        else:
            sources = "Quran, Kitab al-Kafi, Nahj al-Balagha, Man La Yahduruhu al-Faqih"

        # AI Instruction (Priority: Quran)
        model = genai.GenerativeModel('gemini-1.5-flash')
        system_instruction = f"""
        You are an authentic Islamic scholar for the {data.sect} sect.
        User Language: {user_lang}.
        Rules:
        1. Start with Quranic verses if applicable.
        2. Use only authentic {data.sect} books: {sources}.
        3. Give exact references (Surah/Ayat or Hadith No).
        4. If not found in books, say "I don't have this specific reference."
        5. Answer in the same language as the user's question.
        """

        response = model.generate_content(f"{system_instruction}\n\nQuestion: {data.question}")
        return {"answer": response.text}

    except Exception as e:
        return {"answer": f"Error: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    # Pydroid port 8080 par chalta hai
    uvicorn.run(app, host="127.0.0.1", port=8080)

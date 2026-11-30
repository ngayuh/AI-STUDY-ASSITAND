
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Membaca konfigurasi dari .env
ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env", override=True)

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Memeriksa API key
if not api_key:
    raise ValueError(
        "GROQ_API_KEY tidak ditemukan. Periksa file .env"
    )

# Membuat client Groq
client = Groq(api_key=api_key)

try:
    print("Menghubungkan ke Groq...")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "Kamu adalah AI Study Assistant yang membantu mahasiswa belajar."
            },
            {
                "role": "user",
                "content": "Jelaskan apa itu Artificial Intelligence dalam bahasa Indonesia."
            }
        ],
        temperature=0.3,
        max_tokens=500
    )

    print("\nKoneksi berhasil!")
    print("Model:", model)
    print("\nJawaban AI:")
    print(response.choices[0].message.content)

except Exception as error:
    print("\nTerjadi kesalahan:")
    print(type(error).__name__, error)


from experiments.test_questions import TEST_QUESTIONS
import os
import sys
import json
import time

from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from pypdf import PdfReader
from groq import Groq

# ==========================================
# 1. KONFIGURASI PROYEK
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))


# Membaca konfigurasi .env
load_dotenv(ROOT_DIR / ".env", override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

PDF_PATH = ROOT_DIR / "documents" / "sample.pdf"
RESULT_PATH = ROOT_DIR / "experiments" / "results.json"

# ==========================================
# 2. EKSTRAKSI PDF
# ==========================================


def extract_pdf_text(pdf_path):
    """Mengekstrak teks PDF dengan penanda halaman."""

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF tidak ditemukan: {pdf_path}"
        )

    reader = PdfReader(str(pdf_path))
    pages = []

    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):
        page_text = page.extract_text() or ""

        pages.append(
            f"\n[HALAMAN {page_number}]\n{page_text}"
        )

    document_text = "\n".join(pages).strip()

    if not document_text:
        raise ValueError(
            "PDF tidak memiliki teks yang bisa diekstrak."
        )

    print(f"Jumlah halaman PDF: {len(reader.pages)}")
    print(f"Jumlah karakter: {len(document_text)}")

    return document_text


# ==========================================
# 3. MEMBUAT PROMPT
# ==========================================

def build_prompt(question, document_text):

    return f"""
Kamu adalah AI Study Assistant untuk mahasiswa.

Tugasmu membantu mahasiswa memahami materi perkuliahan.

Jawablah pertanyaan berdasarkan dokumen yang diberikan.

ATURAN:
1. Gunakan bahasa Indonesia.
2. Jelaskan materi dengan bahasa sederhana.
3. Berikan contoh jika relevan.
4. Jangan mengarang informasi.
5. Jika informasi tidak ditemukan dalam dokumen,
   katakan dengan jujur.
6. Jangan menganggap informasi dari luar dokumen
   sebagai isi dokumen.
7. Jika memungkinkan, sebutkan nomor halaman sumber.

DOKUMEN MATERI:

{document_text}

PERTANYAAN:

{question}

Berikan jawaban yang terstruktur dan mudah dipahami.
"""


# ==========================================
# 4. KONEKSI GROQ API
# ==========================================

def ask_groq(prompt):

    client = Groq(
        api_key=GROQ_API_KEY
    )

    response = client.chat.completions.create(
        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "Kamu adalah AI Study Assistant "
                    "yang membantu mahasiswa memahami "
                    "materi perkuliahan secara akurat."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.3,
        max_completion_tokens=1500
    )

    answer = response.choices[0].message.content

    if not answer:
        raise ValueError("Model tidak menghasilkan jawaban.")

    return answer


# ==========================================
# 5. MENJALANKAN PENGUJIAN
# ==========================================

def run_test(provider, model, function, prompt):

    start_time = time.perf_counter()

    try:
        answer = function(prompt)

        duration = time.perf_counter() - start_time

        return {
            "provider": provider,
            "model": model,
            "duration_seconds": round(duration, 3),
            "answer": answer,
            "status": "success",
            "error": None
        }

    except Exception as error:

        duration = time.perf_counter() - start_time

        return {
            "provider": provider,
            "model": model,
            "duration_seconds": round(duration, 3),
            "answer": None,
            "status": "failed",
            "error": str(error)
        }


# ==========================================
# 6. MENJALANKAN EKSPERIMEN UTAMA
# ==========================================

def main():

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY tidak ditemukan di file .env"
        )

    print("=" * 60)
    print("AI STUDY ASSISTANT - EKSPERIMEN MODEL AI")
    print("=" * 60)

    print("Provider: Groq")
    print("Model:", GROQ_MODEL)

    # Ekstraksi PDF
    document_text = extract_pdf_text(PDF_PATH)

    # Batas eksperimen awal
    if len(document_text) > 20000:
        raise ValueError(
            "PDF terlalu panjang untuk eksperimen awal. "
            "Maksimal 20.000 karakter."
        )

    # Struktur hasil eksperimen
    results = {
        "experiment_date": datetime.now().isoformat(),
        "pdf_file": PDF_PATH.name,
        "document_characters": len(document_text),

        "models": {
            "Groq": GROQ_MODEL
        },

        "tests": []
    }

    # Menjalankan tiga test case
    for test in TEST_QUESTIONS:

        print("\n" + "=" * 60)
        print("PENGUJIAN:", test["id"])
        print("KATEGORI:", test["category"])

        prompt = build_prompt(
            test["question"],
            document_text
        )

        print("\nMengirim pertanyaan ke Groq...")

        result = run_test(
            provider="Groq",
            model=GROQ_MODEL,
            function=ask_groq,
            prompt=prompt
        )

        result["test_id"] = test["id"]
        result["category"] = test["category"]

        results["tests"].append(result)

        print("Status:", result["status"])
        print(
            "Waktu:",
            result["duration_seconds"],
            "detik"
        )

        if result["status"] == "success":

            print("\nJAWABAN AI:")
            print(result["answer"])

        else:

            print("ERROR:", result["error"])

    # ======================================
    # 7. MENYIMPAN HASIL
    # ======================================

    RESULT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    RESULT_PATH.write_text(
        json.dumps(
            results,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    successful_tests = sum(
        1 for test in results["tests"]
        if test["status"] == "success"
    )

    print("\n" + "=" * 60)
    print("EKSPERIMEN SELESAI")
    print(
        f"Pengujian berhasil: {successful_tests}/"
        f"{len(TEST_QUESTIONS)}"
    )
    print("Hasil tersimpan di:", RESULT_PATH)
    print("=" * 60)


if __name__ == "__main__":
    main()

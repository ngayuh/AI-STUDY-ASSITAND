
# AI STUDY ASSISTANT
# Tahap 2: Eksperimen Pemilihan Model AI

TEST_QUESTIONS = [
    {
        "id": "TEST-01",
        "category": "Pemahaman Materi",
        "question": """
        Jelaskan konsep utama dari materi PDF ini
        menggunakan bahasa sederhana.

        Berikan:
        1. Pengertian.
        2. Penjelasan bertahap.
        3. Contoh penerapan.
        """
    },
    {
        "id": "TEST-02",
        "category": "Rangkuman Materi",
        "question": """
        Buat rangkuman dari materi PDF ini.

        Ketentuan:
        1. Ambil poin-poin penting.
        2. Jangan menghilangkan konsep utama.
        3. Gunakan bahasa yang mudah dipahami.
        4. Susun dengan judul dan subjudul.
        """
    },
    {
        "id": "TEST-03",
        "category": "Akurasi dan Halusinasi",
        "question": """
        Apakah dokumen ini menjelaskan tentang
        sejarah perkembangan teknologi komputer kuantum?

        Jika informasi tersebut tidak ditemukan
        dalam dokumen, katakan dengan jujur
        bahwa informasi tidak tersedia.
        """
    }
]

if __name__ == "__main__":
    for test in TEST_QUESTIONS:
        print("=" * 50)
        print("ID:", test["id"])
        print("Kategori:", test["category"])
        print("Pertanyaan:", test["question"])

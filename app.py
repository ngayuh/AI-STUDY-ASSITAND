import json
import time
import os
import re
import gradio as gr

from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY belum diatur di file .env")

client = Groq(api_key=GROQ_API_KEY)


# ==================================
# 1. MEMBACA DOKUMEN PDF
# ==================================

def extract_pdf(file_path):
    if not file_path:
        return [], "Silakan unggah dokumen PDF terlebih dahulu."

    try:
        reader = PdfReader(file_path)
        chunks = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if not text.strip():
                continue

            # Memecah teks menjadi bagian kecil
            paragraphs = re.split(r"\n\s*\n", text)

            current_chunk = ""

            for paragraph in paragraphs:
                paragraph = paragraph.strip()

                if not paragraph:
                    continue

                if len(current_chunk) + len(paragraph) > 1500:
                    if current_chunk:
                        chunks.append({
                            "page": page_number,
                            "text": current_chunk
                        })

                    current_chunk = paragraph
                else:
                    current_chunk += "\n" + paragraph

            if current_chunk:
                chunks.append({
                    "page": page_number,
                    "text": current_chunk
                })

        if not chunks:
            return [], "Teks PDF tidak berhasil dibaca."

        status = (
            f"Dokumen berhasil dibaca. "
            f"{len(reader.pages)} halaman, "
            f"{len(chunks)} bagian materi."
        )

        return chunks, status

    except Exception as error:
        return [], f"Gagal membaca PDF: {error}"


# ==================================
# 2. PENCARIAN BAGIAN DOKUMEN
# ==================================

def retrieve_context(question, chunks, top_k=4):
    stopwords = {
        "yang", "dan", "di", "ke", "dari", "apa",
        "bagaimana", "untuk", "dengan", "pada",
        "itu", "ini", "adalah", "atau", "saya"
    }

    keywords = {
        word.lower()
        for word in re.findall(r"\w+", question)
        if len(word) > 2 and word.lower() not in stopwords
    }

    scored_chunks = []

    for chunk in chunks:
        text = chunk["text"].lower()

        score = sum(
            len(re.findall(r"\b" + re.escape(word) + r"\b", text))
            for word in keywords
        )

        scored_chunks.append((score, chunk))

    scored_chunks.sort(key=lambda item: item[0], reverse=True)

    relevant = [
        chunk for score, chunk in scored_chunks[:top_k]
        if score > 0
    ]

    if not relevant:
        return ""

    context = ""

    for chunk in relevant:
        context += (
            f"\n[Sumber: Halaman {chunk['page']}]\n"
            f"{chunk['text']}\n"
        )

    return context


# ==================================
# 3. AI DOCUMENT TUTOR
# ==================================

def ask_ai(question, chunks, history):
    if not chunks:
        return history, "Unggah PDF terlebih dahulu."

    if not question.strip():
        return history, "Masukkan pertanyaan terlebih dahulu."

    context = retrieve_context(question, chunks)

    if not context:
        return history, (
            "Saya belum menemukan bagian dokumen "
            "yang relevan dengan pertanyaan tersebut."
        )

    prompt = f"""
Kamu adalah AI Study Assistant yang membantu mahasiswa belajar.

Gunakan hanya informasi yang tersedia pada konteks dokumen.

ATURAN:
1. Jawab menggunakan bahasa Indonesia.
2. Jelaskan konsep dengan sederhana dan bertahap.
3. Gunakan contoh jika didukung oleh dokumen.
4. Jangan mengarang informasi.
5. Jika informasi tidak tersedia, katakan dengan jujur.
6. Sebutkan halaman sumber jika tersedia.

KONTEKS DOKUMEN:
{context}

PERTANYAAN MAHASISWA:
{question}
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Kamu adalah tutor akademik yang teliti, "
                        "jujur, dan berorientasi pada sumber."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_completion_tokens=1200,
        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "Model tidak menghasilkan jawaban."

        history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ]

        return history, ""

    except Exception as error:
        return history, f"Terjadi kesalahan API: {error}"


def is_possible_heading(line):
    """Mendeteksi kemungkinan judul berdasarkan bentuk teks."""
    line = line.strip()

    if not line or len(line) < 4 or len(line) > 90:
        return False

    # Bukan kalimat panjang atau daftar
    if line[-1] in ".?!,:;":
        return False

    if line.startswith(("-", "•", "*", ">", "1.", "2.", "3.")):
        return False

    words = line.split()

    if len(words) > 12:
        return False

    # Judul dengan huruf kapital dominan
    letters = [c for c in line if c.isalpha()]
    if letters:
        uppercase_ratio = sum(c.isupper() for c in letters) / len(letters)
        if uppercase_ratio >= 0.65:
            return True

    # Judul pendek dengan pola Title Case
    if 1 <= len(words) <= 8:
        title_case = sum(
            word[0].isupper()
            for word in words
            if word and word[0].isalpha()
        )
        if title_case >= max(2, len(words) * 0.6):
            return True

    return False


def detect_sections(chunks, fallback_pages=5):
    """
    Mengelompokkan materi berdasarkan kemungkinan judul.
    Jika tidak ditemukan judul, gunakan kelompok halaman.
    """
    sections = []
    current_title = "Pendahuluan / Materi Awal"
    current_chunks = []
    heading_found = False

    for chunk in chunks:
        lines = chunk["text"].splitlines()
        content_lines = []

        for line in lines:
            clean_line = line.strip()

            if is_possible_heading(clean_line):
                heading_found = True

                if current_chunks:
                    sections.append({
                        "title": current_title,
                        "chunks": current_chunks
                    })

                current_title = clean_line
                current_chunks = []

            else:
                content_lines.append(line)

        content = "\n".join(content_lines).strip()

        if content:
            current_chunks.append({
                "page": chunk["page"],
                "text": content
            })

    if current_chunks:
        sections.append({
            "title": current_title,
            "chunks": current_chunks
        })

    # Jika judul tidak ditemukan, gunakan pembagian halaman
    if not heading_found:
        sections = []
        pages = {}

        for chunk in chunks:
            page = chunk["page"]
            pages.setdefault(page, "")
            pages[page] += "\n" + chunk["text"]

        page_numbers = sorted(pages.keys())

        for start in range(0, len(page_numbers), fallback_pages):
            selected_pages = page_numbers[start:start + fallback_pages]

            section_chunks = [
                {
                    "page": page,
                    "text": pages[page]
                }
                for page in selected_pages
            ]

            sections.append({
                "title": f"Bagian {len(sections) + 1}",
                "chunks": section_chunks
            })

    return sections


def summarize_document(chunks):
    if not chunks:
        return "Silakan unggah PDF terlebih dahulu."

    sections = detect_sections(chunks)

    if not sections:
        return "Tidak ditemukan materi yang dapat diringkas."

    results = []

    results.append("# Hasil Ringkasan Materi")
    results.append(
        f"Dokumen berhasil dibagi menjadi {len(sections)} bagian."
    )

    for index, section in enumerate(sections, start=1):
        title = section["title"]

        # Gabungkan isi bagian dan pertahankan nomor halaman
        source_text = ""

        for chunk in section["chunks"]:
            source_text += (
                f"\n[Halaman {chunk['page']}]\n"
                f"{chunk['text']}\n"
            )

        # Batasi ukuran konteks untuk mengurangi risiko token limit
        source_text = source_text[:6000]

        prompt = f"""
Kamu adalah AI Study Assistant untuk mahasiswa.

Tugas:
Buat ringkasan materi berdasarkan isi bagian dokumen berikut.

ATURAN:
1. Gunakan bahasa Indonesia yang mudah dipahami.
2. Pertahankan istilah akademik yang penting.
3. Jangan menambahkan informasi dari luar dokumen.
4. Jangan mengarang contoh atau definisi.
5. Ambil poin-poin penting dari materi.
6. Jelaskan istilah sulit jika dijelaskan dalam dokumen.
7. Sertakan nomor halaman sumber.
8. Jika informasi tidak tersedia, jangan mengarang.

FORMAT JAWABAN:

## Ringkasan
Jelaskan inti materi.

## Poin Penting
Tuliskan poin-poin utama.

## Istilah Penting
Jelaskan istilah penting yang ditemukan.

## Kesimpulan
Berikan kesimpulan berdasarkan materi.

## Sumber
Cantumkan halaman yang digunakan.

JUDUL BAGIAN:
{title}

ISI DOKUMEN:
{source_text}
"""

        try:
            response = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Kamu adalah tutor akademik yang teliti "
                            "dan hanya menggunakan sumber dokumen."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_completion_tokens=1200
            )

            answer = response.choices[0].message.content

            results.append(f"\n# {index}. {title}\n")
            results.append(answer or "Ringkasan tidak tersedia.")

        except Exception as error:
            results.append(
                f"\n# {index}. {title}\n"
                f"Gagal meringkas bagian ini: {error}"
            )

    return "\n\n".join(results)


def generate_quiz(chunks):
    if not chunks:
        return "Unggah dan baca PDF terlebih dahulu.", []

    # Gabungkan materi dari PDF
    source_text = ""

    for chunk in chunks:
        source_text += (
            f"\n[Halaman {chunk['page']}]\n"
            f"{chunk['text']}\n"
        )

    # Batasi konteks untuk menghemat TPM
    source_text = source_text[:3000]

    prompt = f"""
Buat tepat 5 soal pilihan ganda berdasarkan materi berikut.

1. Gunakan bahasa Indonesia.
2. Setiap soal memiliki 4 pilihan A, B, C, D.
3. Hanya ada satu jawaban benar.
4. Sertakan penjelasan dan halaman sumber.

Gunakan format JSON berikut secara PERSIS:

{{
  "questions": [
    {{
      "question": "Pertanyaan",
      "options": {{
        "A": "Pilihan A",
        "B": "Pilihan B",
        "C": "Pilihan C",
        "D": "Pilihan D"
      }},
      "correct_answer": "A",
      "explanation": "Penjelasan jawaban",
      "source_page": "Halaman 1"
    }}
  ]
}}

pastikan JSON valid.
Jangan gunakan Markdown.
Jangan menambahkan teks di luar JSON.

MATERI PDF:
{source_text}
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Kamu adalah pembuat soal akademik. "
                        "Keluarkan  JSON valid tanpa Markdown."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_completion_tokens=2500,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content

        if not content or not content.strip():
            return "AI memberikan respons kosong. Coba lagi nanti.", []

        # Bersihkan Markdown jika AI tetap menggunakannya
        content = content.strip()
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

        # Ambil objek JSON
        match = re.search(r"\{.*\}", content, re.DOTALL)

        if not match:
            print("Respons AI:", content[:1000])
            return "Respons AI bukan JSON yang valid.", []

        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError as e:
            print("JSON tidak valid:", error)
            print("Respons AI:", content)
            json_text = match.group(0)
            return (
                "format soal AI tidak valid. "
                "silakan coba lagi nanti.",
            )

        questions = data.get("questions", [])
        valid_questions = []

        for q in questions:
            options = q.get("options", {})

            if not all(
                key in options
                for key in ["A", "B", "C", "D"]
            ):
                continue

            if q.get("correct_answer") not in ["A", "B", "C", "D"]:
                continue

            if not q.get("question"):
                continue

            valid_questions.append(q)

        if not valid_questions:
            return "AI belum menghasilkan soal dengan format yang benar.", []

        valid_questions = valid_questions[:5]

        return (
            f"Berhasil membuat {len(valid_questions)} soal.",
            valid_questions
        )

    except Exception as error:
        error_text = str(error)
        print("Quiz error:", error_text)

        if "rate_limit" in error_text.lower() or "429" in error_text:
            return (
                "Batas token Groq sedang tercapai. "
                "Tunggu sekitar 60 detik sebelum mencoba lagi.",
                []
            )

        return f"Gagal membuat kuis: {error_text}", []


def prepare_quiz(chunks):
    status, questions = generate_quiz(chunks)

    if not questions:
        return (status, []) + tuple(
            item
            for _ in range(5)
            for item in (
                gr.update(value="", visible=False),
                gr.update(choices=[], value=None, visible=False)
            )
        )

    # Batasi menjadi 5 soal untuk satu sesi kuis
    questions = questions[:5]

    outputs = [status, questions]

    for i in range(5):
        if i < len(questions):
            q = questions[i]

            question_text = (
                f"### Soal {i + 1}\n\n{q['question']}"
            )

            options = [
                f"{key}. {value}"
                for key, value in q["options"].items()
            ]

            outputs.extend([
                gr.update(value=question_text, visible=True),
                gr.update(
                    choices=options,
                    value=None,
                    visible=True
                )
            ])
        else:
            outputs.extend([
                gr.update(value="", visible=False),
                gr.update(
                    choices=[],
                    value=None,
                    visible=False
                )
            ])

    return tuple(outputs)


def check_quiz(questions, *answers):
    if not questions:
        return "Silakan buat kuis terlebih dahulu."

    if any(not answer for answer in answers[:len(questions)]):
        return "⚠️ Jawab semua pertanyaan terlebih dahulu."

    score = 0
    results = ["# Hasil Evaluasi Kuis"]

    for i, question in enumerate(questions):
        selected = answers[i].split(".", 1)[0].strip()
        correct = question["correct_answer"].strip()

        if selected == correct:
            score += 1
            status = "✅ Benar"
        else:
            status = "❌ Salah"

        results.append(
            f"""
### Soal {i + 1} — {status}

**{question['question']}**

Jawaban kamu: {selected}

Jawaban benar: {correct}. {question['options'][correct]}

**Pembahasan:** {question['explanation']}

**Sumber:** {question.get('source_page', 'Tidak dicantumkan')}
"""
        )

    total = len(questions)
    nilai = round((score / total) * 100)

    results.insert(
        1,
        f"## Nilai: {nilai}/100 ({score}/{total} benar)"
    )

    return "\n\n".join(results)


def evaluate_learning(questions, *answers):
    if not questions:
        return "Belum ada hasil kuis untuk dievaluasi."

    if any(not answer for answer in answers[:len(questions)]):
        return "Jawab semua pertanyaan terlebih dahulu."

    total = len(questions)
    correct_count = 0
    wrong_topics = []

    for i, question in enumerate(questions):
        selected = answers[i].split(".", 1)[0].strip()
        correct = question["correct_answer"].strip()

        if selected == correct:
            correct_count += 1
        else:
            wrong_topics.append({
                "question": question["question"],
                "section": question.get(
                    "section", "Materi umum"
                ),
                "source_page": question.get(
                    "source_page", "Tidak diketahui"
                )
            })

    score = round((correct_count / total) * 100)
    percentage = score

    if percentage >= 80:
        level = "Sangat Baik"
        recommendation = (
            "Pertahankan pemahaman dan lanjutkan "
            "ke materi berikutnya."
        )
    elif percentage >= 60:
        level = "Cukup"
        recommendation = (
            "Pelajari kembali beberapa konsep yang "
            "belum dikuasai."
        )
    else:
        level = "Perlu Belajar Lagi"
        recommendation = (
            "Ulangi materi dasar dan kerjakan kuis "
            "kembali setelah belajar."
        )

    result = [
        "# Learning Evaluation",
        f"## Nilai: {score}/100",
        f"**Jawaban benar:** {correct_count}/{total}",
        f"**Tingkat pemahaman:** {level}",
        f"**Persentase:** {percentage}%",
        "## Rekomendasi",
        recommendation
    ]

    if wrong_topics:
        result.append("## Materi yang Perlu Dipelajari Ulang")

        for item in wrong_topics:
            result.append(
                f"- **{item['question']}** "
                f"(Halaman: {item['source_page']})"
            )
    else:
        result.append(
            "## Hasil\nSemua soal dijawab dengan benar!"
        )

    return "\n\n".join(result)


with gr.Blocks(
    title="AI Study Assistant",
    theme=gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate"
    ),
    css="""
        .gradio-container {
            max-width: 1200px !important;
            margin: auto !important;
        }
        .main-header {
            padding: 28px;
            border-radius: 16px;
            background: linear-gradient(120deg, #102a56, #2563eb);
            color: white;
            margin-bottom: 20px;
        }
        .main-header h1, .main-header p {
            color: white !important;
        }
        .section-card {
            border-radius: 14px;
            padding: 16px;
        }
        """
) as demo:
    gr.HTML("""
    <div class="main-header">
        <h1>AI Study Assistant</h1>
        <p>Your Personal AI Learning Space</p>
        <p>Belajar lebih mudah dengan bantuan kecerdasan buatan.</p>
    </div>
    """)

    chunks_state = gr.State([])

    # UPLOAD DOKUMEN
    with gr.Group():
        gr.Markdown("## 📚 Materi Pembelajaran")
        gr.Markdown(
            "Unggah dokumen PDF untuk memulai sesi belajar."
        )

        with gr.Row():
            pdf_input = gr.File(
                label="Pilih Materi PDF",
                file_types=[".pdf"],
                type="filepath"
            )

            upload_button = gr.Button(
                "📖 Baca Dokumen",
                variant="primary"
            )

        document_status = gr.Textbox(
            label="Status Dokumen",
            interactive=False
        )

    upload_button.click(
        fn=extract_pdf,
        inputs=pdf_input,
        outputs=[chunks_state, document_status]
    )

    gr.Markdown("---")

    # FITUR PEMBELAJARAN
    with gr.Tabs():

        # TAB 1: AI DOCUMENT TUTOR
        with gr.Tab("💬 AI Document Tutor"):
            gr.Markdown("## Tanyakan Materimu")
            gr.Markdown(
                "Diskusikan isi dokumen PDF bersama AI."
            )

            chatbot = gr.Chatbot(
                height=480,
                show_label=False
            )

            question_input = gr.Textbox(
                label="Pertanyaan",
                placeholder="Contoh: Jelaskan apa itu algoritma...",
                lines=2
            )

            ask_button = gr.Button(
                "Kirim Pertanyaan",
                variant="primary"
            )

            ask_button.click(
                fn=ask_ai,
                inputs=[question_input, chunks_state, chatbot],
                outputs=[chatbot, question_input]
            )

            question_input.submit(
                fn=ask_ai,
                inputs=[question_input, chunks_state, chatbot],
                outputs=[chatbot, question_input]
            )

        # TAB 2: AI SUMMARIZER
        with gr.Tab("📄 AI Summarizer"):
            gr.Markdown("## Ringkasan Materi")
            gr.Markdown(
                "Buat ringkasan berdasarkan judul bagian "
                "yang terdeteksi secara otomatis."
            )

            summarize_button = gr.Button(
                "Buat Ringkasan",
                variant="primary"
            )

            summary_output = gr.Markdown(
                label="Hasil Ringkasan"
            )

            summarize_button.click(
                fn=summarize_document,
                inputs=[chunks_state],
                outputs=summary_output
            )

        # TAB 3: AI QUIZ GENERATOR
        with gr.Tab("🧠 AI Quiz Generator"):
            gr.Markdown("## Uji Pemahaman")
            gr.Markdown(
                "Buat lima soal pilihan ganda dari materi PDF."
            )

            quiz_button = gr.Button(
                "Buat Kuis dari PDF",
                variant="primary"
            )

            quiz_status = gr.Markdown()
            quiz_state = gr.State([])

            question_components = []
            answer_components = []

            for i in range(5):
                with gr.Group():
                    question = gr.Markdown(visible=False)

                    answer = gr.Radio(
                        choices=[],
                        label=f"Jawaban soal {i + 1}",
                        visible=False
                    )

                question_components.append(question)
                answer_components.append(answer)

            check_button = gr.Button(
                "Periksa Jawaban",
                variant="primary"
            )

            quiz_result = gr.Markdown()

            evaluation_button = gr.Button(
                "Evaluasi Pemahaman",
                variant="secondary"
            )

            evaluation_output = gr.Markdown()

            quiz_button.click(
                fn=prepare_quiz,
                inputs=[chunks_state],
                outputs=[
                    quiz_status,
                    quiz_state
                ] + [
                    component
                    for pair in zip(
                        question_components,
                        answer_components
                    )
                    for component in pair
                ]
            )

            check_button.click(
                fn=check_quiz,
                inputs=[quiz_state] + answer_components,
                outputs=[quiz_result]
            )

            evaluation_button.click(
                fn=evaluate_learning,
                inputs=[quiz_state] + answer_components,
                outputs=[evaluation_output]
            )


if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", 7861)),
        share=False,
        show_error=True,
    )

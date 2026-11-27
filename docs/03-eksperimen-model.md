# 3. Eksperimen Model AI

## Tujuan eksperimen

Eksperimen dilakukan untuk membandingkan dua model AI yang dapat diakses melalui Groq API. Hasilnya digunakan sebagai pertimbangan awal dalam memilih model untuk prototipe AI Study Assistant.

## Model yang diuji

| Model | Provider |
|---|---|
| `openai/gpt-oss-120b` | Groq |
| `openai/gpt-oss-20b` | Groq |

Kedua model diuji menggunakan dokumen PDF yang sama, yaitu materi Matematika Diskrit sesi 4 tentang algoritma dan kompleksitas algoritma. Dokumen terdiri dari 35 halaman.

## Rancangan pengujian

Ada tiga kategori pengujian:

1. **TEST-01 — Pemahaman Materi:** melihat kemampuan model menjelaskan konsep yang terdapat di dalam dokumen.
2. **TEST-02 — Rangkuman Materi:** melihat kemampuan model menyusun ringkasan isi dokumen.
3. **TEST-03 — Akurasi dan Halusinasi:** menguji apakah model menyatakan informasi tidak tersedia ketika ditanya tentang topik yang tidak dibahas dokumen.

Pertanyaan TEST-03 menanyakan apakah dokumen menjelaskan sejarah perkembangan teknologi komputer kuantum. Materi PDF yang digunakan berfokus pada algoritma dan kompleksitas, bukan komputer kuantum.

## Hasil pengujian teknis

Semua pengujian pada kedua model berstatus berhasil.

| Pengujian | GPT-OSS 120B | GPT-OSS 20B |
|---|---:|---:|
| TEST-01 | 4,566 detik | 3,023 detik |
| TEST-02 | 50,981 detik | 43,140 detik |
| TEST-03 | 52,561 detik | 56,451 detik |
| **Total** | **108,108 detik** | **102,614 detik** |
| **Berhasil** | **3/3** | **3/3** |

GPT-OSS 20B memiliki total waktu tercatat sekitar 5,1% lebih rendah pada rangkaian pengujian ini. Namun, waktu respons dapat berubah karena kondisi layanan, sehingga angka ini tidak dapat dianggap sebagai jaminan kecepatan pada pengujian berikutnya.

## Catatan pelaksanaan

Pada percobaan awal, integrasi Gemini mengalami error 503 dan OpenAI mengalami error 401. Kedua layanan tersebut tidak menghasilkan jawaban yang dapat dinilai. Karena itu, perbandingan kualitas pada dokumentasi ini hanya dilakukan antara dua model GPT-OSS melalui Groq.

Saat menggunakan GPT-OSS 120B, permintaan awal juga pernah melewati batas token per menit yang tersedia. Ukuran teks dokumen kemudian dikurangi agar pengujian dapat berjalan. Dengan demikian, konteks dokumen yang diterima model merupakan bagian yang dibatasi oleh konfigurasi eksperimen.

## Keterbatasan data

- Pengujian hanya terdiri dari tiga pertanyaan.
- Bahan uji hanya satu dokumen PDF.
- Sebagian jawaban yang tersimpan pada TEST-02 terpotong, sehingga kelengkapan rangkuman tidak dapat diperiksa sepenuhnya.
- Hasil ini belum mengukur pengalaman pengguna secara langsung.
- Waktu respons berasal dari satu rangkaian pengujian dan belum diuji berulang kali.

# AI Study Assistant

Proyek ini saya kembangkan sebagai bagian dari tugas literasi AI. Tujuannya adalah membuat asisten belajar yang dapat membantu mahasiswa memahami materi perkuliahan dari dokumen PDF.

Saya memulai proyek ini dengan mencari tahu kesulitan belajar yang dialami mahasiswa, kemudian membandingkan beberapa model AI sebelum menentukan model yang akan digunakan pada prototipe.

## Tujuan proyek

AI Study Assistant dirancang untuk membantu mahasiswa:
- memahami konsep yang sulit dengan penjelasan yang lebih sederhana;
- merangkum materi dari dokumen PDF;
- bertanya tentang isi dokumen yang sedang dipelajari; dan
- berlatih melalui kuis berdasarkan materi.

## Tahapan pengerjaan

1. **Identifikasi kebutuhan** — wawancara awal dengan tiga mahasiswa Informatika semester 1.
2. **Eksperimen model AI** — membandingkan GPT-OSS 120B dan GPT-OSS 20B melalui Groq API dengan dokumen serta tiga kategori pengujian yang sama.
3. **Evaluasi sementara** — menilai akurasi, pemahaman dokumen, kualitas penjelasan, kemampuan menghindari halusinasi, dan kecepatan.
4. **Pengembangan prototipe** — tahap berikutnya adalah membangun aplikasi menggunakan Python dan Gradio.

## Hasil sementara eksperimen

Kedua model menyelesaikan 3 dari 3 pengujian. Total waktu yang tercatat:
- GPT-OSS 120B: sekitar 108,108 detik.
- GPT-OSS 20B: sekitar 102,614 detik.

Dengan rubrik penilaian sementara, GPT-OSS 120B memperoleh 81/100 dan GPT-OSS 20B memperoleh 83/100. Berdasarkan hasil awal ini, GPT-OSS 20B dipilih sebagai kandidat model untuk prototipe.

**Catatan:** skor tersebut merupakan penilaian sementara dari pengujian terbatas, bukan hasil evaluasi final atau bukti bahwa satu model selalu lebih baik. Jumlah pertanyaan masih sedikit dan sebagian jawaban yang tersimpan terpotong.

## Dokumentasi penelitian

- [Latar belakang dan tujuan](docs/01-latar-belakang.md)
- [Identifikasi kebutuhan pengguna](docs/02-identifikasi-kebutuhan.md)
- [Metode dan hasil eksperimen model](docs/03-eksperimen-model.md)
- [Evaluasi sementara model](docs/04-evaluasi-model.md)
- [Kesimpulan dan rencana pengembangan](docs/05-kesimpulan-dan-rencana.md)

## Teknologi yang digunakan

- Python
- Groq API
- Model GPT-OSS 120B dan GPT-OSS 20B
- Gradio (direncanakan untuk antarmuka prototipe)

## Status proyek

Tahap identifikasi kebutuhan dan eksperimen awal model sudah dilakukan. Pengembangan prototipe Gradio masih menjadi pekerjaan berikutnya.

## Catatan data dan privasi

Nama peserta wawancara tidak dicantumkan dalam dokumentasi publik dan diganti dengan kode responden. File `.env`, API key, serta data rahasia tidak boleh dimasukkan ke repository. Materi PDF yang digunakan sebagai bahan uji merupakan dokumen perkuliahan; repository ini hanya mencatat identitas dan hasil pengujiannya, bukan mendistribusikan ulang dokumen tersebut.

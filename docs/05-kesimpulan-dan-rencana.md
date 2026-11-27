# 5. Kesimpulan dan Rencana Pengembangan

## Kesimpulan sementara

Dari tahap identifikasi kebutuhan, tiga mahasiswa Informatika semester 1 yang diwawancarai menyampaikan kebutuhan bantuan untuk memahami materi perkuliahan. Fitur yang paling banyak muncul adalah penjelasan dokumen, rangkuman, dan tanya jawab berdasarkan materi. Kebutuhan kuis juga muncul dalam wawancara.

Pada eksperimen awal, GPT-OSS 120B dan GPT-OSS 20B sama-sama berhasil menyelesaikan tiga pengujian. Keduanya dapat menjelaskan materi, membuat rangkuman, dan menyatakan bahwa informasi tentang komputer kuantum tidak tersedia dalam dokumen yang digunakan.

Berdasarkan rubrik sementara, GPT-OSS 20B memperoleh nilai 83/100 dan GPT-OSS 120B memperoleh 81/100. GPT-OSS 20B juga mencatat total waktu yang sedikit lebih rendah. Dengan mempertimbangkan hasil tersebut, saya memilih GPT-OSS 20B sebagai kandidat model untuk pengembangan prototipe awal.

Pemilihan ini masih bersifat sementara. Pengujian belum cukup luas untuk menyimpulkan bahwa GPT-OSS 20B selalu lebih baik dalam semua kebutuhan pembelajaran.

## Rencana pengembangan

Tahap berikutnya adalah membangun prototipe menggunakan Python dan Gradio dengan fitur awal:

1. Unggah dokumen PDF.
2. Tanya jawab dan penjelasan materi berdasarkan dokumen.
3. Pembuatan rangkuman.
4. Pembuatan kuis dari materi.

Dalam pengembangan, jawaban AI perlu diarahkan agar tetap berpegang pada isi dokumen. Jika informasi tidak ditemukan, sistem sebaiknya menyampaikan keterbatasan tersebut daripada membuat jawaban sendiri.

## Pengembangan dan evaluasi lanjutan

Setelah prototipe dapat digunakan, rencana berikutnya adalah:

- menguji aplikasi dengan beberapa pengguna;
- memeriksa kesesuaian jawaban dengan sumber dokumen;
- mengevaluasi kualitas rangkuman dan kuis;
- mencatat kesalahan atau jawaban yang tidak didukung dokumen; dan
- memperbaiki aplikasi berdasarkan hasil pengujian.

## Penutup

Proyek AI Study Assistant masih dalam tahap pengembangan. Hasil penelitian awal digunakan sebagai dasar untuk menentukan fitur dan model AI yang akan dicoba pada prototipe. Saya akan memperbarui dokumentasi ini seiring bertambahnya hasil pengembangan dan pengujian.

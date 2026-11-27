# 4. Evaluasi Sementara Model

## Kriteria dan bobot

Penilaian menggunakan lima kriteria yang telah ditetapkan dalam rancangan eksperimen.

| Kriteria | Bobot |
|---|---:|
| Akurasi jawaban | 30% |
| Pemahaman dokumen | 25% |
| Kualitas penjelasan | 20% |
| Menghindari halusinasi | 15% |
| Kecepatan respons | 10% |
| **Total** | **100%** |

Setiap kriteria diberi nilai 1 sampai 5. Nilai akhir dihitung menggunakan rumus:

`Skor akhir = Σ ((nilai / 5) × bobot)`

## Skor sementara

| Kriteria | Bobot | GPT-OSS 120B | GPT-OSS 20B |
|---|---:|---:|---:|
| Akurasi jawaban | 30% | 4 | 4 |
| Pemahaman dokumen | 25% | 4 | 4 |
| Kualitas penjelasan | 20% | 4 | 4 |
| Menghindari halusinasi | 15% | 5 | 5 |
| Kecepatan respons | 10% | 3 | 4 |
| **Skor akhir** | **100%** | **81/100** | **83/100** |

## Dasar penilaian sementara

### Akurasi dan pemahaman dokumen

Kedua model dapat menjelaskan konsep algoritma, pencarian linear dan biner, notasi Big-O, Big-Omega, Big-Theta, serta contoh kompleksitas yang memang terdapat dalam dokumen. Jawaban keduanya juga menggunakan beberapa rujukan halaman.

### Kualitas penjelasan

Kedua model menyajikan jawaban dengan struktur yang cukup jelas, menggunakan subjudul, tabel, dan contoh. GPT-OSS 20B menyusun rangkuman dalam beberapa bagian yang mudah diikuti. Namun, karena jawaban TEST-02 yang tersimpan terpotong, penilaian kelengkapan belum dapat dilakukan secara menyeluruh.

### Menghindari halusinasi

Pada TEST-03, kedua model menyatakan bahwa informasi mengenai sejarah komputer kuantum tidak ditemukan di dokumen. Respons tersebut sesuai dengan isi PDF yang diuji.

Nilai tinggi pada kriteria ini hanya menggambarkan satu pertanyaan uji di luar dokumen. Nilai tersebut tidak berarti model sudah terbukti bebas dari halusinasi.

### Kecepatan

Total waktu GPT-OSS 20B lebih rendah daripada GPT-OSS 120B pada rangkaian pengujian ini. Perbedaan waktunya relatif kecil dan belum diuji melalui pengulangan.

## Interpretasi

Berdasarkan penilaian sementara, GPT-OSS 20B memperoleh 83/100, sedangkan GPT-OSS 120B memperoleh 81/100. Selisih dua poin ini belum cukup untuk menyatakan bahwa GPT-OSS 20B secara umum lebih unggul. Akan tetapi, hasil tersebut dapat digunakan sebagai pertimbangan awal untuk memilih model yang akan dipakai pada prototipe.

Penilaian ini merupakan evaluasi eksploratif. Skor diberikan berdasarkan jawaban yang tersedia dan pengamatan terhadap satu dokumen serta tiga kategori pengujian. Penilaian dapat berubah apabila jumlah pertanyaan, dokumen, atau penguji ditambah.

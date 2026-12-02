# Datalaju SQL Practice Lab

[Buka aplikasi / Open the lab](https://subhanaristiadi.github.io/datalaju-sql-practice-lab/)

75 latihan PostgreSQL untuk dataset simulasi SaaS/B2B Datalaju. UI mempertahankan layout dan tema [Klinik Medinara SQL Practice Lab](https://github.com/subhanaristiadi/klinikmedinara-sql-practice-lab), dengan pilihan Bahasa Indonesia/English untuk antarmuka, soal, dan ketentuan analisis.

## Berlatih

Pilih soal, buka **Lihat Skema Data**, tulis SQL lalu **Jalankan kueri** atau **Validasi jawaban**. Validasi membandingkan nama dan urutan kolom, isi baris, duplikasi, dan NULL terhadap SQL acuan. Urutan baris bebas; gunakan alias pada bagian kolom hasil. Semua SQL ekuivalen dapat diterima.

Progres, jawaban, catatan, bahasa, dan dark mode tersimpan di browser. Ekspor/impor progres tersedia. Tidak ada akun pengguna atau sinkronisasi antarperangkat. Koneksi awal bisa membutuhkan waktu ketika layanan gratis Render sedang tidur; gunakan **Coba hubungkan lagi** bila diperlukan.

## Materi

- **DL-01–DL-65**: seluruh [business questions asli](docs/datalaju_business_questions.md), urutan dan teks Indonesia dipertahankan.
- **DL-66–DL-75**: cumulative revenue, pertumbuhan bulanan, rolling revenue, konsentrasi pelanggan, payment pertama, retensi kohort, jeda event, aktivitas per jam/hari, ranking industri, dan konsistensi company event/user.
- Setiap soal memiliki judul, pertanyaan, definisi metrik, cakupan, tabel, kolom hasil, dan SQL acuan.
- Pertanyaan terbuka dioperasionalkan menjadi output SQL yang eksplisit. Indikator churn adalah asosiasi/proxy, bukan model prediksi atau klaim kausal.
- Dataset tidak memiliki identitas fitur: DL-44 menghitung jangkauan `feature_used`, tanpa mengarang nama atau peringkat fitur.

## Data

| Tabel | Baris | Grain |
| --- | ---: | --- |
| companies | 200 | Perusahaan |
| users | 1.000 | Pengguna |
| subscriptions | 250 | Subscription |
| payments | 500 | Payment attempt |
| events | 5.000 | Event |

Total 7.000 baris dari lima CSV lokal. Nama/email pengguna tidak dimuat ke lab publik. ID, nilai analitis, NULL, dan ketidaksesuaian pemetaan company dipertahankan untuk audit. CSV asli tidak dipublikasikan di repo. [Data reference asli](docs/datalaju_data_reference.md) menjelaskan sumber; skema lab berbeda hanya karena penghapusan `users.name` dan `users.email`.

MRR companies dan subscriptions mempunyai grain berbeda. Revenue terealisasi memakai payment `success`. `events.company_id` dipakai untuk atribusi company kecuali soal secara eksplisit menyatakan lain. Tidak ada pembetulan mismatch secara diam-diam. Tanggal acuan berbasis dataset, sehingga jawaban stabil dari waktu ke waktu.

## Arsitektur

- Frontend statis: GitHub Pages, diterbitkan melalui GitHub Actions; hanya `index.html`, `i18n.js`, `exercises.json`, dan `.nojekyll` masuk artifact Pages.
- API Flask + Gunicorn: Render, akun kedua, service `datalaju-sql-lab-api`.
- PostgreSQL: project Neon `datalaju-sql-practice-lab`, akun kedua. Credential backend menggunakan role khusus `datalaju_reader` (SELECT-only), bukan pemilik database.
- Validasi AST PostgreSQL menolak mutasi, multi-statement, locking, dan fungsi di luar allowlist analitis. Transaksi read-only dan privilege database menjadi lapisan terpisah. Batas hasil default 1.500 baris, 1 MB, timeout SQL 10 detik, maksimal 3 kueri bersamaan per worker dan 20 permintaan/menit per endpoint/IP. Gunicorn memakai satu worker. Batas IP dapat dibagi oleh pengguna di balik proxy.
- Secrets hanya di environment Render; tidak ada credential database di browser atau repo. Infrastruktur dikelola langsung melalui Render, bukan Blueprint terpisah.

## Pengembangan dan pengujian

1. `python -m pip install -r requirements.txt`
2. Buat database kosong. `python seed.py <folder-csv>` meminta owner URL dan password baru role pembaca melalui prompt tersembunyi. Impor atomik dan menolak skema public yang sudah berisi tabel.
3. Set environment `DATABASE_URL` ke URL role pembaca; `REQUIRE_NON_SUPERUSER=true`.
4. `python scripts/verify_database.py` mengeksekusi seluruh 75 SQL dan memeriksa kolom serta batas baris. Jika mengubah kurikulum: `python scripts/build_exercises.py`, kemudian `python scripts/verify_database.py --finalize`.
5. `python -m unittest discover -s tests -v` menjalankan uji parser, pembanding hasil, kurikulum, API, dan role database (uji live memerlukan `DATABASE_URL`).
6. `python server.py` untuk API lokal; untuk frontend sajikan tiga aset frontend melalui HTTP pada port 5500, dengan `API_BASE` di `index.html` disesuaikan bila menggunakan API lokal.

Render build: `pip install -r requirements.txt`. Start: `gunicorn server:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 150`. Environment: `DATABASE_URL`, `REQUIRE_NON_SUPERUSER=true`, `CORS_ALLOWED_ORIGINS=https://subhanaristiadi.github.io`. Perubahan schema/seed tidak dijalankan otomatis saat deploy.

## English

A 75-exercise PostgreSQL lab for the Datalaju SaaS dataset. All 65 original business questions are preserved and supplemented with 10 advanced exercises. Switch the language selector to English to translate the interface, questions, and analytical instructions. Run SQL against the real Neon database through a read-only Render API; validate equivalent results, reveal reference SQL, and save/export your learning progress locally.

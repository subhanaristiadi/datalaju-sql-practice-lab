/* UI translations; SQL identifiers and result values intentionally retain their original spelling. */
const UI_ID = {
  'Cloud SQL learning · PostgreSQL on Neon':'Belajar SQL di cloud · PostgreSQL di Neon',
  'Dataset Source: ':'Sumber dataset: ',
  'Dark mode':'Mode gelap',
  'Your learning progress':'Progres belajar Anda',
  'Saved in this browser only':'Tersimpan hanya di browser ini',
  'Completed':'Selesai','Exercises':'Soal','Progress':'Progres',
  'Search exercises…':'Cari soal…','Search exercises':'Cari soal',
  'All topics':'Semua topik','All difficulties':'Semua tingkat kesulitan','All status':'Semua status',
  'Not completed':'Belum selesai','Beginner':'Pemula','Intermediate':'Menengah','Advanced':'Lanjutan',
  'Export progress':'Ekspor progres','Import progress':'Impor progres','Reset progress':'Reset progres',
  '← Previous':'← Sebelumnya','Next →':'Berikutnya →','Business question':'Pertanyaan bisnis',
  'Business question language':'Bahasa aplikasi dan soal','Required tables':'Tabel yang diperlukan',
  'Analytical grain':'Unit analisis','Expected output':'Kolom hasil yang diharapkan',
  'View Data Schema':'Lihat Skema Data','Hide Data Schema':'Sembunyikan Skema Data',
  'Five tables, 7,000 rows. Dates use PostgreSQL date/time types. User names and emails are excluded. NULLs and company mapping mismatches are retained for auditing.':'Lima tabel, 7.000 baris. Tanggal memakai tipe date/time PostgreSQL. Nama dan email pengguna tidak disertakan. NULL dan ketidaksesuaian company dipertahankan untuk latihan audit.',
  'SQL editor':'Editor SQL','Ctrl/⌘ + Enter to run':'Ctrl/⌘ + Enter untuk menjalankan',
  'Write a PostgreSQL SELECT query…':'Tulis kueri SELECT PostgreSQL…',
  'Run query':'Jalankan kueri','Validate answer':'Validasi jawaban','Save answer':'Simpan jawaban',
  'Copy SQL':'Salin SQL','Reset editor':'Reset editor','Reveal reference SQL':'Lihat SQL acuan',
  'Query results':'Hasil kueri','No query executed yet':'Belum ada kueri dijalankan',
  'Run a query to see actual rows returned by your Datalaju PostgreSQL database on Neon.':'Jalankan kueri untuk melihat data aktual dari database PostgreSQL Datalaju di Neon.',
  'Answer validation':'Validasi jawaban',
  'Validation executes your SQL and the trusted server-side reference query independently. Equivalent SQL can pass when its output satisfies the exercise policy.':'Validasi menjalankan SQL Anda dan SQL acuan secara terpisah. SQL yang berbeda dapat lulus jika nama dan urutan kolom serta isi barisnya sama. Urutan baris bebas.',
  'Not validated yet.':'Belum divalidasi.','Personal notes':'Catatan pribadi',
  'Record what you learned, mistakes, and business insights…':'Catat hal yang dipelajari, kesalahan, dan insight bisnis…',
  'Save notes':'Simpan catatan','Saved locally.':'Tersimpan di browser.',
  'Queries run on PostgreSQL with read-only access to the practice dataset.':'Kueri dijalankan di PostgreSQL dengan akses baca saja ke dataset latihan.',
  'In progress':'Sedang dikerjakan','Relationship: ':'Relasi: ',
  '● PostgreSQL connected':'● PostgreSQL terhubung','Checking API and database…':'Memeriksa API dan database…',
  'Checking the SQL connection…':'Memeriksa koneksi SQL…','● Database unavailable':'● Database tidak tersedia',
  '● Could not verify the SQL connection':'● Koneksi SQL belum dapat diverifikasi','Retry connection':'Coba hubungkan lagi',
  'Exercises could not be loaded':'Soal tidak dapat dimuat','Refresh the page to retry.':'Muat ulang halaman untuk mencoba lagi.',
  'The API returned an unreadable response. Please retry.':'Respons API tidak dapat dibaca. Coba lagi.',
  'Enter a SQL query first.':'Tulis kueri SQL terlebih dahulu.',
  'Executing and validating…':'Menjalankan dan memvalidasi…','Executing query…':'Menjalankan kueri…',
  'Query executed. Validation result is shown separately.':'Kueri dijalankan. Lihat hasil validasi di bawah.',
  'Query succeeded, but displayed rows are truncated.':'Kueri berhasil; jumlah baris tampilan dibatasi.',
  'Query executed successfully.':'Kueri berhasil dijalankan.',
  'Validation could not be completed: ':'Validasi tidak dapat diselesaikan: ',
  'The query returned no columns.':'Kueri tidak menghasilkan kolom.',
  'Query executed successfully: zero rows returned.':'Kueri berhasil: tidak ada baris hasil.',
  'SQL answer saved in this browser.':'Jawaban SQL tersimpan di browser ini.',
  'SQL copied.':'SQL tersalin.','Clipboard access unavailable; select and copy the SQL manually.':'Clipboard tidak tersedia; pilih dan salin SQL secara manual.',
  'Clear the current editor? Saved answer and notes will remain.':'Kosongkan editor? Jawaban tersimpan dan catatan tetap ada.',
  'Reveal the reference SQL for this exercise?':'Tampilkan SQL acuan untuk soal ini?',
  'Reference SQL revealed. Try to solve the exercise before using it next time.':'SQL acuan ditampilkan. Coba kerjakan sendiri sebelum membukanya lagi.',
  'Unsupported or invalid progress file.':'File progres tidak didukung atau tidak valid.',
  'Progress imported.':'Progres berhasil diimpor.','Import failed: ':'Impor gagal: ',
  'Permanently clear all saved answers, notes, and completion status in this browser?':'Hapus seluruh jawaban, catatan, dan status selesai yang tersimpan di browser ini?',
  'Correct: your result matches the reference output.':'Benar: hasil Anda sesuai dengan hasil acuan.',
  'Result column names or order do not match the expected output.':'Nama atau urutan kolom hasil belum sesuai dengan kolom yang diharapkan.',
  'Column count differs from the expected output.':'Jumlah kolom berbeda dari hasil acuan.',
  'The query ran, but the result differs from the reference. Check filters, joins, grouping, duplicates, NULLs, and sorting.':'Kueri berhasil, tetapi hasil belum sesuai acuan. Periksa filter, JOIN, pengelompokan, duplikasi, dan NULL.',
  'Validation is inconclusive because a result exceeded the row limit.':'Validasi belum dapat ditentukan karena hasil melebihi batas baris.',
  'Too many requests. Please wait before trying again.':'Terlalu banyak permintaan. Tunggu sebelum mencoba lagi.',
  'Query timed out. Simplify the query and retry.':'Waktu kueri habis. Sederhanakan kueri dan coba lagi.',
  'Query rejected or invalid':'Kueri ditolak atau tidak valid','PostgreSQL rejected the query':'PostgreSQL menolak kueri',
  'Submit a single SELECT statement or SELECT-based CTE.':'Kirim satu pernyataan SELECT atau CTE berbasis SELECT.',
  'CTEs must be read-only.':'CTE harus bersifat baca saja.',
  'Table creation and row locking are disabled.':'Pembuatan tabel dan penguncian baris dinonaktifkan.',
  'The query service is busy. Retry shortly.':'Layanan kueri sibuk. Coba beberapa saat lagi.',
  'Unknown exercise ID.':'ID soal tidak dikenal.',
  'Database query failed. Check column names, permissions, and query complexity.':'Kueri database gagal. Periksa kolom, izin akses, dan kompleksitas kueri.',
  'Reference query validation is unavailable. Check the live schema and database role.':'Validasi acuan tidak tersedia. Periksa skema database dan role.',
  'Browser storage unavailable. Progress is kept for this session; export it before closing.':'Penyimpanan browser tidak tersedia. Progres tersimpan selama sesi ini; ekspor sebelum menutup.',
  'No exercises match these filters.':'Tidak ada soal yang sesuai dengan filter.',
};
function language(){return document.getElementById('questionLanguage')?.value || 'id'}
function t(text){
  if(language()==='en') return text;
  if(UI_ID[text]) return UI_ID[text];
  let m=text.match(/^Row count differs: expected (\d+), received (\d+)\.$/);
  if(m)return `Jumlah baris berbeda: diharapkan ${m[1]}, diterima ${m[2]}.`;
  return text;
}
function applyUILanguage(){
  document.documentElement.lang=language();
  document.querySelectorAll('[data-i18n]').forEach(el=>el.textContent=t(el.dataset.i18n));
  document.querySelectorAll('[data-i18n-placeholder]').forEach(el=>el.placeholder=t(el.dataset.i18nPlaceholder));
  document.querySelectorAll('[data-i18n-label]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.i18nLabel)));
}

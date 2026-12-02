# DATALAJU — Data Reference

## 1. Overview
DATALAJU adalah dataset simulasi bisnis SaaS/B2B dengan 5 tabel:
- `companies`: profil perusahaan/customer
- `users`: pengguna dalam perusahaan
- `subscriptions`: riwayat subscription
- `payments`: transaksi pembayaran
- `events`: aktivitas penggunaan produk

Total data: 7.000 baris (200 companies + 1.000 users + 250 subscriptions + 500 payments + 5.000 events).

## 2. Relationship / Grain

| Tabel | Grain | Primary Key |
|---|---|---|
| companies | 1 baris = 1 perusahaan | company_id |
| users | 1 baris = 1 user | user_id |
| subscriptions | 1 baris = 1 subscription | sub_id |
| payments | 1 baris = 1 payment | payment_id |
| events | 1 baris = 1 event | event_id |

Relasi utama:
- `users.company_id` → `companies.company_id`
- `subscriptions.company_id` → `companies.company_id`
- `payments.company_id` → `companies.company_id`
- `payments.sub_id` → `subscriptions.sub_id`
- `events.user_id` → `users.user_id`
- `events.company_id` → `companies.company_id`

Jangan mengasumsikan satu company hanya mempunyai satu subscription atau satu payment.

## 3. companies.csv
**200 baris, 10 kolom.**

| Kolom | Tipe | Keterangan |
|---|---|---|
| company_id | text | ID perusahaan, PK |
| name | text | Nama perusahaan |
| industry | text | Industri |
| company_size | text | Ukuran: 1-10, 11-50, 51-200, 201-500, 500+ |
| country | text | Negara; pada data yang diperiksa seluruhnya Indonesia |
| city | text | Kota |
| acquisition_source | text | Channel akuisisi: Partner, Content Marketing, Google Ads, Direct, Referral, Social Media |
| mrr_idr | integer | MRR perusahaan dalam IDR |
| plan_type | text | starter, pro, enterprise, trial |
| signup_date | date | Tanggal signup perusahaan |

## 4. users.csv
**1.000 baris, 9 kolom.**

| Kolom | Tipe | Keterangan |
|---|---|---|
| user_id | text | ID user, PK |
| company_id | text | FK ke companies; terdapat 50 NULL |
| name | text | Nama user |
| email | text | Email user |
| role | text | analyst, admin, viewer, manager |
| signup_date | date | Tanggal signup user |
| last_login_date | date | Tanggal login terakhir |
| status | text | active, churned, inactive |
| is_admin | boolean | Penanda admin |

## 5. subscriptions.csv
**250 baris, 10 kolom.**

| Kolom | Tipe | Keterangan |
|---|---|---|
| sub_id | text | ID subscription, PK |
| company_id | text | FK ke companies |
| plan_type | text | pro, enterprise, starter, trial |
| start_date | date | Tanggal mulai subscription |
| end_date | date | Tanggal berakhir; 150 NULL pada data |
| mrr_idr | integer | MRR subscription; nilai yang tersedia 0, 500.000, 1.500.000, 5.000.000 |
| status | text | active, churned, paused |
| trial_start | date | Awal trial |
| trial_end | date | Akhir trial |
| churn_reason | text | price, product_fit, no_reason, budget_cut, competitor; 180 NULL |

Gunakan `end_date` untuk duration/churn analysis hanya bila tanggal tersedia dan konteksnya sesuai.

## 6. payments.csv
**500 baris, 8 kolom.**

| Kolom | Tipe | Keterangan |
|---|---|---|
| payment_id | text | ID payment, PK |
| sub_id | text | FK ke subscriptions |
| company_id | text | FK ke companies |
| amount_idr | integer | Nilai payment dalam IDR |
| payment_date | date | Tanggal payment |
| status | text | success, failed, pending |
| payment_method | text | Bank Transfer, Virtual Account, Kartu Kredit |
| invoice_number | text | Nomor invoice |

Nilai payment yang tersedia pada data: 500.000, 1.500.000, 5.000.000 IDR.

Untuk revenue terealisasi gunakan `status = success`, kecuali user meminta analisis payment attempt, pending, atau failed.

## 7. events.csv
**5.000 baris, 7 kolom.**

| Kolom | Tipe | Keterangan |
|---|---|---|
| event_id | text | ID event, PK |
| user_id | text | FK ke users |
| company_id | text | FK ke companies; 150 NULL |
| event_type | text | feature_used, login, user_invited, integration_connected, report_exported, support_ticket |
| event_date | date | Tanggal event |
| event_time | time | Waktu event |
| session_id | text | ID session |

Event adalah data aktivitas produk. `event_date + event_time` dapat digunakan untuk analisis waktu. Jangan menganggap setiap event = satu sesi atau satu user aktif.

## 8. Nilai Kategori yang Terverifikasi
**Company industry:** E-commerce, Fintech, Retail, Consulting, F&B, Logistics, Education, Healthcare, Manufacturing, Media.

**Company size:** 1-10, 11-50, 51-200, 201-500, 500+.

**Acquisition source:** Partner, Content Marketing, Google Ads, Direct, Referral, Social Media.

**Subscription status:** active, churned, paused.

**Payment status:** success, failed, pending.

**Payment method:** Bank Transfer, Virtual Account, Kartu Kredit.

**User role:** analyst, admin, viewer, manager.

**User status:** active, churned, inactive.

**Event type:** feature_used, login, user_invited, integration_connected, report_exported, support_ticket.

## 9. Data Quality Notes
Audit awal terhadap file yang tersedia menunjukkan:
- `users.company_id` memiliki 50 NULL.
- `events.company_id` memiliki 150 NULL.
- `subscriptions.end_date` memiliki 150 NULL.
- `subscriptions.churn_reason` memiliki 180 NULL.
- Kolom tanggal/timestamp perlu diparse sebagai date/time sebelum analisis.
- Tidak semua tabel memiliki grain yang sama. JOIN multi-tabel dapat menyebabkan row multiplication/double counting.
- `companies.mrr_idr` dan `subscriptions.mrr_idr` adalah dua sumber MRR pada level berbeda; pilih salah satu grain sesuai pertanyaan.
- PII terdapat pada `users.name` dan `users.email`; gunakan agregasi/ID bila identitas tidak diperlukan.

## 10. Periode Data yang Terlihat
- `payments.payment_date`: 2022-03-14 s.d. 2025-02-28.
- `subscriptions.start_date`: 2022-01-21 s.d. 2025-01-13.
- `users`, `companies`, dan `events` memiliki tanggal aktivitas/signup yang perlu diperiksa sesuai kolom yang digunakan.

Selalu hitung ulang min/max date dari file saat membuat analisis time-series; jangan menganggap periode di atas sebagai periode universal semua tabel.

## 11. Aturan JOIN dan Double Counting
Contoh risiko:
- Company → users = one-to-many.
- Company → subscriptions = one-to-many.
- Company → payments = one-to-many.
- Company → events = one-to-many.

Jika ingin menghitung MRR company lalu JOIN ke events, jangan langsung `SUM(mrr_idr)` setelah JOIN karena satu company dapat muncul berkali-kali. Agregasikan event terlebih dahulu pada grain company atau gunakan distinct/CTE sesuai kebutuhan.

Untuk payment, gunakan `payment_id` sebagai unit transaksi. Untuk event, gunakan `event_id` sebagai unit event. Untuk user, gunakan `user_id`. Untuk subscription, gunakan `sub_id`.

## 12. Source & Scope
File CSV yang tersedia dalam project adalah source of truth operasional. Halaman dataset DATALAJU/NgulikData dapat digunakan sebagai sumber konteks, tetapi jika terdapat perbedaan dengan file CSV yang diberikan, **prioritaskan file CSV dan dokumentasikan perbedaannya**.

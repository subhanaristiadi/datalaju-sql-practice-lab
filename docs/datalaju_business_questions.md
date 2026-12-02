# DATALAJU — Business Questions

Dokumen ini adalah katalog pertanyaan bisnis untuk eksplorasi dan analisis dataset DATALAJU. Pertanyaan dapat dijawab dengan satu tabel atau kombinasi beberapa tabel.

## A. Company & Acquisition
1. Berapa jumlah perusahaan berdasarkan industri, ukuran perusahaan, kota, dan plan?
2. Acquisition source mana yang menghasilkan perusahaan paling banyak?
3. Acquisition source mana yang menghasilkan MRR rata-rata/total tertinggi?
4. Industri mana yang memiliki kontribusi MRR terbesar?
5. Apakah company size tertentu lebih banyak menggunakan plan tertentu?
6. Bagaimana tren signup perusahaan dari waktu ke waktu?
7. Kota mana yang memiliki jumlah perusahaan dan MRR terbesar?
8. Apakah channel acquisition tertentu lebih kuat pada industri atau company size tertentu?

## B. Subscription & MRR
9. Berapa jumlah subscription active, paused, dan churned?
10. Berapa total MRR aktif dan bagaimana komposisinya menurut plan?
11. Plan mana yang menghasilkan MRR terbesar?
12. Berapa rata-rata MRR per subscription berdasarkan plan?
13. Bagaimana tren subscription baru dan churned dari waktu ke waktu?
14. Berapa churn rate berdasarkan plan?
15. Alasan churn apa yang paling sering muncul?
16. Apakah churn reason berbeda menurut plan, industri, atau company size?
17. Apakah subscription dengan MRR lebih tinggi menunjukkan pola churn yang berbeda?
18. Berapa lama rata-rata subscription bertahan sebelum churn? Gunakan `start_date` dan `end_date` hanya untuk subscription yang memiliki kedua tanggal.
19. Berapa proporsi subscription yang berasal dari trial dan kemudian menjadi active/churned berdasarkan tanggal yang tersedia?
20. Segmen perusahaan mana yang paling berisiko churn?

## C. Payments & Revenue
21. Berapa total nilai payment berdasarkan status?
22. Berapa total successful payment dan tren bulanannya?
23. Berapa payment success rate secara keseluruhan dan berdasarkan payment method?
24. Payment method mana yang paling banyak digunakan?
25. Apakah payment method tertentu memiliki failure rate lebih tinggi?
26. Berapa nilai rata-rata successful payment berdasarkan plan?
27. Perusahaan mana yang memiliki successful payment terbesar secara agregat?
28. Apakah terdapat subscription/company dengan MRR tetapi tidak memiliki successful payment?
29. Apakah terdapat payment yang tidak dapat dipetakan dengan baik ke subscription/company?
30. Bagaimana hubungan antara payment success dan subscription status?

## D. Users & Engagement
31. Berapa jumlah user berdasarkan role, status, dan company?
32. Berapa proporsi user admin (`is_admin = true`)?
33. Bagaimana distribusi user per perusahaan?
34. Berapa jumlah user yang aktif/inaktif/churned?
35. Berapa recency login berdasarkan `last_login_date`?
36. Perusahaan mana yang memiliki jumlah user terbanyak?
37. Apakah perusahaan dengan lebih banyak user memiliki MRR lebih tinggi?
38. Apakah role tertentu lebih aktif berdasarkan event?
39. Apakah perusahaan yang memiliki admin aktif menunjukkan engagement yang lebih tinggi?

## E. Product Usage & Events
40. Event type apa yang paling sering terjadi?
41. Bagaimana tren event dari waktu ke waktu?
42. Berapa active users berdasarkan event dalam periode tertentu?
43. Berapa rata-rata event per user dan per company?
44. Fitur apa yang paling banyak digunakan (`feature_used`)?
45. Perusahaan mana yang memiliki engagement tertinggi?
46. Apakah penggunaan feature/integration/report berkaitan dengan subscription status?
47. Apakah perusahaan yang aktif menggunakan fitur memiliki MRR lebih tinggi?
48. Berapa proporsi user/company yang pernah melakukan `integration_connected`?
49. Apakah `support_ticket` lebih sering terjadi pada segmen tertentu?
50. Apakah pola event dapat menjadi early signal untuk churn?

## F. Retention, Churn & Customer Health
51. Apakah perusahaan yang engagement-nya rendah lebih banyak churn?
52. Apakah penurunan aktivitas event terjadi sebelum churn?
53. Segmen mana yang memiliki kombinasi MRR tinggi dan risiko churn tinggi?
54. Siapa/segmen mana yang merupakan high-value customers berdasarkan MRR dan engagement?
55. Apakah customer dengan banyak user memiliki retention lebih baik?
56. Apa karakteristik umum perusahaan yang churn dibandingkan yang tetap active?
57. Apa tiga faktor/indikator paling kuat yang terlihat berkaitan dengan churn berdasarkan data yang tersedia?

## G. Data Quality & Audit
58. Apakah seluruh primary key unik?
59. Berapa banyak foreign key yang tidak match antar tabel?
60. Apakah ada NULL pada kolom penting?
61. Apakah nilai `mrr_idr`, payment amount, dan status konsisten dengan definisinya?
62. Apakah terdapat payment untuk subscription/company yang tidak sesuai?
63. Apakah tanggal start/end/trial masuk akal?
64. Apakah ada potensi double counting saat menggabungkan subscriptions, payments, users, dan events?
65. Apa saja data-quality issue yang harus diselesaikan sebelum dashboard produksi?

## Prioritas Analisis
Untuk project portfolio, urutan yang disarankan:
1. Company & acquisition overview
2. MRR dan subscription health
3. Payment performance
4. User/product engagement
5. Churn & retention
6. Data-quality audit
7. Customer health / churn-risk segmentation

**Catatan:** Pertanyaan di atas adalah kerangka analisis, bukan fakta tentang bisnis. Definisi final metrik harus mengikuti data yang tersedia dan konteks pertanyaan user.

"""Reproducible bilingual curriculum. DL-01..65 preserve the source questions verbatim."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / 'docs/datalaju_business_questions.md').read_text(encoding='utf-8').split('## Prioritas')[0]
original = [m.group(1) for m in re.finditer(r'^\d+\. (.+)$', source, re.M)]
assert len(original) == 65
exercises, references = [], {}
topics = [(8, 'Perusahaan & Akuisisi', 'Company & Acquisition'), (20, 'Subscription & MRR', 'Subscription & MRR'), (30, 'Pembayaran & Revenue', 'Payments & Revenue'), (39, 'Pengguna & Engagement', 'Users & Engagement'), (50, 'Penggunaan Produk & Event', 'Product Usage & Events'), (57, 'Retensi, Churn & Customer Health', 'Retention, Churn & Customer Health'), (65, 'Kualitas Data & Audit', 'Data Quality & Audit'), (75, 'Analisis Lanjutan', 'Advanced Analysis')]

def add(title, english_title, english_question, sql, rule, rule_en, difficulty='Intermediate', question=None):
    n = len(exercises) + 1
    topic = next(t for t in topics if n <= t[0])
    tables = [t for t in ('companies', 'users', 'subscriptions', 'payments', 'events') if re.search(r'\b'+t+r'\b', sql)]
    exercises.append(dict(id=f'DL-{n:02}', title=title, title_en=english_title, topic=topic[1], topic_en=topic[2], difficulty=difficulty,
        business_question=original[n-1] if n <= 65 else question, business_question_en=english_question,
        required_tables=tables, expected_output=[], analytical_grain='Sesuai kelompok dan unit analisis dalam ketentuan di bawah.',
        analytical_grain_en='Use the grouping and unit of analysis specified below.', limitations=rule,
        limitations_en=rule_en, source_question=n if n<=65 else None))
    references[f'DL-{n:02}'] = dict(sql=sql.strip().rstrip(';')+';', policy=dict(compare_column_names=True, order_matters=False))

# Company-level features pre-aggregate every one-to-many table to avoid MRR inflation.
BASE = """WITH u AS (SELECT company_id, COUNT(*) AS users, COUNT(*) FILTER (WHERE is_admin AND status='active') AS admins FROM users GROUP BY company_id),
e AS (SELECT company_id, COUNT(*) AS events FROM events GROUP BY company_id),
s AS (SELECT company_id, COUNT(*) AS subscriptions, COUNT(*) FILTER (WHERE status='churned') AS churned, COUNT(*) FILTER (WHERE status='active') AS active, COALESCE(SUM(mrr_idr) FILTER (WHERE status='active'),0) AS active_mrr FROM subscriptions GROUP BY company_id),
b AS (SELECT c.*, COALESCE(u.users,0) AS users, COALESCE(u.admins,0) AS admins, COALESCE(e.events,0) AS events, COALESCE(s.subscriptions,0) AS subscriptions, COALESCE(s.churned,0) AS churned, COALESCE(s.active,0) AS active, COALESCE(s.active_mrr,0) AS active_mrr FROM companies c LEFT JOIN u USING(company_id) LEFT JOIN e USING(company_id) LEFT JOIN s USING(company_id))
"""

add('Distribusi perusahaan', 'Company distribution', 'How many companies are there by industry, company size, city, and plan?',
 "SELECT 'industry' AS dimension, industry AS category, COUNT(*) AS company_count FROM companies GROUP BY industry UNION ALL SELECT 'company_size',company_size,COUNT(*) FROM companies GROUP BY company_size UNION ALL SELECT 'city',city,COUNT(*) FROM companies GROUP BY city UNION ALL SELECT 'plan_type',plan_type,COUNT(*) FROM companies GROUP BY plan_type",
 'Satu baris per kategori pada empat distribusi terpisah; dimension memakai nama kolom asli.', 'One row per category in four separate distributions; use the original column name as dimension.')
add('Volume channel akuisisi','Acquisition channel volume','Which acquisition sources bring in the most companies?',
 'SELECT acquisition_source, COUNT(*) AS company_count FROM companies GROUP BY acquisition_source',
 'Tampilkan seluruh channel, satu baris per acquisition_source.', 'Return every channel, one row per acquisition_source.', 'Beginner')
add('MRR menurut channel','MRR by acquisition channel','Which acquisition sources generate the highest average and total MRR?',
 'SELECT acquisition_source, SUM(mrr_idr) AS total_mrr, ROUND(AVG(mrr_idr),2) AS avg_mrr FROM companies GROUP BY acquisition_source',
 'Gunakan MRR master companies; rata-rata dibulatkan 2 desimal. Seluruh channel.', 'Use company master MRR; round the average to 2 decimals. Include all channels.', 'Beginner')
add('Kontribusi MRR industri','Industry MRR contribution','Which industries contribute the most MRR?',
 'SELECT industry, SUM(mrr_idr) AS total_mrr, ROUND(100.0*SUM(mrr_idr)/NULLIF((SELECT SUM(mrr_idr) FROM companies),0),2) AS mrr_pct FROM companies GROUP BY industry',
 'Seluruh industri; pangsa persen terhadap total MRR companies, 2 desimal.', 'All industries; percentage share of total company MRR, rounded to 2 decimals.')
add('Ukuran perusahaan dan plan','Company size and plan','Do companies of certain sizes use particular plans more often?',
 'SELECT company_size, plan_type, COUNT(*) AS company_count FROM companies GROUP BY company_size,plan_type',
 'Satu baris per kombinasi company_size dan plan_type yang ada.', 'One row per observed company_size and plan_type combination.', 'Beginner')
add('Tren signup bulanan','Monthly signup trend','How do company signups change over time?',
 "SELECT DATE_TRUNC('month',signup_date)::date AS month, COUNT(*) AS company_count FROM companies GROUP BY 1",
 'Satu baris per bulan signup yang memiliki data; month bertipe date.', 'One row per observed signup month; month is a date.', 'Beginner')
add('Perusahaan dan MRR per kota','Companies and MRR by city','Which cities have the most companies and the highest MRR?',
 'SELECT city, COUNT(*) AS company_count, SUM(mrr_idr) AS total_mrr FROM companies GROUP BY city',
 'Seluruh kota, MRR dari companies.', 'All cities, using MRR from companies.', 'Beginner')
add('Kekuatan channel per segmen','Acquisition channels by segment','Are certain acquisition channels stronger in particular industries or company sizes?',
 "SELECT 'industry' AS dimension, industry AS segment, acquisition_source, COUNT(*) AS company_count FROM companies GROUP BY industry,acquisition_source UNION ALL SELECT 'company_size',company_size,acquisition_source,COUNT(*) FROM companies GROUP BY company_size,acquisition_source",
 'Dua distribusi terpisah, dimension industry atau company_size; tampilkan kombinasi yang ada.', 'Two separate distributions, dimension industry or company_size; include observed combinations.')
add('Status subscription','Subscription statuses','How many subscriptions are active, paused, and churned?',
 'SELECT status, COUNT(*) AS subscription_count FROM subscriptions GROUP BY status', 'Satu baris per status.', 'One row per status.', 'Beginner')
add('MRR aktif per plan','Active MRR by plan','What is total active MRR and its composition by plan?',
 "SELECT plan_type, SUM(mrr_idr) AS active_mrr, ROUND(100.0*SUM(mrr_idr)/NULLIF((SELECT SUM(mrr_idr) FROM subscriptions WHERE status='active'),0),2) AS mrr_pct FROM subscriptions WHERE status='active' GROUP BY plan_type",
 'Hanya subscription active; pangsa terhadap total MRR aktif, 2 desimal.', 'Only active subscriptions; share of total active MRR, 2 decimals.')
add('Peringkat MRR plan','Plan MRR ranking','Which plans generate the most MRR?',
 'SELECT plan_type, SUM(mrr_idr) AS total_mrr, DENSE_RANK() OVER (ORDER BY SUM(mrr_idr) DESC) AS mrr_rank FROM subscriptions GROUP BY plan_type',
 'Gunakan semua status subscription; MRR tercatat, bukan MRR aktif. Ranking dense.', 'Use all subscription statuses; recorded MRR, not active MRR. Use dense ranking.')
add('MRR rata-rata subscription','Average subscription MRR','What is average MRR per subscription for each plan?',
 'SELECT plan_type, COUNT(*) AS subscription_count, ROUND(AVG(mrr_idr),2) AS avg_mrr FROM subscriptions GROUP BY plan_type',
 'Semua subscription termasuk MRR nol; 2 desimal.', 'All subscriptions including zero MRR; 2 decimals.', 'Beginner')
add('Tren subscription baru dan churn','New subscriptions and churn trends','How do new and churned subscriptions change over time?',
 "WITH x AS (SELECT DATE_TRUNC('month',start_date)::date AS month,1 AS started,0 AS churned FROM subscriptions UNION ALL SELECT DATE_TRUNC('month',end_date)::date,0,1 FROM subscriptions WHERE status='churned' AND end_date IS NOT NULL) SELECT month,SUM(started) AS new_subscriptions,SUM(churned) AS churned_subscriptions FROM x GROUP BY month",
 'Gabungkan bulan start_date semua subscription dan end_date churned yang tidak NULL. Hanya bulan teramati; nilai yang absen menjadi nol.', 'Combine start months of all subscriptions and non-NULL end months of churned subscriptions. Observed months only; missing counts become zero.')
add('Churn rate per plan','Churn rate by plan','What is the churn rate for each plan?',
 "SELECT plan_type,COUNT(*) AS subscriptions,COUNT(*) FILTER(WHERE status='churned') AS churned,ROUND(100.0*COUNT(*) FILTER(WHERE status='churned')/COUNT(*),2) AS churn_pct FROM subscriptions GROUP BY plan_type",
 'Snapshot churn rate = churned / semua subscription per plan × 100, 2 desimal; bukan churn rate bulanan.', 'Snapshot churn rate = churned / all subscriptions per plan × 100, 2 decimals; not a monthly churn rate.')
add('Alasan churn','Churn reasons','Which churn reasons occur most often?',
 "SELECT COALESCE(churn_reason,'unknown') AS churn_reason, COUNT(*) AS subscription_count FROM subscriptions WHERE status='churned' GROUP BY 1",
 'Hanya churned; alasan NULL diberi label unknown, terpisah dari no_reason.', 'Churned only; label NULL reasons unknown, separate from no_reason.', 'Beginner')
add('Alasan churn lintas segmen','Churn reasons across segments','Do churn reasons vary by plan, industry, or company size?',
 "WITH x AS (SELECT s.plan_type,c.industry,c.company_size,COALESCE(s.churn_reason,'unknown') AS reason FROM subscriptions s JOIN companies c USING(company_id) WHERE s.status='churned') SELECT 'plan_type' AS dimension,plan_type AS segment,reason AS churn_reason,COUNT(*) AS subscription_count FROM x GROUP BY plan_type,reason UNION ALL SELECT 'industry',industry,reason,COUNT(*) FROM x GROUP BY industry,reason UNION ALL SELECT 'company_size',company_size,reason,COUNT(*) FROM x GROUP BY company_size,reason",
 'Tiga distribusi terpisah; grain subscription churned, NULL reason menjadi unknown.', 'Three separate distributions; grain is churned subscription, NULL reason becomes unknown.')
add('MRR dan pola churn','MRR and churn patterns','Do higher-MRR subscriptions show different churn patterns?',
 "SELECT mrr_idr,COUNT(*) AS subscriptions,COUNT(*) FILTER(WHERE status='churned') AS churned,ROUND(100.0*COUNT(*) FILTER(WHERE status='churned')/COUNT(*),2) AS churn_pct FROM subscriptions GROUP BY mrr_idr",
 'Satu baris per nilai MRR subscription, churn_pct 2 desimal. Hubungan deskriptif.', 'One row per subscription MRR value, churn_pct to 2 decimals. Descriptive association.')
add('Durasi sebelum churn','Duration before churn','How long do subscriptions last before churn? Use only rows with both start and end dates.',
 "SELECT plan_type,COUNT(*) AS subscriptions,ROUND(AVG(end_date-start_date),2) AS avg_days FROM subscriptions WHERE status='churned' AND start_date IS NOT NULL AND end_date IS NOT NULL GROUP BY plan_type",
 'Per plan; end_date minus start_date dalam hari, 2 desimal. Jangan diam-diam membuang durasi negatif: audit terpisah.', 'By plan; end_date minus start_date in days, 2 decimals. Retain negative durations for a separate audit.', 'Beginner')
add('Konversi trial teramati','Observed trial conversion','What proportion of subscriptions with trial dates become active or churned?',
 "SELECT status,COUNT(*) AS subscriptions,ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM subscriptions WHERE trial_start IS NOT NULL AND trial_end IS NOT NULL AND trial_end>=trial_start AND start_date>=trial_end),2) AS trial_pct FROM subscriptions WHERE trial_start IS NOT NULL AND trial_end IS NOT NULL AND trial_end>=trial_start AND start_date>=trial_end GROUP BY status",
 'Populasi proxy: trial_start dan trial_end lengkap, trial_end >= trial_start, start_date >= trial_end. Tampilkan seluruh status termasuk paused, persen dari populasi ini, 2 desimal. Bukan riwayat konversi aktual.', 'Proxy cohort: complete trial dates, trial_end >= trial_start, start_date >= trial_end. Include all statuses, including paused; percent of this cohort, 2 decimals. Not an actual conversion history.')
add('Segmen berisiko churn','Segments with observed churn risk','Which company segments appear most at risk of churn?',
 "SELECT c.industry,c.company_size,COUNT(*) AS subscriptions,COUNT(*) FILTER(WHERE s.status='churned') AS churned,ROUND(100.0*COUNT(*) FILTER(WHERE s.status='churned')/COUNT(*),2) AS churn_pct FROM subscriptions s JOIN companies c USING(company_id) GROUP BY c.industry,c.company_size HAVING COUNT(*)>=3",
 'Grain subscription; segmen industry × company_size dengan minimal 3 subscription. Risiko adalah proporsi churn teramati, bukan prediksi; 2 desimal.', 'Subscription grain; industry × company_size segments with at least 3 subscriptions. Risk means observed churn share, not a prediction; 2 decimals.', 'Advanced')
add('Nilai payment per status','Payment amounts by status','What is total payment value by status?',
 'SELECT status,COUNT(*) AS payment_count,SUM(amount_idr) AS total_amount FROM payments GROUP BY status',
 'Seluruh attempt; hanya success boleh ditafsirkan sebagai cash collected.', 'All attempts; only success represents collected cash.', 'Beginner')
add('Successful payment bulanan','Monthly successful payments','What are total successful payments and their monthly trend?',
 "SELECT DATE_TRUNC('month',payment_date)::date AS month,COUNT(*) AS payment_count,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY 1",
 'Hanya success, satu baris per bulan teramati; total dapat diperoleh dengan menjumlahkan seluruh bulan.', 'Success only, one row per observed month; sum all months to get the total.', 'Beginner')
add('Payment success rate','Payment success rate','What is the payment success rate overall and by payment method?',
 "SELECT payment_method,COUNT(*) AS attempts,COUNT(*) FILTER(WHERE status='success') AS successes,ROUND(100.0*COUNT(*) FILTER(WHERE status='success')/COUNT(*),2) AS success_pct FROM payments GROUP BY payment_method UNION ALL SELECT 'all',COUNT(*),COUNT(*) FILTER(WHERE status='success'),ROUND(100.0*COUNT(*) FILTER(WHERE status='success')/COUNT(*),2) FROM payments",
 'Denominator semua attempt termasuk pending; tambahkan payment_method all untuk total. Persen 2 desimal.', 'Denominator includes every attempt, including pending; add payment_method all for the overall row. Percent to 2 decimals.')
add('Popularitas metode pembayaran','Payment method popularity','Which payment methods are most commonly used?',
 'SELECT payment_method,COUNT(*) AS attempts FROM payments GROUP BY payment_method', 'Semua status payment.', 'All payment statuses.', 'Beginner')
add('Failure rate metode pembayaran','Payment failure rates','Do some payment methods have higher failure rates?',
 "SELECT payment_method,COUNT(*) AS attempts,COUNT(*) FILTER(WHERE status='failed') AS failed,ROUND(100.0*COUNT(*) FILTER(WHERE status='failed')/COUNT(*),2) AS failure_pct FROM payments GROUP BY payment_method",
 'Failed / seluruh attempt termasuk pending × 100; 2 desimal.', 'Failed / all attempts including pending × 100; 2 decimals.', 'Beginner')
add('Rata-rata payment per plan','Average payment by plan','What is the average successful payment amount by plan?',
 "SELECT s.plan_type,COUNT(*) AS payment_count,ROUND(AVG(p.amount_idr),2) AS avg_amount FROM payments p JOIN subscriptions s USING(sub_id) WHERE p.status='success' GROUP BY s.plan_type",
 'Plan ditentukan oleh sub_id, meskipun company_id payment berbeda. Audit mismatch terpisah; rata-rata 2 desimal.', 'Attribute plan using sub_id even if the payment company_id differs. Audit mismatches separately; average to 2 decimals.')
add('Perusahaan dengan payment terbesar','Companies with the most collected cash','Which companies have the largest total successful payments?',
 "SELECT company_id,COUNT(*) AS payment_count,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY company_id ORDER BY revenue DESC,company_id LIMIT 10",
 'Top 10 berdasarkan company_id pada payments; urut revenue turun, company_id naik untuk tie.', 'Top 10 by company_id recorded on payments; revenue descending, company_id ascending to break ties.')
add('MRR tanpa successful payment','MRR without successful payments','Are there subscriptions or companies with MRR but no successful payments?',
 "SELECT 'subscription' AS entity_type,s.sub_id AS entity_id,s.mrr_idr FROM subscriptions s WHERE s.mrr_idr>0 AND NOT EXISTS(SELECT 1 FROM payments p WHERE p.sub_id=s.sub_id AND p.status='success') UNION ALL SELECT 'company',c.company_id,c.mrr_idr FROM companies c WHERE c.mrr_idr>0 AND NOT EXISTS(SELECT 1 FROM payments p WHERE p.company_id=c.company_id AND p.status='success')",
 'Semua status subscription; periksa pembayaran per sub_id dan per company_id secara terpisah. MRR > 0.', 'All subscription statuses; check payments by sub_id and by company_id independently. MRR > 0.')
add('Audit pemetaan payment','Payment mapping audit','Are there payments that cannot be mapped correctly to subscriptions or companies?',
 "SELECT p.payment_id,p.sub_id,p.company_id,s.company_id AS subscription_company_id,CASE WHEN s.sub_id IS NULL THEN 'missing_subscription' WHEN c.company_id IS NULL THEN 'missing_company' ELSE 'company_mismatch' END AS issue FROM payments p LEFT JOIN subscriptions s USING(sub_id) LEFT JOIN companies c ON c.company_id=p.company_id WHERE s.sub_id IS NULL OR c.company_id IS NULL OR p.company_id IS DISTINCT FROM s.company_id",
 'Satu baris per payment bermasalah. Prioritas issue: missing_subscription, missing_company, company_mismatch.', 'One row per problematic payment. Issue precedence: missing_subscription, missing_company, company_mismatch.')
add('Success payment dan status subscription','Payment success and subscription status','How is payment success related to subscription status?',
 "SELECT s.status AS subscription_status,COUNT(*) AS attempts,COUNT(*) FILTER(WHERE p.status='success') AS successes,ROUND(100.0*COUNT(*) FILTER(WHERE p.status='success')/COUNT(*),2) AS success_pct FROM payments p JOIN subscriptions s USING(sub_id) GROUP BY s.status",
 'Join hanya melalui sub_id; denominator seluruh attempt pada status tersebut, 2 desimal.', 'Join through sub_id only; denominator is every attempt for that status, 2 decimals.')
add('Distribusi pengguna','User distribution','How many users are there by role, status, and company?',
 "SELECT 'role' AS dimension,role AS category,COUNT(*) AS user_count FROM users GROUP BY role UNION ALL SELECT 'status',status,COUNT(*) FROM users GROUP BY status UNION ALL SELECT 'company_id',COALESCE(company_id,'unassigned'),COUNT(*) FROM users GROUP BY company_id",
 'Tiga distribusi terpisah; company_id NULL diberi label unassigned.', 'Three separate distributions; label NULL company_id as unassigned.')
add('Proporsi admin','Admin proportion','What proportion of users are admins (is_admin = true)?',
 'SELECT COUNT(*) AS users,COUNT(*) FILTER(WHERE is_admin) AS admins,ROUND(100.0*COUNT(*) FILTER(WHERE is_admin)/COUNT(*),2) AS admin_pct FROM users',
 'Satu baris, semua user sebagai denominator; persen 2 desimal.', 'One row, all users as the denominator; percent to 2 decimals.', 'Beginner')
add('Distribusi user per perusahaan','Distribution of users per company','How are user counts distributed across companies?',
 'WITH x AS (SELECT c.company_id,COUNT(u.user_id) AS user_count FROM companies c LEFT JOIN users u USING(company_id) GROUP BY c.company_id) SELECT user_count,COUNT(*) AS company_count FROM x GROUP BY user_count',
 'Histogram jumlah user per perusahaan; sertakan perusahaan tanpa user. User tanpa company tidak dialokasikan.', 'Histogram of user counts per company; include companies with no users. Do not assign users with no company.')
add('Status pengguna','User statuses','How many users are active, inactive, or churned?',
 'SELECT status,COUNT(*) AS user_count FROM users GROUP BY status', 'Status master user, bukan aktivitas event.', 'User master status, not event activity.', 'Beginner')
add('Recency login','Login recency','What is user login recency based on last_login_date?',
 "WITH x AS (SELECT (SELECT MAX(last_login_date) FROM users)-last_login_date AS days FROM users) SELECT CASE WHEN days<=30 THEN '0-30' WHEN days<=90 THEN '31-90' ELSE '91+' END AS recency_band,COUNT(*) AS user_count FROM x GROUP BY 1",
 'Tanggal acuan MAX(last_login_date) dataset, bukan hari ini. Bucket inklusif 0-30, 31-90, 91+ hari.', 'Anchor at dataset MAX(last_login_date), not today. Inclusive buckets: 0-30, 31-90, 91+ days.')
add('Perusahaan dengan user terbanyak','Companies with the most users','Which companies have the most users?',
 'SELECT c.company_id,COUNT(u.user_id) AS user_count FROM companies c LEFT JOIN users u USING(company_id) GROUP BY c.company_id ORDER BY user_count DESC,c.company_id LIMIT 10',
 'Top 10; urut jumlah turun dan company_id naik untuk tie.', 'Top 10; count descending and company_id ascending for ties.')
add('Jumlah user dan MRR','User count and MRR','Do companies with more users have higher MRR?',
 BASE+'SELECT company_id,users AS user_count,mrr_idr AS company_mrr FROM b',
 'Seluruh perusahaan, satu baris per perusahaan termasuk nol user. MRR companies. Hasil untuk eksplorasi asosiasi, bukan kausalitas.', 'Every company, one row each including zero users. Company master MRR. Explore association, not causality.')
add('Aktivitas menurut role','Activity by role','Are some roles more active based on events?',
 'SELECT u.role,COUNT(DISTINCT u.user_id) AS users,COUNT(e.event_id) AS events,ROUND(COUNT(e.event_id)::numeric/COUNT(DISTINCT u.user_id),2) AS events_per_user FROM users u LEFT JOIN events e USING(user_id) GROUP BY u.role',
 'Semua user, termasuk tanpa event. Agregasi per role; rata-rata 2 desimal.', 'All users including those with no events. Group by role; average to 2 decimals.')
add('Admin aktif dan engagement','Active admins and engagement','Do companies with active admins show higher engagement?',
 BASE+"SELECT admins>0 AS has_active_admin,COUNT(*) AS companies,ROUND(AVG(events),2) AS avg_events FROM b GROUP BY 1",
 'Admin aktif: is_admin true dan users.status active. Seluruh perusahaan, event melalui events.company_id, 2 desimal.', 'Active admin: is_admin true and user status active. All companies, events attributed through events.company_id, 2 decimals.')
add('Frekuensi tipe event','Event type frequency','Which event types occur most often?',
 'SELECT event_type,COUNT(*) AS event_count FROM events GROUP BY event_type', 'Seluruh event.', 'All events.', 'Beginner')
add('Tren event bulanan','Monthly event trend','How does event activity change over time?',
 "SELECT DATE_TRUNC('month',event_date)::date AS month,COUNT(*) AS event_count FROM events GROUP BY 1", 'Bulan teramati; month bertipe date.', 'Observed months; month as date.', 'Beginner')
add('Monthly active users','Monthly active users','How many users are active based on events in each period?',
 "SELECT DATE_TRUNC('month',event_date)::date AS month,COUNT(DISTINCT user_id) AS active_users FROM events GROUP BY 1",
 'Periode satu bulan kalender; aktif = minimal satu event, terlepas dari users.status.', 'Calendar months; active means at least one event regardless of user status.', 'Beginner')
add('Rata-rata event per entitas','Average events per entity','What is the average number of events per user and company?',
 "WITH u AS (SELECT u.user_id,COUNT(e.event_id) AS n FROM users u LEFT JOIN events e USING(user_id) GROUP BY u.user_id), c AS (SELECT c.company_id,COUNT(e.event_id) AS n FROM companies c LEFT JOIN events e USING(company_id) GROUP BY c.company_id) SELECT 'user' AS entity_type,ROUND(AVG(n),2) AS avg_events FROM u UNION ALL SELECT 'company',ROUND(AVG(n),2) FROM c",
 'Dua baris user dan company. Sertakan entitas dengan nol event. Event company NULL tidak dialokasikan. 2 desimal.', 'Two rows: user and company. Include zero-event entities. Do not allocate NULL-company events. 2 decimals.')
add('Penggunaan fitur teramati','Observed feature usage','Which features are used most often (feature_used)?',
 "SELECT COUNT(*) AS feature_events,COUNT(DISTINCT user_id) AS users,COUNT(DISTINCT company_id) AS companies FROM events WHERE event_type='feature_used'",
 'Dataset tidak memiliki nama/ID fitur. Hitung total event feature_used dan jangkauan user/company unik; jangan mengarang peringkat fitur.', 'The dataset has no feature name or ID. Count feature_used events and distinct users/companies; a feature ranking cannot be established.', 'Beginner')
add('Engagement perusahaan tertinggi','Most engaged companies','Which companies have the highest engagement?',
 'SELECT company_id,COUNT(*) AS events,COUNT(DISTINCT user_id) AS active_users,COUNT(DISTINCT session_id) AS sessions FROM events WHERE company_id IS NOT NULL GROUP BY company_id ORDER BY events DESC,company_id LIMIT 10',
 'Top 10 company berdasarkan jumlah event; tie company_id naik. Hitung sesi unik, bukan satu sesi per event.', 'Top 10 companies by event count; break ties by company_id ascending. Count distinct sessions.')
add('Adopsi produk dan status subscription','Product adoption and subscription status','Is feature, integration, or report usage associated with subscription status?',
 "WITH e AS (SELECT company_id,BOOL_OR(event_type='feature_used') AS feature,BOOL_OR(event_type='integration_connected') AS integration,BOOL_OR(event_type='report_exported') AS report FROM events GROUP BY company_id) SELECT s.status,COUNT(*) AS subscriptions,COUNT(*) FILTER(WHERE e.feature) AS with_feature,COUNT(*) FILTER(WHERE e.integration) AS with_integration,COUNT(*) FILTER(WHERE e.report) AS with_report FROM subscriptions s LEFT JOIN e USING(company_id) GROUP BY s.status",
 'Unit subscription; pernah memakai fitur pada level company sepanjang data. Satu subscription dihitung sekali per indikator; asosiasi snapshot.', 'Subscription unit; any historical company-level use. Count a subscription once per indicator; snapshot association.')
add('Pengguna fitur dan MRR','Feature adoption and MRR','Do companies that use features have higher MRR?',
 "WITH x AS (SELECT c.*,EXISTS(SELECT 1 FROM events e WHERE e.company_id=c.company_id AND e.event_type='feature_used') AS uses_feature FROM companies c) SELECT uses_feature,COUNT(*) AS companies,ROUND(AVG(mrr_idr),2) AS avg_mrr FROM x GROUP BY uses_feature",
 'Pernah minimal satu feature_used; seluruh companies termasuk non-adopter; MRR companies, 2 desimal.', 'At least one feature_used event; all companies including non-adopters; company MRR, 2 decimals.')
add('Jangkauan integrasi','Integration adoption','What proportion of users and companies have ever connected an integration?',
 "SELECT 'user' AS entity_type,COUNT(DISTINCT user_id) AS adopters,(SELECT COUNT(*) FROM users) AS total,ROUND(100.0*COUNT(DISTINCT user_id)/(SELECT COUNT(*) FROM users),2) AS adoption_pct FROM events WHERE event_type='integration_connected' UNION ALL SELECT 'company',COUNT(DISTINCT company_id),(SELECT COUNT(*) FROM companies),ROUND(100.0*COUNT(DISTINCT company_id)/(SELECT COUNT(*) FROM companies),2) FROM events WHERE event_type='integration_connected'",
 'Dua baris user/company; denominator seluruh master masing-masing. COUNT DISTINCT mengabaikan NULL; 2 desimal.', 'Two rows user/company; denominator is the respective full master table. COUNT DISTINCT excludes NULL; 2 decimals.')
add('Support ticket menurut industri','Support tickets by industry','Are support tickets more common in some segments?',
 "SELECT c.industry,COUNT(e.event_id) AS support_tickets,COUNT(DISTINCT c.company_id) AS companies,ROUND(COUNT(e.event_id)::numeric/COUNT(DISTINCT c.company_id),2) AS tickets_per_company FROM companies c LEFT JOIN events e ON e.company_id=c.company_id AND e.event_type='support_ticket' GROUP BY c.industry",
 'Segmen industry, termasuk perusahaan tanpa tiket. Gunakan rata-rata per company untuk menormalkan ukuran; 2 desimal.', 'Segment by industry, including companies without tickets. Normalize by companies; 2 decimals.')
add('Aktivitas menjelang churn','Activity before churn','Can event patterns provide an early signal of churn?',
 "SELECT s.sub_id,s.company_id,COUNT(e.event_id) FILTER(WHERE e.event_type='login') AS logins,COUNT(e.event_id) FILTER(WHERE e.event_type='feature_used') AS feature_events,COUNT(e.event_id) FILTER(WHERE e.event_type='support_ticket') AS support_tickets FROM subscriptions s LEFT JOIN events e ON e.company_id=s.company_id AND e.event_date>=s.end_date-30 AND e.event_date<s.end_date WHERE s.status='churned' AND s.end_date IS NOT NULL GROUP BY s.sub_id,s.company_id",
 'Churned dengan end_date; jendela [end_date−30, end_date). Sertakan nol event. Ini indikator eksploratif tanpa kelompok kontrol, bukan model prediksi.', 'Churned with end_date; window [end_date−30, end_date). Include zero events. Exploratory indicators without a control group, not a predictive model.', 'Advanced')
add('Engagement rendah dan churn','Low engagement and churn','Do low-engagement companies churn more often?',
 BASE+"SELECT CASE WHEN events<20 THEN 'low' ELSE 'other' END AS engagement_band,COUNT(*) AS companies,COUNT(*) FILTER(WHERE churned>0) AS with_churn,ROUND(100.0*COUNT(*) FILTER(WHERE churned>0)/COUNT(*),2) AS churn_company_pct FROM b WHERE subscriptions>0 GROUP BY 1",
 'Perusahaan dengan subscription; low jika <20 event sepanjang data. Churn jika punya minimal satu subscription churned, 2 desimal. Asosiasi, waktu event bisa setelah churn.', 'Companies with subscriptions; low means <20 historical events. Churn means at least one churned subscription, 2 decimals. Association only; events may occur after churn.', 'Advanced')
add('Penurunan aktivitas sebelum churn','Activity decline before churn','Does event activity decline before churn?',
 "SELECT s.sub_id,COUNT(e.event_id) FILTER(WHERE e.event_date<s.end_date-30) AS previous_30d,COUNT(e.event_id) FILTER(WHERE e.event_date>=s.end_date-30) AS last_30d,COUNT(e.event_id) FILTER(WHERE e.event_date>=s.end_date-30)-COUNT(e.event_id) FILTER(WHERE e.event_date<s.end_date-30) AS event_change FROM subscriptions s LEFT JOIN events e ON e.company_id=s.company_id AND e.event_date>=s.end_date-60 AND e.event_date<s.end_date WHERE s.status='churned' AND s.end_date IS NOT NULL GROUP BY s.sub_id",
 'Bandingkan [end−60,end−30) dengan [end−30,end). Semua subscription churned dengan end_date, termasuk nol event; event_change = last−previous.', 'Compare [end−60,end−30) with [end−30,end). All churned subscriptions with end_date, including zero events; event_change = last−previous.', 'Advanced')
add('MRR tinggi, engagement rendah','High MRR, low engagement','Which segments combine high MRR and high churn risk?',
 BASE+"SELECT industry,COUNT(*) AS companies,SUM(active_mrr) AS active_mrr FROM b WHERE active_mrr>=1500000 AND events<20 GROUP BY industry",
 'Proxy risiko: <20 event sepanjang data dan MRR subscription aktif >=1.500.000 per company. Agregasi industri; bukan prediksi churn.', 'Risk proxy: <20 historical events and active subscription MRR >=1,500,000 per company. Aggregate by industry; not a churn prediction.', 'Advanced')
add('High-value customers','High-value customers','Which customers are high-value based on MRR and engagement?',
 BASE+'SELECT company_id,active_mrr,events AS event_count FROM b WHERE active_mrr>=1500000 AND events>=30',
 'High-value didefinisikan MRR subscription aktif >=1.500.000 dan >=30 event sepanjang data.', 'Define high-value as active subscription MRR >=1,500,000 and >=30 historical events.', 'Advanced')
add('Jumlah user dan retensi','User count and retention','Do customers with more users have better retention?',
 BASE+"SELECT CASE WHEN users>=5 THEN '5+' ELSE '0-4' END AS user_band,COUNT(*) AS companies,COUNT(*) FILTER(WHERE active>0) AS with_active,ROUND(100.0*COUNT(*) FILTER(WHERE active>0)/COUNT(*),2) AS active_company_pct FROM b WHERE subscriptions>0 GROUP BY 1",
 'Hanya company dengan subscription; bucket 0-4/5+. Proxy retention = punya minimal satu active subscription. Bukan cohort retention; 2 desimal.', 'Only companies with subscriptions; buckets 0-4/5+. Retention proxy = at least one active subscription. Not cohort retention; 2 decimals.', 'Advanced')
add('Karakteristik churned versus active','Churned versus active characteristics','How do churned companies differ from companies that remain active?',
 BASE+"SELECT s.status,COUNT(*) AS subscriptions,ROUND(AVG(s.mrr_idr),2) AS avg_subscription_mrr,ROUND(AVG(b.users),2) AS avg_company_users,ROUND(AVG(b.events),2) AS avg_company_events FROM subscriptions s JOIN b USING(company_id) WHERE s.status IN ('active','churned') GROUP BY s.status",
 'Unit subscription; rata-rata karakteristik company ditimbang oleh subscription. Hanya active/churned, 2 desimal; satu company dapat masuk keduanya.', 'Subscription unit; company features are weighted by subscriptions. Only active/churned, 2 decimals; one company can appear in both.', 'Advanced')
add('Tiga indikator terkait churn','Three indicators associated with churn','Which three observed indicators have the strongest association with churn?',
 BASE+" , flags AS (SELECT company_id,churned>0 AS has_churn,'low_engagement' AS indicator,events<20 AS exposed FROM b WHERE subscriptions>0 UNION ALL SELECT company_id,churned>0,'no_active_admin',admins=0 FROM b WHERE subscriptions>0 UNION ALL SELECT company_id,churned>0,'few_users',users<5 FROM b WHERE subscriptions>0), rates AS (SELECT indicator,COUNT(*) FILTER(WHERE exposed) AS exposed_companies,COUNT(*) FILTER(WHERE NOT exposed) AS other_companies,100.0*COUNT(*) FILTER(WHERE exposed AND has_churn)/NULLIF(COUNT(*) FILTER(WHERE exposed),0) AS exposed_pct,100.0*COUNT(*) FILTER(WHERE NOT exposed AND has_churn)/NULLIF(COUNT(*) FILTER(WHERE NOT exposed),0) AS other_pct FROM flags GROUP BY indicator) SELECT indicator,exposed_companies,other_companies,ROUND(exposed_pct,2) AS exposed_churn_pct,ROUND(other_pct,2) AS other_churn_pct,ROUND(exposed_pct-other_pct,2) AS gap_pp FROM rates",
 'Bandingkan tiga kandidat: low_engagement (<20 event), no_active_admin, few_users (<5). Company dengan subscription; churn = ada churned. Gap exposed minus other, 2 desimal. Nilai absolut gap untuk menilai kekuatan di antara tiga kandidat ini saja; bukan bukti kausal.', 'Compare three candidates: low_engagement (<20 events), no_active_admin, few_users (<5). Companies with subscriptions; churn = any churned subscription. Gap = exposed minus other, 2 decimals. Absolute gap indicates strength among these three candidates only; not causal evidence.', 'Advanced')

pk = {'companies':'company_id','users':'user_id','subscriptions':'sub_id','payments':'payment_id','events':'event_id'}
add('Audit keunikan primary key','Primary key uniqueness','Are all primary keys unique?',
 ' UNION ALL '.join(f"SELECT '{t}' AS table_name,COUNT(*) AS row_count,COUNT(DISTINCT {k}) AS unique_keys,COUNT(*)-COUNT(DISTINCT {k}) AS duplicate_or_null_keys FROM {t}" for t,k in pk.items()),
 'Satu baris per tabel. duplicate_or_null_keys = jumlah baris−COUNT DISTINCT key.', 'One row per table. duplicate_or_null_keys = row count−COUNT DISTINCT key.')
rels=[('users','company_id','companies','company_id'),('subscriptions','company_id','companies','company_id'),('payments','sub_id','subscriptions','sub_id'),('payments','company_id','companies','company_id'),('events','user_id','users','user_id'),('events','company_id','companies','company_id')]
add('Audit foreign key','Foreign key audit','How many foreign keys fail to match across tables?',
 ' UNION ALL '.join(f"SELECT '{a}.{b}' AS relationship,COUNT(*) AS unmatched FROM {a} a LEFT JOIN {c} b ON a.{b}=b.{d} WHERE a.{b} IS NOT NULL AND b.{d} IS NULL" for a,b,c,d in rels),
 'Enam relasi; label relationship nama tabel.kolom sumber. NULL dikecualikan, diaudit pada soal berikut.', 'Six relationships; label relationship as source table.column. Exclude NULLs, audited separately below.')
add('Audit NULL penting','Important NULL audit','Are important columns missing values?',
 "SELECT 'users.company_id' AS field,COUNT(*) AS null_count FROM users WHERE company_id IS NULL UNION ALL SELECT 'events.company_id',COUNT(*) FROM events WHERE company_id IS NULL UNION ALL SELECT 'subscriptions.end_date',COUNT(*) FROM subscriptions WHERE end_date IS NULL UNION ALL SELECT 'subscriptions.churn_reason',COUNT(*) FROM subscriptions WHERE churn_reason IS NULL",
 'Empat field yang disebutkan; NULL belum tentu kesalahan (misalnya end_date aktif).', 'The four specified fields; NULL is not necessarily an error (for example an active end_date).')
add('Audit nilai dan status','Amount and status audit','Are MRR, payment amounts, and statuses consistent with their definitions?',
 "SELECT 'companies.mrr_idr' AS field,COUNT(*) AS invalid_count FROM companies WHERE mrr_idr IS NULL OR mrr_idr NOT IN (0,500000,1500000,5000000) UNION ALL SELECT 'subscriptions.mrr_idr',COUNT(*) FROM subscriptions WHERE mrr_idr IS NULL OR mrr_idr NOT IN (0,500000,1500000,5000000) UNION ALL SELECT 'payments.amount_idr',COUNT(*) FROM payments WHERE amount_idr IS NULL OR amount_idr NOT IN (500000,1500000,5000000) UNION ALL SELECT 'subscriptions.status',COUNT(*) FROM subscriptions WHERE status IS NULL OR status NOT IN ('active','paused','churned') UNION ALL SELECT 'payments.status',COUNT(*) FROM payments WHERE status IS NULL OR status NOT IN ('success','failed','pending') UNION ALL SELECT 'users.status',COUNT(*) FROM users WHERE status IS NULL OR status NOT IN ('active','inactive','churned')",
 'Enam baris audit: MRR company/subscription ∈ {0,500000,1500000,5000000}; payment ∈ {500000,1500000,5000000}; tiga domain status sesuai skema. NULL invalid.', 'Six audit rows: company/subscription MRR in {0,500000,1500000,5000000}; payment in {500000,1500000,5000000}; three status domains from the schema. NULL is invalid.')
add('Konsistensi company payment','Payment company consistency','Are payments assigned to the wrong subscription company?',
 'SELECT p.payment_id,p.company_id AS payment_company_id,s.company_id AS subscription_company_id FROM payments p JOIN subscriptions s USING(sub_id) WHERE p.company_id IS DISTINCT FROM s.company_id',
 'Hanya sub_id yang cocok; bandingkan kedua company_id. Satu baris per mismatch.', 'Matched sub_id only; compare both company IDs. One row per mismatch.')
add('Audit kronologi subscription','Subscription chronology audit','Are start, end, and trial dates plausible?',
 "SELECT 'end_before_start' AS issue,COUNT(*) AS row_count FROM subscriptions WHERE end_date<start_date UNION ALL SELECT 'trial_end_before_start',COUNT(*) FROM subscriptions WHERE trial_end<trial_start UNION ALL SELECT 'subscription_before_trial_end',COUNT(*) FROM subscriptions WHERE start_date<trial_end UNION ALL SELECT 'churned_without_end',COUNT(*) FROM subscriptions WHERE status='churned' AND end_date IS NULL",
 'Empat indikator dengan label persis: end_before_start, trial_end_before_start, subscription_before_trial_end, churned_without_end. Yang ketiga adalah flag investigasi, bukan otomatis salah.', 'Four indicators labeled exactly: end_before_start, trial_end_before_start, subscription_before_trial_end, churned_without_end. The third is an investigation flag, not automatically an error.')
add('Risiko double counting','Double-counting risk','Can joining subscriptions, payments, users, and events cause double counting?',
 "WITH n AS (SELECT c.company_id,c.mrr_idr,COUNT(DISTINCT s.sub_id) AS s,COUNT(DISTINCT p.payment_id) AS p,COUNT(DISTINCT u.user_id) AS u,COUNT(DISTINCT e.event_id) AS e FROM companies c LEFT JOIN subscriptions s USING(company_id) LEFT JOIN payments p USING(company_id) LEFT JOIN users u USING(company_id) LEFT JOIN events e USING(company_id) GROUP BY c.company_id,c.mrr_idr) SELECT company_id,GREATEST(s,1)*GREATEST(p,1)*GREATEST(u,1)*GREATEST(e,1) AS naive_rows,mrr_idr AS correct_mrr,mrr_idr*GREATEST(s,1)*GREATEST(p,1)*GREATEST(u,1)*GREATEST(e,1) AS naive_mrr FROM n",
 'Seluruh company. Empat LEFT JOIN independen melalui company_id. naive_rows adalah perkalian max(count,1); naive_mrr = MRR company × naive_rows. Boleh pre-agregasi agar efisien.', 'All companies. Four independent LEFT JOINs through company_id. naive_rows = product of max(count,1); naive_mrr = company MRR × naive_rows. Pre-aggregation is encouraged for efficiency.', 'Advanced')
add('Daftar isu sebelum dashboard produksi','Pre-production data quality issues','Which data-quality issues should be addressed before a production dashboard?',
 "SELECT 'users_missing_company' AS issue,COUNT(*) AS affected_rows FROM users WHERE company_id IS NULL UNION ALL SELECT 'events_missing_company',COUNT(*) FROM events WHERE company_id IS NULL UNION ALL SELECT 'payment_company_mismatch',COUNT(*) FROM payments p JOIN subscriptions s USING(sub_id) WHERE p.company_id IS DISTINCT FROM s.company_id UNION ALL SELECT 'event_user_company_mismatch',COUNT(*) FROM events e JOIN users u USING(user_id) WHERE e.company_id IS NOT NULL AND u.company_id IS NOT NULL AND e.company_id<>u.company_id UNION ALL SELECT 'end_before_start',COUNT(*) FROM subscriptions WHERE end_date<start_date UNION ALL SELECT 'churned_without_end',COUNT(*) FROM subscriptions WHERE status='churned' AND end_date IS NULL",
 'Kembalikan keenam indikator termasuk nol: users_missing_company, events_missing_company, payment_company_mismatch, event_user_company_mismatch (kedua company non-NULL), end_before_start, churned_without_end. Tulis interpretasi dan prioritas di catatan.', 'Return all six indicators, including zeros: users_missing_company, events_missing_company, payment_company_mismatch, event_user_company_mismatch (both companies non-NULL), end_before_start, churned_without_end. Record interpretation and priorities in notes.', 'Advanced')

add('Revenue kumulatif bulanan','Cumulative monthly revenue','What is cumulative collected revenue by month?',
 "WITH m AS (SELECT DATE_TRUNC('month',payment_date)::date AS month,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY 1) SELECT month,revenue,SUM(revenue) OVER(ORDER BY month ROWS UNBOUNDED PRECEDING) AS cumulative_revenue FROM m",
 'Hanya success, bulan yang memiliki success; kumulatif dari bulan pertama dataset.', 'Success only, months with successful payments; cumulative from the first data month.', 'Advanced', 'Berapa revenue terkumpul secara kumulatif setiap bulan?')
add('Pertumbuhan revenue bulanan','Month-over-month revenue growth','How does revenue grow compared with the previous calendar month?',
 "WITH m AS (SELECT DATE_TRUNC('month',payment_date)::date AS month,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY 1), cal AS (SELECT GENERATE_SERIES(MIN(month),MAX(month),'1 month'::interval)::date AS month FROM m), x AS (SELECT cal.month,COALESCE(m.revenue,0) AS revenue FROM cal LEFT JOIN m USING(month)), y AS (SELECT *,LAG(revenue) OVER(ORDER BY month) AS previous_revenue FROM x) SELECT month,revenue,previous_revenue,ROUND(100.0*(revenue-previous_revenue)/NULLIF(previous_revenue,0),2) AS growth_pct FROM y",
 'Kalender lengkap min–max bulan success, isi nol. LAG bulan sebelumnya; growth NULL bila tidak ada bulan sebelumnya atau revenue sebelumnya nol. 2 desimal.', 'Complete calendar from min to max success month, fill zeros. LAG previous month; NULL growth for missing/zero previous revenue. 2 decimals.', 'Advanced', 'Bagaimana pertumbuhan revenue dibanding bulan kalender sebelumnya?')
add('Revenue berjalan tiga bulan','Three-month rolling revenue','What is revenue over a rolling three-calendar-month window?',
 "WITH m AS (SELECT DATE_TRUNC('month',payment_date)::date AS month,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY 1), cal AS (SELECT GENERATE_SERIES(MIN(month),MAX(month),'1 month'::interval)::date AS month FROM m), x AS (SELECT cal.month,COALESCE(m.revenue,0) AS revenue FROM cal LEFT JOIN m USING(month)) SELECT month,revenue,SUM(revenue) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS rolling_3m_revenue FROM x",
 'Kalender lengkap bulan success min–max, isi nol; jumlah bulan sekarang dan dua sebelumnya. Awal periode memakai bulan tersedia.', 'Complete min–max success-month calendar, fill zeros; sum current and two prior months. Early windows use available months.', 'Advanced', 'Berapa revenue dalam jendela tiga bulan kalender berjalan?')
add('Konsentrasi revenue pelanggan','Customer revenue concentration','What share of collected revenue comes from the ten largest paying companies?',
 "WITH c AS (SELECT company_id,SUM(amount_idr) AS revenue FROM payments WHERE status='success' GROUP BY company_id), r AS (SELECT *,ROW_NUMBER() OVER(ORDER BY revenue DESC,company_id) AS rn FROM c) SELECT SUM(revenue) FILTER(WHERE rn<=10) AS top10_revenue,SUM(revenue) AS total_revenue,ROUND(100.0*SUM(revenue) FILTER(WHERE rn<=10)/NULLIF(SUM(revenue),0),2) AS top10_pct FROM r",
 'Satu baris. Company dari payments; top 10 dengan tie company_id naik. Persen 2 desimal.', 'One row. Company recorded on payments; top 10 with company_id ascending for ties. Percent to 2 decimals.', 'Advanced', 'Berapa persen revenue terkumpul yang berasal dari sepuluh perusahaan pembayar terbesar?')
add('Waktu menuju payment pertama','Time to first successful payment','How many days after signup is the first successful payment recorded?',
 "SELECT c.company_id,c.signup_date,MIN(p.payment_date) AS first_payment_date,MIN(p.payment_date)-c.signup_date AS days_to_first_payment FROM companies c LEFT JOIN payments p ON p.company_id=c.company_id AND p.status='success' GROUP BY c.company_id,c.signup_date",
 'Seluruh companies; tanpa success hasil tanggal/durasi NULL. Atribusi payments.company_id; pertahankan durasi negatif sebagai sinyal audit.', 'All companies; no successful payment means NULL date/duration. Attribute using payments.company_id; retain negative days as an audit signal.', 'Intermediate', 'Berapa hari dari signup sampai successful payment pertama perusahaan?')
add('Retensi aktivitas kohort','Activity cohort retention','What fraction of company signup cohorts have events in the following calendar month?',
 "WITH c AS (SELECT company_id,DATE_TRUNC('month',signup_date)::date AS cohort FROM companies), x AS (SELECT c.*,EXISTS(SELECT 1 FROM events e WHERE e.company_id=c.company_id AND e.event_date>=c.cohort+INTERVAL '1 month' AND e.event_date<c.cohort+INTERVAL '2 months') AS retained FROM c WHERE c.cohort+INTERVAL '2 months' <= (SELECT MAX(event_date)+1 FROM events)) SELECT cohort,COUNT(*) AS companies,COUNT(*) FILTER(WHERE retained) AS retained_companies,ROUND(100.0*COUNT(*) FILTER(WHERE retained)/COUNT(*),2) AS retention_pct FROM x GROUP BY cohort",
 'Kohort bulan signup; hanya kohort yang seluruh bulan berikutnya tercakup hingga MAX(event_date). Retained = minimal satu event bulan kalender berikutnya; 2 desimal. Proxy aktivitas, bukan retensi kontrak.', 'Signup-month cohorts; include only cohorts whose full next month is covered through MAX(event_date). Retained = any event in the next calendar month; 2 decimals. Activity proxy, not contractual retention.', 'Advanced', 'Berapa retensi aktivitas perusahaan pada bulan kalender setelah kohort signup?')
add('Jarak antar-event pengguna','Time between user events','What are average and maximum gaps between consecutive user events?',
 "WITH x AS (SELECT user_id,event_date+event_time AS ts,LAG(event_date+event_time) OVER(PARTITION BY user_id ORDER BY event_date,event_time,event_id) AS previous FROM events) SELECT user_id,COUNT(*) AS gaps,ROUND(AVG(EXTRACT(EPOCH FROM(ts-previous))/3600),2) AS avg_hours,ROUND(MAX(EXTRACT(EPOCH FROM(ts-previous))/3600),2) AS max_hours FROM x WHERE previous IS NOT NULL GROUP BY user_id",
 'User dengan minimal dua event. Urutan timestamp dan event_id sebagai tie; gap jam 2 desimal. Jangan menyamakan gap dengan lama sesi.', 'Users with at least two events. Order by timestamp then event_id; gaps in hours, 2 decimals. Gaps are not session durations.', 'Advanced', 'Berapa rata-rata dan maksimum jeda waktu antar-event berurutan setiap user?')
add('Jam dan hari aktivitas','Activity by hour and weekday','Which weekdays and hours have the most events?',
 'SELECT EXTRACT(ISODOW FROM event_date)::int AS iso_weekday,EXTRACT(HOUR FROM event_time)::int AS hour,COUNT(*) AS events FROM events GROUP BY 1,2',
 'Kombinasi teramati; ISO weekday Senin=1 hingga Minggu=7; jam 0–23 sesuai waktu sumber, tanpa asumsi zona waktu.', 'Observed combinations; ISO weekday Monday=1 through Sunday=7; hour 0–23 as recorded, without assuming a time zone.', 'Intermediate', 'Kombinasi hari dan jam mana yang memiliki event terbanyak?')
add('Ranking engagement dalam industri','Engagement ranking within industry','Which three companies in each industry have the most events?',
 BASE+", ranked AS (SELECT industry,company_id,events,ROW_NUMBER() OVER(PARTITION BY industry ORDER BY events DESC,company_id) AS rank FROM b) SELECT industry,company_id,events,rank FROM ranked WHERE rank<=3",
 'ROW_NUMBER per industri; event turun lalu company_id naik untuk tie. Sertakan company nol event bila masuk tiga besar.', 'ROW_NUMBER per industry; events descending then company_id ascending for ties. Include zero-event companies if ranked in the top three.', 'Advanced', 'Siapa tiga perusahaan dengan event terbanyak pada setiap industri?')
add('Konsistensi company event dan user','Event and user company consistency','How consistently do event company IDs match the corresponding user company IDs?',
 "SELECT CASE WHEN e.company_id IS NULL THEN 'event_company_missing' WHEN u.company_id IS NULL THEN 'user_company_missing' WHEN e.company_id=u.company_id THEN 'matched' ELSE 'mismatch' END AS mapping_status,COUNT(*) AS event_count FROM events e JOIN users u USING(user_id) GROUP BY 1",
 'Prioritas kategori: event_company_missing, user_company_missing, matched, mismatch. Satu event hanya masuk satu kategori; gunakan user_id untuk JOIN.', 'Category precedence: event_company_missing, user_company_missing, matched, mismatch. Assign each event once; join by user_id.', 'Intermediate', 'Seberapa konsisten company_id event dengan company_id pengguna terkait?')

assert len(exercises)==75 and len(references)==75
(ROOT/'exercises.json').write_text(json.dumps(exercises,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'reference_queries.json').write_text(json.dumps(references,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Built 75 bilingual exercises; SQL result columns are finalized by verify_database.py.')

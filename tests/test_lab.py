import json, os, unittest
from pathlib import Path
import server

class QuerySafety(unittest.TestCase):
    def test_rejects_mutations_and_unsafe_functions(self):
        queries=['DELETE FROM companies','SELECT 1; SELECT 2',
          'WITH x AS (DELETE FROM companies RETURNING *) SELECT * FROM x',
          'SELECT * INTO new_table FROM companies','SELECT * FROM companies FOR UPDATE',
          "SELECT pg_sleep(1)","SELECT set_config('transaction_read_only','off',true)",
          "SELECT pg_read_file('/etc/passwd')", 'SELECT public.count(*) FROM companies']
        for query in queries:
            with self.subTest(query=query),self.assertRaises(ValueError): server.validate_sql(query)

    def test_select_cte_window_and_comments(self):
        server.validate_sql('-- practice\nWITH x AS (SELECT company_id,mrr_idr FROM companies) SELECT *,DENSE_RANK() OVER(ORDER BY mrr_idr DESC) FROM x;')

    def test_comparison_preserves_duplicates_and_nulls(self):
        def result(rows,cols=['value'],truncated=False): return dict(columns=cols,rows=rows,truncated=truncated)
        self.assertTrue(server.compare_results(result([[1],[None],[1]]),result([[1],[1],[None]]),{})['passed'])
        self.assertFalse(server.compare_results(result([[1],[None]]),result([[1],[1],[None]]),{})['passed'])
        self.assertFalse(server.compare_results(result([[1]],['wrong']),result([[1]]),{})['passed'])
        self.assertFalse(server.compare_results(result([[1]],truncated=True),result([[1]]),{})['passed'])

    def test_curriculum_completeness(self):
        self.assertEqual(len(server.EXERCISES),75)
        for n,(eid,e) in enumerate(server.EXERCISES.items(),1):
            self.assertEqual(eid,f'DL-{n:02}')
            for field in ('title','title_en','business_question','business_question_en','limitations','limitations_en','expected_output','required_tables'):
                self.assertTrue(e[field],(eid,field))
            self.assertIn(eid,server.REFERENCES)

@unittest.skipUnless(os.getenv('DATABASE_URL'),'Live database not configured')
class LiveAPI(unittest.TestCase):
    def setUp(self): self.client=server.app.test_client()
    def test_health_counts_and_cors(self):
        self.assertEqual(self.client.get('/health').status_code,200)
        query="SELECT (SELECT COUNT(*) FROM companies) AS companies,(SELECT COUNT(*) FROM users) AS users,(SELECT COUNT(*) FROM subscriptions) AS subscriptions,(SELECT COUNT(*) FROM payments) AS payments,(SELECT COUNT(*) FROM events) AS events"
        res=self.client.post('/api/query',json={'sql':query},headers={'Origin':'https://subhanaristiadi.github.io'})
        self.assertEqual(res.status_code,200,res.json)
        self.assertEqual(res.json['rows'],[[200,1000,250,500,5000]])
        self.assertEqual(res.headers['Access-Control-Allow-Origin'],'https://subhanaristiadi.github.io')
        self.assertNotIn('Access-Control-Allow-Origin',self.client.get('/health',headers={'Origin':'https://untrusted.invalid'}).headers)
    def test_correct_equivalent_wrong_and_forbidden_answers(self):
        good=self.client.post('/api/validate',json={'exercise_id':'DL-09','sql':'SELECT status, SUM(1) AS subscription_count FROM subscriptions GROUP BY status ORDER BY status DESC'})
        self.assertEqual(good.status_code,200,good.json)
        self.assertTrue(good.json['validation']['passed'])
        bad=self.client.post('/api/validate',json={'exercise_id':'DL-09','sql':'SELECT status,COUNT(*)+1 AS subscription_count FROM subscriptions GROUP BY status'})
        self.assertFalse(bad.json['validation']['passed'])
        self.assertEqual(self.client.post('/api/query',json={'sql':'DROP TABLE companies'}).status_code,422)
        self.assertEqual(self.client.post('/api/query',json={'sql':'SELECT 1; DELETE FROM companies'}).status_code,422)
        self.assertEqual(self.client.post('/api/query',json=[]).status_code,400)
    def test_reader_cannot_write_and_pii_absent(self):
        import psycopg2
        conn=server.connect_db()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='users'")
                self.assertFalse({'name','email'} & {r[0] for r in cur.fetchall()})
                cur.execute("SELECT has_table_privilege(current_user,'companies','INSERT'),has_table_privilege(current_user,'companies','UPDATE'),has_table_privilege(current_user,'companies','DELETE')")
                self.assertEqual(cur.fetchone(),(False,False,False))
                with self.assertRaises(psycopg2.Error): cur.execute("UPDATE companies SET mrr_idr=mrr_idr WHERE false")
        finally: conn.rollback();conn.close()

if __name__=='__main__': unittest.main()

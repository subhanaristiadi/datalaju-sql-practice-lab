"""Execute all reference SQL on the real database and finalize expected output columns."""
import json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server

def verify(finalize=False):
    conn=server.connect_db()
    exercises=json.loads(server.EXERCISES_PATH.read_text(encoding='utf-8'))
    result=[]
    try:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL statement_timeout='10s'")
            for exercise in exercises:
                sql=server.REFERENCES[exercise['id']]['sql']
                server.validate_sql(sql)
                cur.execute(sql)
                rows=cur.fetchmany(server.MAX_ROWS+1)
                columns=[c.name for c in cur.description]
                assert len(rows)<=server.MAX_ROWS, f"{exercise['id']}: exceeds validation limit"
                assert len(columns)==len(set(columns)), f"{exercise['id']}: ambiguous columns"
                if finalize: exercise['expected_output']=columns
                else: assert exercise['expected_output']==columns, exercise['id']
                result.append({'id':exercise['id'],'rows':len(rows),'columns':columns})
        if finalize: server.EXERCISES_PATH.write_text(json.dumps(exercises,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        report={'passed':len(result),'max_rows':max(x['rows'] for x in result),'exercises':result}
        report_dir=server.BASE_DIR/'.work'
        report_dir.mkdir(exist_ok=True)
        (report_dir/'sql-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'passed':report['passed'],'max_rows':report['max_rows']},ensure_ascii=False))
    finally: conn.rollback(); conn.close()

if __name__=='__main__': verify('--finalize' in sys.argv)

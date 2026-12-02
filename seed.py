"""Import the Datalaju CSVs into an EMPTY database, atomically. Never drops existing tables."""
import csv
import os
from getpass import getpass
from pathlib import Path
import argparse
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values

ROOT = Path(__file__).resolve().parent
TABLES = ('companies','users','subscriptions','payments','events')

def seed(conn, directory, reader_password):
    with conn, conn.cursor() as cur:
        cur.execute("SELECT tablename FROM pg_tables WHERE schemaname='public'")
        if cur.fetchall():
            raise RuntimeError('Refusing to seed a non-empty public schema.')
        cur.execute((ROOT/'schema.sql').read_text(encoding='utf-8'))
        for table in TABLES:
            cur.execute(sql.SQL('SELECT * FROM {} LIMIT 0').format(sql.Identifier(table)))
            columns = [c.name for c in cur.description]
            with (directory/f'{table}.csv').open(encoding='utf-8-sig',newline='') as f:
                rows = [tuple(row[c].strip() or None for c in columns) for row in csv.DictReader(f)]
            execute_values(cur,sql.SQL('INSERT INTO {} VALUES %s').format(sql.Identifier(table)),rows)
            print(f'{table}: {len(rows)} rows imported')
        cur.execute('CREATE ROLE datalaju_reader LOGIN PASSWORD %s', (reader_password,))
        cur.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
        cur.execute('SELECT current_database()')
        database = sql.Identifier(cur.fetchone()[0])
        cur.execute(sql.SQL('REVOKE TEMPORARY ON DATABASE {} FROM PUBLIC').format(database))
        cur.execute('GRANT USAGE ON SCHEMA public TO datalaju_reader')
        cur.execute('GRANT SELECT ON companies,users,subscriptions,payments,events TO datalaju_reader')
        cur.execute("ALTER ROLE datalaju_reader SET default_transaction_read_only=on")
        cur.execute("ALTER ROLE datalaju_reader SET statement_timeout='10s'")
        cur.execute("ALTER ROLE datalaju_reader SET search_path=public,pg_catalog")
        print('Created SELECT-only datalaju_reader')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    conn=psycopg2.connect(os.getenv('DATALAJU_OWNER_URL') or getpass('Owner connection URL: '),sslmode='require',connect_timeout=15)
    try: seed(conn,args.directory,os.getenv('DATALAJU_READER_PASSWORD') or getpass('New reader password: '))
    finally: conn.close()

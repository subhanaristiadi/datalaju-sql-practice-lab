"""Deployment helper: secrets arrive through stdin, never arguments or stdout."""
import json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
if '--interactive' in sys.argv:
    from getpass import getpass
    payload=json.loads(getpass('Ready for deployment JSON (input hidden): '))
else:
    payload=json.load(sys.stdin)
if payload['task']=='seed':
    import psycopg2
    from seed import seed
    conn=psycopg2.connect(payload['owner_url'],sslmode='require',connect_timeout=15)
    try: seed(conn,Path(payload['directory']),payload['reader_password'])
    finally: conn.close()
elif payload['task']=='verify':
    os.environ['DATABASE_URL']=payload['reader_url']
    os.environ['REQUIRE_NON_SUPERUSER']='true'
    from verify_database import verify
    verify(payload.get('finalize',False))
elif payload['task'] in ('test','verify_and_test'):
    os.environ['DATABASE_URL']=payload['reader_url']
    os.environ['REQUIRE_NON_SUPERUSER']='true'
    if payload['task']=='verify_and_test':
        from verify_database import verify
        verify()
    import unittest
    suite=unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parents[1]/'tests'))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())

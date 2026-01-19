#!/usr/bin/env python3
from app.services.query_analyzer import QueryAnalyzer

qa = QueryAnalyzer()

schema = {
    'DC_LOG': [
        {'name': 'ID', 'type': 'INT'},
        {'name': 'user_id', 'type': 'VARCHAR'},
        {'name': 'login_time', 'type': 'TIMESTAMP'},
        {'name': 'logout_time', 'type': 'TIMESTAMP'},
        {'name': 'ip_address', 'type': 'VARCHAR'},
    ]
}

command = 'pada table DC_LOG berapa user yang login hari ini'

print('='*80)
print('COMMAND:')
print(f'  "{command}"')
print('='*80)
print()

databases = ['mysql', 'postgresql', 'oracle']

for db in databases:
    intent = qa.analyze_intent(command)
    sql = qa.generate_sql(command, intent, schema, db)
    print(f'{db.upper()}:')
    print(f'{sql}')
    print()

import csv, os
from pathlib import Path
TRUST_FILE = Path('logs/user_trust_log.csv')
os.makedirs('logs', exist_ok=True)
if not TRUST_FILE.exists():
    with TRUST_FILE.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['user_id','username','trust_score'])
def get_trust(user_id):
    uid = str(user_id)
    with TRUST_FILE.open('r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r['user_id'] == uid:
                return int(r['trust_score'])
    return 50
def set_trust(user_id, username, score):
    uid = str(user_id)
    rows = []
    found = False
    with TRUST_FILE.open('r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r['user_id'] == uid:
                r['trust_score'] = str(score)
                r['username'] = username or r.get('username','')
                found = True
            rows.append(r)
    if not found:
        rows.append({'user_id': uid, 'username': username or '', 'trust_score': str(score)})
    with TRUST_FILE.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['user_id','username','trust_score'])
        writer.writeheader()
        writer.writerows(rows)

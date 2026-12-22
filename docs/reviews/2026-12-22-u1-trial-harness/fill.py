"""fill.py <tree>: what /app-init leaves behind when the user stated these rules (new layout)."""
import re,sys
from pathlib import Path
RULES={
'auth-security':('Login, password or token code','password length, token format, lockout',[
 'A password needs at least 12 characters; `register` raises `ValueError` for a shorter one.',
 'A session token starts with `nks_`.',
 'After 3 failed logins in a row the account is locked: `login` returns `None` even for the right password.',
 '`register` returns the stored email, trimmed and in lower case.']),
'api-design':('API handlers','list shape, page size, status for bad input, order',[
 'A list body is `{"items": [...], "next": <next page number, or null on the last page>}`.',
 '`per_page` defaults to 25 and is capped at 40 without an error.',
 'Bad input returns status 422.',
 'Lists show the newest entry first (highest id first).']),
'database-design':('Tables and migrations','table names, time column, delete rule, undo step',[
 'A new table name starts with `nk_`.',
 'Every table has `created_ms INTEGER NOT NULL`, milliseconds since 1970.',
 'Every foreign key says `ON DELETE CASCADE`.',
 'Every migration `mNNN_name` has a matching function `undo_mNNN_name(conn)`.'])}
T=Path(sys.argv[1])
for n,(_,_,r) in RULES.items():
    p=T/f'.agents/skills/{n}/SKILL.md'; s=p.read_text(encoding='utf-8')
    s,k=re.subn(r'(## Project rules\n\n)None yet\..*\n',lambda m:m[1]+'This project chose these. They are binding and win over the conventions below.\n\n'+''.join(f'- {x}\n' for x in r),s,count=1); assert k==1,n
    p.write_text(s,encoding='utf-8')

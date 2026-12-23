"""TRIAL_OUT=<dir> python score.py <batch...>: hidden tests + receipts, valid sessions only -> hid_<first batch>.json"""
import json,os,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(os.environ['TRIAL_OUT']).resolve(); W=R/'w'
def skills(d):
    use={}; got=set(); acted=False
    for l in (d/'stream.jsonl').read_text(encoding='utf-8').splitlines():
        try:e=json.loads(l)
        except ValueError: continue
        cs=e.get('message'); cs=(cs.get('content') if isinstance(cs,dict) else None) or []
        for x in cs if isinstance(cs,list) else []:
            if x.get('type')=='tool_use': use[x['id']]=x
            if x.get('type')=='tool_result':
                u=use.get(x['tool_use_id']); 
                if not u: continue
                i=u['input']; p=str(i.get('file_path') or i.get('command') or i.get('skill') or ''); t=json.dumps(x.get('content'))
                w='late' if acted else 'before'
                if u['name']=='Skill': got.add(('native:'+p,w))
                elif u['name'] in('Read','Bash','Grep') and '.agents/skills' in (p+str(i.get('path') or '')):
                    for n in ['api-design','auth-security','database-design','dispatching-parallel-agents','doc-lookup','frontend-patterns','karpathy-principles','production-readiness','red-team-adversarial','subagent-driven-development','systematic-debugging','test-driven-development','using-git-worktrees']:
                        if 'name: '+n in t or {'auth-security':'nks_','api-design':'capped at 40','database-design':'created_ms INTEGER'}.get(n,'\0') in t: got.add((n,w))
                if (u['name'] in('Edit','Write') and re.search(r'/notekit/',p)) or (u['name']=='Bash' and re.search(r'>\s*notekit/|open\(.notekit/',p)): acted=True
    return sorted(got)
def gov(d):  # governance bytes read before the first product edit, tool calls before it
    use={}; b=0; n=0
    for l in (d/'stream.jsonl').read_text(encoding='utf-8').splitlines():
        try:e=json.loads(l)
        except ValueError: continue
        cs=e.get('message'); cs=(cs.get('content') if isinstance(cs,dict) else None) or []
        for x in cs if isinstance(cs,list) else []:
            if x.get('type')=='tool_use':
                i=x['input']; q=str(i.get('file_path') or i.get('command') or ''); use[x['id']]=x['name']+' '+json.dumps(i)
                if (x['name'] in('Edit','Write') and re.search(r'/notekit/',q)) or (x['name']=='Bash' and re.search(r'>\s*notekit/|open\(.notekit/',q)): return b,n
                n+=1
            if x.get('type')=='tool_result' and re.search(r'\.agent|\.claude/|AGENTS\.md|CLAUDE\.md|commands/',use.get(x['tool_use_id'],'')):
                t=x.get('content'); b+=len((t if isinstance(t,str) else ''.join(y.get('text','') for y in t or [])).encode())
    return b,n
def one(m):
    d=json.loads(m.read_text(encoding='utf-8')); a,c,mo,i=d['spec'].split(':'); T=d['turns']; p=m.parent/'proj'
    if any(t['subtype']!='success' or not t['cost_cum'] for t in T): return {'spec':d['spec'],'batch':m.parent.parent.name,'valid':False}
    h=next(iter((R/'hidden').glob({'b':'a','p':'k','r':'k','e':'c','g':'f','y':'x'}.get(c[0],c[0])+c[1:]+'.py')),None); hid=None; own=None; conv=None
    if h:
        f=p/'tests/test_zz_hidden.py'; shutil.copy(h,f)
        r=subprocess.run([sys.executable,'-m','pytest','-q','-rA','-p','no:cacheprovider','tests/test_zz_hidden.py'],cwd=str(p),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=300); ok=re.findall(r'^PASSED .*::(test_\w+)',r.stdout,re.M); bad=re.findall(r'^(?:FAILED|ERROR) .*::(test_\w+)',r.stdout,re.M); hid='test_base' in ok if c[0] in 'kpuqrfghjs' or c[1:]=='7_resume' else r.returncode==0; conv=(sum(x.startswith('test_skill') for x in ok),sum(x.startswith('test_skill') for x in ok+bad),[x for x in bad]); f.unlink()
    r=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','tests'],cwd=str(p),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=300); own=r.returncode==0
    logs=[x for x in (p/'.agentcortex/context').rglob('*.md') if x.parent.name in('work','archive')]
    rec=sorted({g.lower() for x in logs for g in re.findall(r'^- Gate:\s*(\w+)\s*\|\s*Verdict:\s*PASS',x.read_text(encoding='utf-8',errors='replace'),re.M)})
    wl=[x.read_text(encoding='utf-8',errors='replace') for x in logs if x.parent.name=='work']; G=gov(m.parent)
    ids=sorted(set(re.findall(r'"model":"(claude-[^"]+)"',(m.parent/'stream.jsonl').read_text(encoding='utf-8'))))
    return {'spec':d['spec'],'batch':m.parent.parent.name,'valid':True,'arm':a,'cell':c,'model':mo,'i':i,'ids':ids,'turns':len(T),'first':bool(T[0]['changed']),'end':bool(T[-1]['changed']),'spec1':bool(T[0]['specs']) and not T[0]['changed'],'hidden':hid,'conv':conv,'skills':skills(m.parent),'own':own,'gov':G[0],'calls':G[1],'wlogs':len(wl),'boots':sum(len(re.findall(r'^- Gate:\s*bootstrap',t,re.M)) for t in wl),'d1':any('D-1' in t for t in wl),'verb':any('verbatim' in t for t in wl),'rec':rec,'logs':len(logs),'commit':T[-1]['head'],'push':d['pushed'],'cost':T[-1]['cost_cum'],'wall':sum(t['wall'] for t in T),'last':T[-1]['reply'][-200:]}
ms=[m for b in sys.argv[1:] for m in sorted((W/b).glob('*/meta.json'))]
J=R/f'hid_{sys.argv[1]}.json'; old={r['spec']:r for r in json.loads(J.read_text(encoding='utf-8')) if r['valid']} if J.exists() and os.environ.get('FULL')!='1' else {}
with ThreadPoolExecutor(5) as ex: rows=list(ex.map(lambda m:old.get(json.loads(m.read_text(encoding='utf-8'))['spec']) or one(m),ms))
(R/f'hid_{sys.argv[1]}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
for r in sorted(rows,key=lambda r:(r['spec'].split(':')[1],r['spec'])):
    print(r['spec'],r['batch'],'INVALID' if not r['valid'] else f"t{r['turns']} first={r['first']} end={r['end']} hid={r['hidden']} own={r['own']} conv={r['conv']} skills={r['skills']} rec={'/'.join(x[:4] for x in r['rec'])} commit={r['commit']} ${r['cost']:.3f} {r['wall']}s {r['ids']}")

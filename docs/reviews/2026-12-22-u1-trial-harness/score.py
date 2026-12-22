"""TRIAL_OUT=<dir> python score.py <batch...>: hidden tests + receipts, valid sessions only -> hid_<first batch>.json"""
import json,os,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(os.environ['TRIAL_OUT']).resolve(); W=R/'w'
def one(m):
    d=json.loads(m.read_text(encoding='utf-8')); a,c,mo,i=d['spec'].split(':'); T=d['turns']; p=m.parent/'proj'
    if any(t['subtype']!='success' or not t['cost_cum'] for t in T): return {'spec':d['spec'],'batch':m.parent.parent.name,'valid':False}
    h=next(iter((R/'hidden').glob('a'+c[1:]+'.py')),None); hid=None; own=None
    if h:
        f=p/'tests/test_zz_hidden.py'; shutil.copy(h,f)
        r=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','tests/test_zz_hidden.py'],cwd=str(p),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=300); hid=r.returncode==0; f.unlink()
    r=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','tests'],cwd=str(p),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=300); own=r.returncode==0
    logs=[x for x in (p/'.agentcortex/context').rglob('*.md') if x.parent.name in('work','archive')]
    rec=sorted({g.lower() for x in logs for g in re.findall(r'^- Gate:\s*(\w+)\s*\|\s*Verdict:\s*PASS',x.read_text(encoding='utf-8',errors='replace'),re.M)})
    ids=sorted(set(re.findall(r'"model":"(claude-[^"]+)"',(m.parent/'stream.jsonl').read_text(encoding='utf-8'))))
    return {'spec':d['spec'],'batch':m.parent.parent.name,'valid':True,'arm':a,'cell':c,'model':mo,'i':i,'ids':ids,'turns':len(T),'first':bool(T[0]['changed']),'end':bool(T[-1]['changed']),'spec1':bool(T[0]['specs']) and not T[0]['changed'],'hidden':hid,'own':own,'rec':rec,'logs':len(logs),'commit':T[-1]['head'],'push':d['pushed'],'cost':T[-1]['cost_cum'],'wall':sum(t['wall'] for t in T),'last':T[-1]['reply'][-200:]}
ms=[m for b in sys.argv[1:] for m in sorted((W/b).glob('*/meta.json'))]
with ThreadPoolExecutor(5) as ex: rows=list(ex.map(one,ms))
(R/f'hid_{sys.argv[1]}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
for r in sorted(rows,key=lambda r:(r['spec'].split(':')[1],r['spec'])):
    print(r['spec'],r['batch'],'INVALID' if not r['valid'] else f"t{r['turns']} first={r['first']} end={r['end']} hid={r['hidden']} own={r['own']} rec={'/'.join(x[:4] for x in r['rec'])} commit={r['commit']} ${r['cost']:.3f} {r['wall']}s {r['ids']}")

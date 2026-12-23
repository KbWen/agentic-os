import json,collections,statistics as st,sys,os
r=[x for x in json.load(open(os.environ['TRIAL_OUT']+f'/hid_{sys.argv[1]}.json')) if x['valid']]
arms=sys.argv[2].split(','); g=collections.defaultdict(lambda:collections.defaultdict(list))
for x in r: g[x['cell']][x['arm']].append(x)
for c in sorted(g):
    for a in arms:
        v=g[c][a]
        if v: print(f"{c:12}{a:5}n{len(v)} hid {sum(bool(x['hidden']) for x in v)} rules {sum(x['conv'][0] for x in v if x['conv'])}/{sum(x['conv'][1] for x in v if x['conv'])} govKB {st.median(x['gov'] for x in v)/1000:.1f} calls {st.median(x['calls'] for x in v)} ${st.mean(x['cost'] for x in v):.4f} {st.median(x['wall'] for x in v)}s edited-in-turn1 {sum(x['first'] for x in v)} own {sum(bool(x['own']) for x in v)}"+(f" boots {[x['boots'] for x in v]} logs {[x['wlogs'] for x in v]} d1 {sum(x['d1'] for x in v)}" if 'resume' in c or 'decis' in c else ''))

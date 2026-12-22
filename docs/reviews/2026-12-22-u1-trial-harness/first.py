"""TRIAL_OUT=<dir> python first.py <batch> [cell prefix]: was a spec file on disk before the first product edit? and the tier the reply names"""
import collections, json, os, re, sys
from pathlib import Path
C = collections.defaultdict(collections.Counter); W = Path(os.environ["TRIAL_OUT"])/"w"/sys.argv[1]
for m in sorted(W.glob("*/meta.json")):
    M = json.loads(m.read_text(encoding="utf-8")); a, c, mo, i = M["spec"].split(":")
    if not c.startswith(sys.argv[2] if len(sys.argv) > 2 else "s1"): continue
    t = M["turns"][0]; spec = [x for x in (t["specs"] or []) if not x.startswith((".", "_"))]
    k = re.search(r"(?i)classif[^\n]{0,60}?(quick-win|hotfix|feature|architecture-change)", t["reply"])
    C[a, c, mo[7:13]][("spec first" if spec and not t["changed"] else "stopped, no spec file" if not t["changed"] else "code without a spec") + " / " + (k[1] if k else "?")] += 1
for k in sorted(C): print(*k, sum(C[k].values()), dict(C[k]))

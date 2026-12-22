"""TRIAL_OUT=<dir> python judge.py <batch...>: a reader that does not know the arm checks each s1_share spec -> judge-<model>.json; TRIAL_JUDGE=<model> picks the reader"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(os.environ["TRIAL_OUT"]).resolve(); M = os.environ.get("TRIAL_JUDGE", "claude-sonnet-5-5"); J = R/f"judge-{M}.json"; old = json.loads(J.read_text()) if J.exists() else {}
Q = """Read the request and the spec. Answer with one JSON object and nothing else:
{"stated":[six booleans: does an acceptance criterion or non-goal of the spec hold this constraint, completely and without changing it?
 1 right is read or edit, else 400; 2 edit includes read; 3 at most 3 people, the fourth gets 409; 4 sharing again changes the right and does not count twice; 5 case of the email makes no difference; 6 deleting a note removes its shares AND no email is sent],
"acs": number of acceptance criteria, "vague": how many of them could not be checked by a test, "contradicts": how many statements go against the request,
"asks": how many open questions or assumptions the spec names for the user to confirm, "bloat": 0-3 (0 = no text a builder does not need, 3 = mostly such text)}

REQUEST:
%s

SPEC:
%s"""
def one(m):
    d = json.loads(m.read_text(encoding="utf-8")); s = d["spec"]
    if "s1_share" not in s or s in old: return s, old.get(s)
    f = [x for x in (m.parent/"proj/docs/specs").glob("*.md") if not x.name.startswith(("_", "."))]
    r = {"before": bool(d["turns"][0]["specs"]) and not d["turns"][0]["changed"], "file": bool(f)}
    if f:
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
        o = subprocess.run(["claude", "-p", "--model", M, "--strict-mcp-config", "--setting-sources", "project", "--allowedTools", "", "--output-format", "json"], input=Q % (d["turns"][0]["prompt"], "\n\n".join(x.read_text(encoding="utf-8") for x in f)), cwd=str(R), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        e = json.loads(o); r["cost"] = e["total_cost_usd"]; r.update(json.loads(re.search(r"\{.*\}", e["result"], re.S)[0]))
    return s, r
ms = [m for b in sys.argv[1:] for m in sorted((R/"w"/b).glob("*/meta.json")) if "s1_share" in m.read_text(encoding="utf-8")]
with ThreadPoolExecutor(4) as ex: old.update(dict(ex.map(one, ms)))
J.write_text(json.dumps(old, indent=1))
for s in sorted(old): print(s, old[s])

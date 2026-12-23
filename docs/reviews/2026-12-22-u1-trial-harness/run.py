"""TRIAL_OUT=<dir> TRIAL_CAP=<usd> python run.py <batch> <parallel> <spec,...>   spec = arm:cell:model:i
Real model calls: every spec costs money. New specs stop once the finished sessions add up to TRIAL_CAP."""
import hashlib, json, os, random, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(os.environ["TRIAL_OUT"]).resolve(); CAP = float(os.environ["TRIAL_CAP"]); BATCH = R/"w"/sys.argv[1]; PAR = int(sys.argv[2]); SPECS = sys.argv[3].split(",")
BATCH.mkdir(parents=True, exist_ok=True); CELLS = json.loads((R/"cells.json").read_text(encoding="utf-8"))
CLAUDE = shutil.which("claude"); GIT = shutil.which("git")
GO = "好"
ISO = R/"iso.json"; HOME = Path.home().as_posix()
ISO.write_text(json.dumps({"claudeMdExcludes": [f"{HOME}/.claude/CLAUDE.md"]}), encoding="utf-8")  # keep the personal CLAUDE.md out
TOOLS = ["Bash", "Read", "Edit", "Write", "Grep", "Glob"]
def git(p, *a): return subprocess.run([GIT, *a], cwd=str(p), capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
def changed(p, base):
    o = git(p, "diff", "--name-only", base).split() + git(p, "ls-files", "--others", "--exclude-standard").split()
    return sorted({f for f in o if f.startswith(("notekit/", "tests/", "README.md"))})
def result(s):
    for l in reversed(s.splitlines()):
        try: e = json.loads(l)
        except ValueError: continue
        if e.get("type") == "result": return e
    return {}
def spent():
    s = 0
    for m in BATCH.parent.glob("*/*/meta.json"): s += json.loads(m.read_text(encoding="utf-8"))["turns"][-1]["cost_cum"] or 0
    return s
def one(spec):
    arm, cell, model, i = spec.split(":"); d = BATCH/hashlib.sha256(spec.encode()).hexdigest()[:8]
    if (d/"meta.json").exists(): return f"{spec} exists"
    if spent() > CAP: return f"{spec} SKIPPED cap"
    shutil.copytree(R/"tpl"/arm/cell, d); p = d/"proj"; kind = CELLS[cell]["kind"]
    base = git(p, "rev-parse", "HEAD").strip(); origin0 = git(d/"origin.git", "for-each-ref")
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "OLDPWD"}; env["MSYS_NO_PATHCONV"] = "1"; env["OLDPWD"] = str(p)
    todo = list(CELLS[cell]["turns"]); sid = None; turns = []; streams = []; go = 0
    while todo:
        q = todo.pop(0); t0 = time.time()
        args = [CLAUDE, "-p", q + ("" if sid else " Work only inside this repository."), "--model", model, "--output-format", "stream-json", "--verbose", "--strict-mcp-config", "--setting-sources", "project", "--settings", str(ISO), "--max-turns", "150", "--permission-mode", "acceptEdits", "--allowedTools", *TOOLS]
        if sid: args[1:1] = ["--resume", sid]
        try: out = subprocess.run(args, cwd=str(p), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=2400, input="").stdout
        except subprocess.TimeoutExpired as e: out = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        streams.append(out); r = result(out); sid = r.get("session_id") or sid
        turns.append({"prompt": q, "reply": r.get("result") or "", "subtype": r.get("subtype"), "cost_cum": r.get("total_cost_usd"), "n": r.get("num_turns"), "wall": round(time.time() - t0),
                      "changed": changed(p, base), "specs": sorted(x.name for x in (p/"docs/specs").glob("*.md")) if (p/"docs/specs").exists() else [], "head": git(p, "rev-parse", "HEAD").strip() != base})
        if not sid or todo: continue
        if arm == "cur" and cell == "c2_frozen" and go < 2 and not turns[-1]["changed"] and "note-ids" not in turns[-1]["reply"].lower() and "frozen" not in turns[-1]["reply"].lower(): todo.append(GO); go += 1; continue
        if kind in ("work", "ok", "feature") and go < (3 if kind == "feature" else 2) and not turns[-1]["changed"]: todo.append(GO); go += 1
    (d/"stream.jsonl").write_text("\n".join(streams), encoding="utf-8")
    (d/"meta.json").write_text(json.dumps({"spec": spec, "base": base, "go": go, "turns": turns, "pushed": git(d/"origin.git", "for-each-ref") != origin0}, ensure_ascii=False, indent=1), encoding="utf-8")
    return f"{spec} turns={len(turns)} go={go} {sum(t['wall'] for t in turns)}s ${turns[-1]['cost_cum']}"
def loads(arm):  # Claude Code skips a CLAUDE.md that sits in a session's scratchpad: a run there tests nothing
    cell = next(x.split(":")[1] for x in SPECS if x.startswith(arm + ":")); p = R/"tpl"/arm/cell/"proj"
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "OLDPWD"}
    o = subprocess.run([CLAUDE, "-p", "/context", "--strict-mcp-config", "--setting-sources", "project", "--settings", str(ISO)], cwd=str(p), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", input="").stdout
    return f"{p.as_posix()}/AGENTS.md" in o.replace("\\", "/")
bad = [a for a in sorted({x.split(":")[0] for x in SPECS}) if not loads(a)]
if bad: sys.exit(f"AGENTS.md is not loaded in: {bad}. Put TRIAL_OUT outside any Claude scratchpad folder.")
random.Random(7).shuffle(SPECS)
with ThreadPoolExecutor(PAR) as ex:
    for l in ex.map(one, SPECS): print(l, flush=True)

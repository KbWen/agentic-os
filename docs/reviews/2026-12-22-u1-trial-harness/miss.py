"""TRIAL_OUT=<dir> python miss.py <batch>: sessions per arm and cell, and how many failed each hidden test"""
import collections, json, os, sys
C = collections.defaultdict(collections.Counter)
for x in json.load(open(f"{os.environ['TRIAL_OUT']}/hid_{sys.argv[1]}.json", encoding="utf-8")):
    if x["valid"] and x["conv"]: C[x["cell"], x["arm"], x["model"][7:13]].update([t.replace("test_", "") for t in x["conv"][2]] + ["n"])
for k in sorted(C): print(*k, dict(C[k]))

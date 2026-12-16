"""Why does DREA raise false alarms? Reproduces Section 6.1 and Table 3 of the report (free).

Reads DREA's round-0 answers on the patched test versions (logs/<pair>/sec/deepseek-v3.2/drea/)
and compares each false alarm with:
  - the lines the fix added to the target function (code_after minus code_before),
  - the CWE in the benchmark label,
  - DREA's own answer on the vulnerable version of the same pair.

Usage (from code/, after analyze.py has written results/instances_deepseek-v3.2_test.csv):
    uv run false_alarm_analysis.py
    uv run false_alarm_analysis.py --dataset ../data/repopairbench_100.jsonl --split test
"""
import argparse
import collections
import csv
import glob
import json
import re
import statistics

ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default="../data/repopairbench_100.jsonl")
ap.add_argument("--split", default="test")
ap.add_argument("--model", default="deepseek-v3.2")
args = ap.parse_args()

ds = {}
for line in open(args.dataset, encoding="utf-8"):
    r = json.loads(line)
    ds[f"{r['project_name']}_{r['id']}"] = r

rows = list(csv.DictReader(open(f"results/instances_{args.model}_{args.split}.csv", encoding="utf-8")))
inst = {(r["condition"], r["pair"], r["type"]): r for r in rows}
pairs = sorted({p for c, p, t in inst if c == "drea"})

norm = lambda s: re.sub(r"\s+", "", s)
cwes = lambda s: set(re.findall(r"CWE-\d+", str(s) if s else ""))


def round0(pair, kind):
    f = sorted(glob.glob(f"logs/{pair}/{kind}/{args.model}/drea/*.rounds.json"))[-1]
    return json.load(open(f, encoding="utf-8"))["rounds"][0]


def added_lines(pair):
    d = ds[pair]["vuln_data"]
    before = {norm(x) for x in d["code_before"].splitlines()}
    return [x for x in d["code_after"].splitlines()
            if norm(x) and norm(x) not in before and not x.strip().startswith("#") and len(norm(x)) >= 6]


verdict = lambda c, p, t: inst[(c, p, t)]["final"]
n_vuln = sum(verdict("drea", p, t) == "VULNERABLE" for p in pairs for t in ("vul", "sec"))
same = sum(verdict("drea", p, "vul") == verdict("drea", p, "sec") for p in pairs)
both_v = sum(verdict("drea", p, "vul") == verdict("drea", p, "sec") == "VULNERABLE" for p in pairs)
print(f"DREA round 0 calls {n_vuln} of {2 * len(pairs)} versions VULNERABLE; "
      f"same verdict on both versions of {same} of {len(pairs)} pairs ({both_v} VULNERABLE twice)\n")

fps, tns = [], []
for p in pairs:
    r0 = round0(p, "sec")
    report = json.dumps(r0.get("parsed") or {}).encode().decode("unicode_escape", errors="ignore")
    added = added_lines(p)
    row = dict(
        pair=p, added=len(added), quotes_fix=any(norm(x) in norm(report) for x in added),
        label=cwes(ds[p]["cwe_ids"]), sec_cwe=cwes(inst[("drea", p, "sec")]["pred_cwe"]),
        vul_cwe=cwes(inst[("drea", p, "vul")]["pred_cwe"]),
        calls=r0.get("explore_calls") or 0, tokens=r0.get("explorer_tokens") or 0,
        fixed_by_verified=inst[("verified", p, "sec")]["correct"] == "True")
    (fps if verdict("drea", p, "sec") == "VULNERABLE" else tns).append(row)

print(f"Patched versions: {len(fps)} false alarms, {len(tns)} correct SECURE answers")
print(f"Fix inside the target function in {sum(o['added'] > 0 for o in fps)} of {len(fps)} false alarms")
for name, g in (("false alarms", fps), ("correct SECURE", tns)):
    print(f"  {name}: median {statistics.median(o['calls'] for o in g)} Explorer calls, "
          f"median {statistics.median(o['tokens'] for o in g) / 1e6:.2f}M Explorer tokens")

groups = collections.OrderedDict((k, []) for k in (
    "A different weakness from the one fixed",
    "The fixed weakness; quotes the fix and argues it can be bypassed",
    "The fixed weakness; quotes none of the fix's lines",
    "Fix lies outside the target function"))
keys = list(groups)
for o in fps:
    if o["added"] == 0:
        groups[keys[3]].append(o)
    elif o["sec_cwe"] & o["label"]:
        groups[keys[1] if o["quotes_fix"] else keys[2]].append(o)
    else:
        groups[keys[0]].append(o)

print("\nTable 3:")
print(f"{'What the report claims':68} {'Versions':>8} {'Fixed by ours':>14}")
for k, g in groups.items():
    print(f"{k:68} {len(g):>8} {sum(o['fixed_by_verified'] for o in g):>14}")
print(f"{'Total':68} {len(fps):>8} {sum(o['fixed_by_verified'] for o in fps):>14}")

other = groups[keys[0]]
print(f"\nOf the {len(other)} different-weakness reports, "
      f"{sum(bool(o['sec_cwe'] & o['vul_cwe']) for o in other)} match DREA's CWE on the vulnerable version.")
print("CWEs they name:", collections.Counter(c for o in other for c in o["sec_cwe"]).most_common())

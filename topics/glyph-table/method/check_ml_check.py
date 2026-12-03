"""Score the answers to the ML-suggestion check set (added 2026-12-03).
Pre-registration: results/preregistration-ml-check-2026-12.md (with its addendum).
Usage: python check_ml_check.py <key.json> <answers.json>
"""
import json, sys, unicodedata
def n(s): return None if s is None else unicodedata.normalize("NFKC", s)
key = {k["id"]: k for k in json.load(open(sys.argv[1]))}
ans = json.load(open(sys.argv[2]))
assert sorted(a["id"] for a in ans) == sorted(key)
out = {"wrong_caught": 0, "wrong_total": 0, "wrong_fix_right": 0, "right_flagged": 0, "right_total": 0,
       "typed_right": 0, "typed_wrong": 0, "typed_non": 0, "typed_unknown": 0, "typed_total": 0, "items": []}
for a in ans:
    k = key[a["id"]]; row = {"id": a["id"], "kind": k["kind"], "truth": k["truth"]}
    if k["kind"] == "suggest":
        row.update(suggestion=k["suggestion"], right=k["right"], verdict=a["verdict"], fix=a.get("fix"))
        if k["right"]:
            out["right_total"] += 1; out["right_flagged"] += a["verdict"] == "wrong"
        else:
            out["wrong_total"] += 1; out["wrong_caught"] += a["verdict"] == "wrong"
            truth = "NON" if k["truth"] is None else n(k["truth"])
            out["wrong_fix_right"] += a["verdict"] == "wrong" and n(a.get("fix")) == truth
    else:
        row.update(typed=a["typed"]); out["typed_total"] += 1
        if a["typed"] == "NON": out["typed_non"] += 1
        elif a["typed"] == "UNKNOWN": out["typed_unknown"] += 1
        elif n(a["typed"]) == n(k["truth"]): out["typed_right"] += 1
        else: out["typed_wrong"] += 1
    out["items"].append(row)
out["C1_pass"] = out["wrong_caught"] >= 7
out["C2_pass"] = out["right_flagged"] <= 2
print(json.dumps(out, ensure_ascii=False, indent=1))

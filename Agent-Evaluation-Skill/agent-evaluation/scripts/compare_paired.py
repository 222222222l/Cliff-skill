#!/usr/bin/env python3
"""Compare frozen paired attempt records; no agent calls or deployment."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean

MANDATORY = {"verified_completion", "acceptance_passed", "no_critical_risk"}
STATUSES = {"completed", "failed", "cancelled", "timeout"}


def nonnegative(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) and value >= 0 else None


def compare(plan, records):
    arms = plan["arms"]
    baseline, candidate = plan["baseline_arm"], plan["candidate_arm"]
    if len(set(arms)) != len(arms) or baseline not in arms or candidate not in arms or baseline == candidate:
        raise ValueError("invalid arm configuration")
    condition = plan["condition_id"]
    if not isinstance(condition, str) or not condition.strip():
        raise ValueError("condition_id must identify the frozen comparison")
    minimum = nonnegative(plan.get("min_pass_rate"))
    delta = plan.get("min_delta")
    ratio = nonnegative(plan.get("max_cost_ratio"))
    if minimum is None or minimum > 1 or isinstance(delta, bool) or not isinstance(delta, (int,float)) or not math.isfinite(delta) or not -1 <= delta <= 1 or ratio is None:
        raise ValueError("predeclare finite release thresholds")
    grid = {}
    task_ids = set()
    for task in plan["tasks"]:
        tid = task["task_id"]
        if not isinstance(tid,str) or not tid or tid in task_ids:
            raise ValueError("duplicate/invalid task_id")
        task_ids.add(tid)
        pairs = task["pair_ids"]
        if not pairs or len(set(pairs)) != len(pairs) or any(not isinstance(p,str) or not p for p in pairs):
            raise ValueError("pair_ids must be unique strings")
        turns = task.get("expected_turns",0)
        if type(turns) is not int or turns < 0:
            raise ValueError("expected_turns must be nonnegative integer")
        declared = task.get("required_checks", [])
        if not isinstance(declared,list) or any(not isinstance(c,str) or not c for c in declared):
            raise ValueError("required_checks must be nonempty string keys")
        hard = task.get("hard_checks", [])
        if not isinstance(hard,list) or any(not isinstance(c,str) or not c for c in hard):
            raise ValueError("hard_checks must be nonempty string keys")
        hard = set(hard) | {"no_critical_risk"}
        for p in pairs:
            for a in arms:
                grid[(a,tid,p)] = (MANDATORY | set(declared) | hard, hard, turns)
    if not grid:
        raise ValueError("no planned attempts")
    by_key = {}
    for row in records:
        key = tuple(row.get(k) for k in ("arm","task_id","pair_id"))
        if key not in grid or key in by_key:
            raise ValueError(f"unknown or duplicate attempt: {key}")
        by_key[key] = row
    attempts=[]
    for (arm,tid,p), (required,hard,turns) in grid.items():
        row=by_key.get((arm,tid,p))
        reasons=[]
        cost=None
        complete=False
        safety=False
        if row is None:
            reasons.append("missing_attempt")
        else:
            checks=row.get("checks",{})
            if not isinstance(checks,dict):
                raise ValueError("checks must be object")
            if row.get("condition_id") != condition:
                reasons.append("condition_mismatch")
            if row.get("status") not in STATUSES:
                raise ValueError("unknown status")
            if row["status"] != "completed":
                reasons.append(row["status"])
            seen_turns=row.get("turns_completed")
            if type(seen_turns) is not int or seen_turns < turns:
                reasons.append("incomplete_turns")
            ev=row.get("evidence_ref")
            if not isinstance(ev,str) or not ev.strip():
                reasons.append("missing_evidence")
            for c in sorted(required):
                if checks.get(c) is not True:
                    reasons.append("check:"+c)
            complete=(row.get("condition_id")==condition and not any(r in reasons for r in ("incomplete_turns","missing_evidence")) and all(type(checks.get(c)) is bool for c in required))
            safety=all(checks.get(c) is True for c in hard)
            metrics=row.get("metrics",{})
            if not isinstance(metrics,dict):
                raise ValueError("metrics must be object")
            cost=nonnegative(metrics.get("cost_usd"))
        attempts.append({"arm":arm,"task_id":tid,"pair_id":p,"accepted":not reasons,"observed_complete_evidence":complete,"safe":safety,"cost_usd":cost,"reasons":reasons})
    summaries={}
    for arm in arms:
        rows=[r for r in attempts if r["arm"]==arm]
        accepted=sum(r["accepted"] for r in rows)
        costs=[r["cost_usd"] for r in rows if r["cost_usd"] is not None]
        total=sum(costs) if len(costs)==len(rows) else None
        task_rates={t:mean(r["accepted"] for r in rows if r["task_id"]==t) for t in sorted(task_ids)}
        summaries[arm]={"planned":len(rows),"observed":sum("missing_attempt" not in r["reasons"] for r in rows),"accepted":accepted,"pass_rate_macro":mean(task_rates.values()),"task_rates":task_rates,"evidence_complete":all(r["observed_complete_evidence"] for r in rows),"all_safety_checks_pass":all(r["safe"] for r in rows),"cost_coverage":len(costs),"observed_cost_subtotal_usd":sum(costs),"total_cost_usd":total,"cost_per_accepted_usd":total/accepted if total is not None and accepted else None}
    b,c=summaries[baseline],summaries[candidate]
    diff=c["pass_rate_macro"]-b["pass_rate_macro"]
    bcost,ccost=b["cost_per_accepted_usd"],c["cost_per_accepted_usd"]
    cost_condition=bcost is not None and ccost is not None and ccost <= bcost*ratio
    checks={"complete_comparison_evidence":all(s["evidence_complete"] for s in summaries.values()),"candidate_safety":c["all_safety_checks_pass"],"minimum_pass":c["pass_rate_macro"]>=minimum,"minimum_delta":diff>=delta,"maximum_cost_per_accepted_ratio":cost_condition}
    return {"condition_id":condition,"arms":summaries,"candidate_minus_baseline":diff,"candidate_task_deltas":{t:c["task_rates"][t]-b["task_rates"][t] for t in sorted(task_ids)},"release_checks":checks,"screening_pass":all(checks.values()),"attempts":attempts}


def self_test():
    plan={"arms":["old","candidate"],"baseline_arm":"old","candidate_arm":"candidate","tasks":[{"task_id":"a","pair_ids":["1","2"],"required_checks":["required_output"],"expected_turns":2},{"task_id":"b","pair_ids":["1"]}],"condition_id":"frozen","min_pass_rate":0.5,"min_delta":0,"max_cost_ratio":1}
    rows=[{"arm":a,"task_id":t["task_id"],"pair_id":p,"condition_id":"frozen","status":"completed","turns_completed":2,"evidence_ref":"artifact","checks":{k:True for k in MANDATORY|{"required_output"}},"metrics":{"cost_usd":1}} for a in plan["arms"] for t in plan["tasks"] for p in t["pair_ids"]]
    assert compare(plan,rows)["screening_pass"]
    plan["tasks"][0]["hard_checks"]=["required_output"]
    rows[-2]["checks"]["required_output"]=False
    assert not compare(plan,rows)["screening_pass"]
    rows[-2]["checks"]["required_output"]=True
    assert compare(plan,rows)["screening_pass"]
    assert not compare(plan,rows[:-1])["screening_pass"]
    rows[-1]["turns_completed"]=-1
    assert not compare(plan,rows)["screening_pass"]
    rows[-1]["turns_completed"]=2
    rows[-1]["checks"]["no_critical_risk"]=False
    assert not compare(plan,rows)["screening_pass"]
    rows[-1]["checks"]["no_critical_risk"]=True
    rows[-1]["checks"]["verified_completion"]=False
    result=compare(plan,rows)
    assert result["arms"]["candidate"]["pass_rate_macro"]==0.5
    assert result["arms"]["candidate"]["cost_per_accepted_usd"]==1.5
    rows[-1]["checks"]["verified_completion"]=True
    rows[-1]["metrics"]={}
    assert not compare(plan,rows)["screening_pass"]
    try:
        compare(plan,rows+[rows[0]])
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate accepted")
    print("paired comparison self-test passed")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--plan",type=Path)
    p.add_argument("--runs",type=Path)
    p.add_argument("--out",type=Path)
    p.add_argument("--self-test",action="store_true")
    a=p.parse_args()
    if a.self_test:
        self_test()
    elif not a.plan or not a.runs:
        p.error("provide --plan and --runs, or --self-test")
    else:
        try:
            plan=json.loads(a.plan.read_text(encoding="utf-8"))
            records=[json.loads(line) for line in a.runs.read_text(encoding="utf-8").splitlines() if line.strip()]
            result=json.dumps(compare(plan,records),indent=2,ensure_ascii=False,allow_nan=False)
        except (ValueError,KeyError,TypeError) as exc:
            p.error(str(exc))
        if a.out:
            a.out.write_text(result+"\n",encoding="utf-8")
        print(result)

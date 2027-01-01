"""Isolate four reader tasks and a separately committed prediction test."""
import argparse
import random
from pathlib import Path
from theory import review
from synthesis import require, strings, write, read, sha, number, unique

PROMPTS = {
    "theory": "Infer a common rule, its scope, evidence, a rival and a falsifier. Explain the joint gain.",
    "order": "Give a proof order of all aliases and justify necessary dependencies. Allow parallel branches.",
    "missing": "What missing observation would separate two explanations? Specify a test and both outcomes.",
    "rival": "Construct a distinct mechanism explaining the observations. Name a prediction that separates it."
}


def freeze(plan_path, out):
    plan = read(plan_path)
    portfolio = plan_path.parent/"portfolio.json"
    theory = plan_path.parent/"theory.json"
    require(sha(portfolio)==plan["portfolio_sha256"] and sha(theory)==plan["theory_sha256"],
            "changed portfolio or theory")
    from synthesis import load
    book, _, _, findings = load(portfolio)
    require(read(theory)["input_sha256"]==sha(portfolio) and book["synthetic"]==plan["synthetic"],
            "wrong theory source or synthetic flag")
    audit = review(portfolio, theory)
    strings(plan, "claim rival assumptions joint_gain falsifier omitted holdout_sha256")
    require(plan["claim"].strip() != plan["rival"].strip(), "duplicate rival")
    require(type(plan["synthetic"]) is bool and type(plan["seed"]) is int, "flags")
    cards = unique(plan["cards"])
    require(set(cards)==set(findings), "include every finding or rebuild the scoped portfolio")
    require(len(cards)>=3 and plan["omitted"] in cards, "missing task")
    for c in cards.values():
        strings(c, "text")
        require(all(plan[k].casefold() not in c["text"].casefold() for k in ("claim","rival")),
                "verbatim answer leak")
    require(len({c["text"].strip() for c in cards.values()}) == len(cards), "duplicate card")
    deps = plan["dependencies"]
    require(deps and all(len(e)==2 and set(e)<=cards.keys() and e[0]!=e[1] for e in deps), "dependencies")
    todo = set(cards)
    while todo:
        ready = {v for v in todo if not any(b == v and a in todo for a,b in deps)}
        require(ready, "proof cycle")
        todo -= ready
    forecasts = unique(plan["forecasts"])
    for f in forecasts.values():
        number(f["theory"])
        number(f["rival"])
    require(any(f["theory"]!=f["rival"] for f in forecasts.values()), "no discriminating prediction")
    require(number(plan["margin"])>=0 and len(plan["holdout_sha256"])==64, "margin or digest")
    strings(plan, "unit split")
    out.mkdir(parents=True, exist_ok=False)
    rng = random.Random(plan["seed"])
    mapping = {}
    for task, prompt in PROMPTS.items():
        ids = sorted(cards)
        if task=="missing":
            ids.remove(plan["omitted"])
        rng.shuffle(ids)
        aliases = {f"C{i+1}": k for i,k in enumerate(ids)}
        packet = dict(task=prompt, synthetic=plan["synthetic"],
                      cards={a:cards[k]["text"] for a,k in aliases.items()})
        file = out/(task+".json")
        write(file, packet)
        mapping[task] = dict(aliases=aliases, digest=sha(file))
    write(out/"private.json", dict(plan=plan, mapping=mapping, evidence_review=audit, plan_sha256=sha(plan_path),
                                  code=sha(Path(__file__)), common=sha(Path(__file__).with_name("synthesis.py"))))
    print(sha(out/"private.json"))


def judge(run, lock, responses, holdout, out):
    path = run/"private.json"
    require(sha(path) == lock, "wrong commitment")
    record = read(path)
    require(record["code"] == sha(Path(__file__)) and
            record["common"] == sha(Path(__file__).with_name("synthesis.py")), "code changed")
    plan = record["plan"]
    sessions, reports, issues, texts = set(), {}, [], set()
    for task in PROMPTS:
        meta = record["mapping"][task]
        require(sha(run/(task+".json")) == meta["digest"], "packet changed")
        reports[task] = []
        for seat in (1,2):
            response = responses/f"{task}-{seat}.json"
            r = read(response)
            strings(r, "session reasoning alternative prediction limits")
            sid = r["session"].strip().casefold()
            require(sid not in sessions and r["digest"]==meta["digest"], "reused session or wrong packet")
            sessions.add(sid)
            reasoning = " ".join(r["reasoning"].casefold().split())
            require(reasoning not in texts, "duplicate reading")
            texts.add(reasoning)
            if r.get("isolated") is not True or r.get("leakage") is not False:
                issues.append([task,seat,"contaminated"])
            aliases = meta["aliases"]
            require(isinstance(r["evidence"],list) and r["evidence"] and
                    set(r["evidence"])<=aliases.keys(), "evidence aliases")
            if task=="order":
                require(sorted(r["order"])==sorted(aliases), "incomplete order")
                order = [aliases[k] for k in r["order"]]
                for a,b in plan["dependencies"]:
                    if order.index(a)>order.index(b):
                        issues.append([task,seat,"dependency disagreement",a,b])
            reports[task].append(dict(response=r, sha256=sha(response),
                                      evidence=[aliases[a] for a in r["evidence"]]))
    require(sha(holdout)==plan["holdout_sha256"], "holdout changed")
    actual = read(holdout)
    require(actual["split"] == plan["split"] and actual["unit"] == plan["unit"], "holdout scope")
    obs, forecasts = unique(actual["observations"]), unique(plan["forecasts"])
    require(obs.keys()==forecasts.keys(), "missing or extra holdout cases")
    losses = {k:{model:abs(number(obs[k]["value"])-f[model]) for model in ("theory","rival")}
              for k,f in forecasts.items()}
    mae = {m:sum(row[m] for row in losses.values())/len(losses) for m in ("theory","rival")}
    if mae["rival"]-mae["theory"]<=plan["margin"]:
        issues.append(["prediction","advantage does not exceed locked margin"])
    if record["evidence_review"]["issues"]:
        issues.append(["evidence","prior review unresolved"])
    if plan["synthetic"]:
        issues.append(["synthetic","exercise only"])
    write(out, dict(lock=lock, issues=issues, evidence_review=record["evidence_review"], status="hold" if issues else "semantic_review_required",
                    readers=reports, absolute_errors=losses, mae=mae, unit=plan["unit"]))
    return int(bool(issues))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for task, keys in (("freeze","plan out"),("judge","run lock responses holdout out")):
        child = sub.add_parser(task)
        for key in keys.split():
            child.add_argument(key, type=str if key=="lock" else Path)
    args = parser.parse_args()
    if args.action=="freeze":
        freeze(args.plan,args.out)
    else:
        raise SystemExit(judge(args.run,args.lock,args.responses,args.holdout,args.out))

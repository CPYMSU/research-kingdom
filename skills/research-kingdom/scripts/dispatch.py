#!/usr/bin/env python3
"""Research Kingdom central dispatcher. Only the coordinator sees this output."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys
import time

import dispatch_core as core
import dispatch_routes as routes
import personnel


def status(s, timeout=1800):
    core.nonnegative(timeout)
    now = time.time()
    cap = core.capacity(s)
    used = core.occupied(s)
    active = {}
    submitted, waiting, blocked = [], [], []
    for key in s["stage"]:
        t = s["tasks"][key]
        if t["status"] in core.LIVE:
            active[key] = dict(status=t["status"], ticket=t["ticket"], run=t.get("run"),
                               reconcile=now - t["since"] >= timeout)
        if t["status"] == "SUBMITTED":
            submitted.append(dict(task=key, ticket=t["ticket"], reply=t["reply"]))
        if core.ready(s, t):
            waiting.append(key)
        if t["status"] == "BLOCKED":
            blocked.append(key)
    advance = core.verified(s, s["stage"]) and s["phase"] != "COMPLETE"
    backoff = max(0, s.get("retry_after", 0) - now)
    nxt = ("check" if s["phase"] == "COMPLETE" else "advance" if advance else "verify" if submitted
           else "reconcile" if any(row["reconcile"] for row in active.values())
           else "wait" if backoff else "capacity" if not cap else "claim" if waiting and
           (used < cap or any(s["tasks"][k]["back"] in s["held"] for k in waiting))
           else "wait" if active else "retry" if blocked else "reconcile")
    return dict(route=s["route"], phase=s["phase"], next=nxt, hint=s["hint"], source=s["source"],
                budget=s["budget"], slots=cap, occupied=used, free=max(0, cap-used), peak=s["peak"],
                held={k: s["tasks"][k].get("run") for k in s["held"]}, retry_in_seconds=backoff,
                active=active, submitted=submitted, eligible=waiting, blocked=blocked,
                counts=dict(Counter(t["status"] for t in s["tasks"].values())),
                planned_so_far=len(s["tasks"]), reports=s["reports"])


def reason(s, role):
    if role == "H01":
        return "Pinned historical reviews only"
    if s["phase"] != "COMPLETE":
        return "Not yet assigned. Later phases may expand this plan."
    if role in ("T10", "T11"):
        return "Separate writing or journal assignment requires its own scope"
    if role == "Q20":
        return "Examiner for a separate theory calibration"
    if role.startswith("Q"):
        return "No applicable candidate test or discovery round in this scope"
    if s.get("decision") == "REJECT":
        return "Desk rejection closes institute scoring"
    if role in ("A08", "A09", "A10", "T09"):
        return "Optional comprehension, publication, discipline or author-brief work outside selected scope"
    return "Outside the selected " + s["route"] + " assignment"


def audit(s):
    roles = {}
    for role, row in core.ROLES.items():
        tasks = [k for k, t in s["tasks"].items() if t["role"] == role]
        done = sum(s["tasks"][key]["status"] == "VERIFIED" for key in tasks)
        state = ("VERIFIED" if done == len(tasks) else "OUTSTANDING") if tasks else (
            "HISTORICAL" if role == "H01" else "NOT_APPLICABLE" if s["phase"] == "COMPLETE" else "UNASSIGNED")
        roles[role] = dict(agent=row["agent_id"], question=row["signature_question"], deliverable=row["deliverable"],
                           status=state, verified=done, tasks=tasks, reason="" if tasks else reason(s, role))
    return dict(**status(s), policy=s["policy"], release_sha256=s["rules"], coverage=routes.gate(s),
                decision=s.get("decision"), roles=roles, tasks=s["tasks"], events=s["events"], files=s["pins"])


def options():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="action", required=True)
    def command(action, help_text):
        opt = cmds.add_parser(action, help=help_text)
        opt.add_argument("db", type=Path)
        return opt
    cmds.add_parser("roster", help="List current duty contracts and the historical exception")
    init = command("init", "Create a private checkpoint once")
    init.add_argument("--source", required=True, type=Path)
    init.add_argument("--route", choices=("full", "opportunity", "frontier", "reverse", "scoped", "quality", "committee", "tasks"),
                      default="full")
    init.add_argument("--record", type=Path)
    init.add_argument("--profile")
    init.add_argument("--readers", type=int, default=0)
    init.add_argument("--attempts", type=int, default=3)
    init.add_argument("--extra", choices=("A08", "A09", "A10", "T09"), action="append", default=[])
    for c in (init, command("capacity", "Recompute from all current limits and external use")):
        c.add_argument("--host", choices=("auto", "codex", "claude-code", "generic"), default="auto")
        c.add_argument("--slots", type=int, help="Maximum child sessions, excluding the coordinator")
        c.add_argument("--total-slots", type=int, help="Total including the coordinator")
        c.add_argument("--busy", type=int, default=0, help="Unrelated occupied child slots")
        c.add_argument("--codex-config", type=Path, help="Explicit trusted TOML. Only agent limits are retained")
    for c in ("status", "resume"):
        command(c, "Inspect a checkpoint without relaunching workers").add_argument("--timeout", type=int, default=1800)
    claim = command("claim", "Reserve ready work atomically")
    claim.add_argument("--max", type=int)
    claim.add_argument("--available", type=int, help="Currently free native lanes, excluding retained sessions")
    for name in ("start", "submit", "verify", "fail", "throttle"):
        c = command(name, "Acknowledge " + name + " for an exact attempt")
        c.add_argument("ticket")
        if name == "start":
            c.add_argument("run")
        if name == "submit":
            c.add_argument("reply", type=Path)
            c.add_argument("--receipt", type=Path)
            c.add_argument("--stopped", action="store_true")
        if name == "verify":
            for arg in ("reviewer", "locator", "finding", "effect", "disposition", "excerpt"):
                c.add_argument("--" + arg, required=True)
        if name in ("fail", "throttle"):
            c.add_argument("--reason", required=True)
            c.add_argument("--stopped", action="store_true", required=True)
    for name in ("park", "lost", "retry"):
        c = command(name, "Reconcile " + name + " with native evidence")
        c.add_argument("task")
        c.add_argument("--reason", required=True)
    command("advance", "Close the verified phase and expand dependencies").add_argument("--record", type=Path)
    command("audit", "Show all roles, original evidence, decisions, exceptions and transitions")
    command("check", "Exit 1 for outstanding work, 2 for invalid evidence")
    return p


def execute(a, s):
    name = a.action
    if name in ("init", "capacity"):
        budget = core.budget(a.host, a.slots, a.total_slots, a.busy, a.codex_config)
        if name == "init":
            routes.plan(s, a.route, a.source, budget, record=a.record, profile=a.profile, readers=a.readers,
                        attempts=a.attempts, extra=a.extra)
        else:
            core.resize(s, budget)
    elif name == "claim":
        jobs = core.claim(s, a.max, a.available)
        return dict(jobs=jobs, occupied=core.occupied(s), slots=core.capacity(s)), 0
    elif name == "start":
        core.start(s, a.ticket, a.run)
    elif name == "submit":
        routes.receive(s, a.ticket, a.reply, a.receipt, stopped=a.stopped)
    elif name == "verify":
        core.verify(s, a.ticket, a.reviewer, a.locator, a.finding, a.effect, a.disposition, a.excerpt)
    elif name in ("fail", "throttle"):
        core.fail(s, a.ticket, a.reason, stopped=a.stopped, throttle=name == "throttle")
    elif name in ("park", "lost", "retry"):
        core.reconcile(s, a.task, name, a.reason)
    elif name == "advance":
        routes.advance(s, a.record)
    elif name == "audit":
        return audit(s), 0
    elif name == "check":
        ok = routes.gate(s)
        return dict(**status(s), coverage="VERIFIED" if ok else "INCOMPLETE",
                    scope="task execution only, no scientific clearance"), int(not ok)
    return status(s, getattr(a, "timeout", 1800)), 0


def main(argv=None):
    a = options().parse_args(argv)
    try:
        if a.action == "roster":
            result = {k: personnel.identity_card(r["agent_id"], historical=True) for k, r in core.ROLES.items()}
            code = 0
        else:
            with core.ledger(a.db, create=a.action == "init") as s:
                result, code = execute(a, s)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return code
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error, RuntimeError) as exc:
        print("BLOCKED", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

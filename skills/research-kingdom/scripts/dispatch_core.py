"""Host-side scheduling. One SQLite transaction per reservation or acknowledgement."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import time
from contextlib import contextmanager
from functools import lru_cache

import agent_review as agents
import discovery_records as dr
import personnel

POLICY = "RK-DISPATCH/1"
ROOT = Path(__file__).resolve().parents[1]
ROLES = {r["id"]: r for r in personnel.registry()["roles"] if r["repo"] == personnel.REPOSITORY}
STAFF = {r["agent_id"]: k for k, r in ROLES.items() if r["status"] != "historical"}
LIVE = ("CLAIMED", "RUNNING")
WAIT = ("PENDING", "RETRY")
need = dr.require


@lru_cache(maxsize=1)
def policy_hash():
    files = [ROOT / ("SKILL.md" if (ROOT / "SKILL.md").exists() else "ENTRY.md"), personnel.REGISTRY]
    for pattern in ("scripts/*.py", "agents/research_*.toml", "references/*.md", "references/*.json"):
        files.extend(sorted(p for p in ROOT.glob(pattern) if not p.name.startswith("test_")))
    return dr.stamp([(str(p.relative_to(ROOT)), agents.digest(p)) for p in files])


def nonnegative(n):
    need(type(n) is int and n >= 0, "Expected a nonnegative integer budget")
    return n


def budget(host="auto", slots=None, total=None, busy=0, config=None, env=None):
    """Slots exclude this coordinator. Count only *outside* workers in busy."""
    env = os.environ if env is None else env
    claude = env.get("CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS")
    if host == "auto":
        host = ("claude-code" if claude or env.get("CLAUDECODE") else
                "codex" if config or env.get("CODEX_THREAD_ID") else "generic")
    limits = {}
    if slots is not None:
        limits["children"] = nonnegative(slots)
    if total is not None:
        limits["including_coordinator"] = max(0, nonnegative(total) - 1)
    if host == "claude-code" and claude is not None:
        need(claude.isdecimal() and int(claude) > 0, "Check CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS")
        limits["claude"] = int(claude)
    if config:
        need(host == "codex", "A Codex config needs the Codex host")
        try:
            import tomllib
        except ImportError as exc:
            raise ValueError("Use Python 3.11+ for TOML or pass the actual --slots") from exc
        with Path(config).open("rb") as f:
            section = tomllib.load(f).get("agents", {})
        for key in ("max_concurrent_threads_per_session", "max_threads"):
            if key in section:
                limits[key] = nonnegative(section[key])
    if not limits:
        limits["unreported_probe"] = 1
    return dict(host=host, limits=limits, busy=nonnegative(busy), ceiling=max(0, min(limits.values()) - busy),
                requested=dict(slots=slots, total=total, config=str(Path(config).resolve()) if config else None))


def capacity(s):
    b = s["budget"]
    return min(b["ceiling"], s.get("observed", b["ceiling"]))


def resize(s, new):
    need(s["budget"]["host"] == new["host"], "Do not switch native hosts mid-review")
    s["budget"] = new
    s.pop("observed", None)
    s.pop("retry_after", None)
    log(s, "CAPACITY", **new)


def log(s, action, **detail):
    s["events"].append(dict(at=time.time(), action=action, **detail))


def pin(s, file):
    path = Path(file).resolve(strict=True)
    need(path.is_file() and path.stat().st_size, "Retain a nonempty file")
    key, value = str(path), agents.digest(path)
    need(s["pins"].setdefault(key, value) == value, "Changed input " + key)
    return key


def validate(s):
    need(s.get("policy") == POLICY and s["rules"] == policy_hash(), "Restore the pinned release or start a new review")
    for name, sha in s["pins"].items():
        need(agents.digest(Path(name)) == sha, "Changed evidence. Restore or start a new review: " + name)


@contextmanager
def ledger(path, *, create=False):
    """Serialize even competing host processes. An interrupted edit rolls back."""
    path = Path(path).absolute()
    if create:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    need(path.is_file(), "No checkpoint. Use init once.")
    db = sqlite3.connect(str(path), timeout=30, isolation_level=None)
    try:
        db.execute("BEGIN IMMEDIATE")
        if create:
            db.execute("CREATE TABLE checkpoint (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT, digest TEXT)")
            s = dict(policy=POLICY, rules=policy_hash(), tasks={}, pins={}, events=[], runs=[], hashes=[],
                     sessions=[], reports=[], phase="INIT", stage=[], held={}, peak=0)
        else:
            data, expected = db.execute("SELECT data, digest FROM checkpoint WHERE id=1").fetchone()
            need(hashlib.sha256(data.encode()).hexdigest() == expected, "Corrupt checkpoint")
            s = json.loads(data)
            validate(s)
        yield s
        encoded = json.dumps(s, ensure_ascii=False, allow_nan=False)
        if create or encoded != data:
            db.execute("INSERT OR REPLACE INTO checkpoint VALUES(1,?,?)",
                       (encoded, hashlib.sha256(encoded.encode()).hexdigest()))
        db.commit()
    except BaseException:
        db.rollback()
        if create:
            db.close()
            path.unlink(missing_ok=True)
        raise
    finally:
        db.close()


def phase(s, name, hint):
    s.update(phase=name, stage=[], hint=hint)
    log(s, "PHASE", phase=name)


def add(s, key, role, kind, after=(), *, group="", back="", **extra):
    # Append-only topological order prevents cycles and phantom dependencies.
    need(role in ROLES and ROLES[role]["agent_id"] in STAFF, "Unknown or historical role")
    need(key not in s["tasks"] and all(k in s["tasks"] for k in after), "Duplicate task or missing dependency")
    if back:
        first = s["tasks"][back]
        need(back in after and first["kind"] == "first" and first["role"] == role, "Invalid return session")
    s["tasks"][key] = dict(role=role, kind=kind, after=list(after), group=group, back=back,
                           status="PENDING", failures=0, **extra)
    s["stage"].append(key)


def occupied(s):
    # A retained native lead and its continuation occupy the same slot.
    return len(set(s["held"]) | {t["back"] or key for key, t in s["tasks"].items() if t["status"] in LIVE})


def verified(s, keys):
    return all(s["tasks"][k]["status"] == "VERIFIED" for k in keys)


def ready(s, task):
    return task["status"] in WAIT and verified(s, task["after"])


def claim(s, maximum=None, available=None):
    """Prefer continuations, then work that releases a held lead. Never reserve all lanes for leads."""
    jobs = []
    previous = s["budget"]
    if previous["host"] in ("codex", "claude-code"):
        latest = budget(previous["host"], busy=previous["busy"], **previous["requested"])
        if latest != previous:
            # A missing host hint cannot silently raise the previous bound.
            if any(k not in latest["limits"] for k in previous["limits"] if k != "unreported_probe"):
                latest["limits"]["last_confirmed"] = previous["ceiling"] + latest["busy"]
                latest["ceiling"] = min(previous["ceiling"], latest["ceiling"])
            s["budget"] = latest
            log(s, "REFRESH", **latest)
    if available is not None:
        available = nonnegative(available)
    if time.time() < s.get("retry_after", 0):
        return jobs
    cap = capacity(s)
    bound = cap if maximum is None else min(cap, nonnegative(maximum))
    ceiling = cap if available is None else min(cap, occupied(s) + available)
    while len(jobs) < bound:
        spare = ceiling - occupied(s)
        active_groups = {s["tasks"][k]["group"] for k in s["held"]}
        choices = []
        for key in s["stage"]:
            t = s["tasks"][key]
            if not ready(s, t):
                continue
            if not (t["back"] in s["held"] and cap > 0) and spare < 1:
                continue
            if t["kind"] == "first" and spare < 2:
                # With only one lane, embargo peer returns until the manuscript-only reading is sealed.
                pending = any(p["group"] == t["group"] and p["kind"] not in ("first", "return")
                              and p["status"] != "VERIFIED" for k in s["stage"] for p in [s["tasks"][k]])
                if pending:
                    continue
            choices.append((0 if t["back"] else 1 if t["group"] in active_groups else 2, key))
        if not choices:
            break
        _, key = min(choices, key=lambda pair: pair[0])
        t = s["tasks"][key]
        t.update(status="CLAIMED", ticket=secrets.token_hex(16), since=time.time())
        if t["kind"] == "first":
            s["held"][key] = True
        if t["back"]:
            s["held"][t["back"]] = True
        job = dict(task=key, ticket=t["ticket"], role=t["role"], agent=ROLES[t["role"]]["agent_id"],
                   kind=t["kind"], resume_run=s["tasks"][t["back"]]["run"] if t["back"] else None)
        for name in ("packet", "reply_to", "brief"):
            if name in t:
                job[name] = t[name]
        jobs.append(job)
        s["peak"] = max(s["peak"], occupied(s))
        log(s, "CLAIMED", **job)
    return jobs


def current(s, ticket, statuses):
    for key, task in s["tasks"].items():
        if task.get("ticket") == ticket and task["status"] in statuses:
            return key, task
    raise ValueError("Stale ticket or wrong transition. Inspect resume.")


def start(s, ticket, run):
    key, t = current(s, ticket, ("CLAIMED",))
    need(dr.clean(run) and run == run.strip(), "Record a real native host run ID")
    if t["back"]:
        need(run == s["tasks"][t["back"]]["run"], "Resume the same native lead")
    else:
        need(run.casefold() not in s["runs"], "Reused run, including failed attempts")
        s["runs"].append(run.casefold())
    t.update(status="RUNNING", run=run, since=time.time())
    log(s, "RUNNING", task=key, ticket=ticket, run=run)


def submit(s, ticket, reply, receipt, *, stopped):
    """The host explicitly confirms release for a finished worker. First readers remain reserved."""
    key, t = current(s, ticket, ("RUNNING",))
    need(stopped or t["kind"] == "first", "Confirm that the worker no longer occupies a lane")
    reply = pin(s, reply)
    sha = s["pins"][reply]
    need(sha not in s["hashes"] and sha != s["pins"][s["source"]], "Copied reply or source")
    s["hashes"].append(sha)
    if t["back"]:
        s["held"].pop(t["back"], None)
    t.update(status="SUBMITTED", reply=reply, sha256=sha, receipt=receipt)
    log(s, "SUBMITTED", task=key, run=t["run"], reply=reply, sha256=sha, receipt=receipt)


def verify(s, ticket, reviewer, locator, finding, effect, disposition, excerpt):
    key, t = current(s, ticket, ("SUBMITTED",))
    note = dict(reviewer=reviewer, locator=locator, finding=finding, effect=effect, disposition=disposition)
    note["excerpt"] = excerpt
    dr.fields(note, "reviewer locator finding effect excerpt")
    original = Path(t["reply"]).read_text(encoding="utf-8-sig")
    need(excerpt in original, "Locate a verbatim excerpt of the original reply")
    need(reviewer.strip().casefold() != t["run"].casefold(), "No self verification")
    need(disposition in ("adopt", "confirm", "dissent", "decline", "open"), "Record effect on the decision")
    signature = (finding.strip().casefold(), effect.strip().casefold())
    for p in s["tasks"].values():
        old = p.get("verification")
        if old:
            need(signature != (old["finding"].strip().casefold(), old["effect"].strip().casefold()),
                 "Copied duty note. Locate each independent contribution, including agreement.")
    t.update(status="VERIFIED", verification=note)
    log(s, "VERIFIED", task=key, run=t["run"], **note)
    if "observed" in s and time.time() >= s.get("retry_after", 0):
        s["successes"] = s.get("successes", 0) + 1
        if s["successes"] >= max(2, s["observed"]):
            s["observed"] = min(s["observed"] + 1, s["budget"]["ceiling"])
            s["successes"] = 0
            log(s, "PROBE", slots=capacity(s))


def reset(t, status):
    for field in ("ticket", "since", "run", "reply", "receipt", "sha256", "verification"):
        t.pop(field, None)
    t["status"] = status


def fail(s, ticket, reason, *, stopped, throttle=False):
    key, t = current(s, ticket, (*LIVE, "SUBMITTED"))
    need(stopped and dr.clean(reason), "Reconcile the host and confirm closure before retry")
    if throttle:
        need(t["status"] == "CLAIMED", "Backpressure is only for refused reservations")
        # Return all *unlaunched* reservations before resizing. Other tickets remain valid.
        n = occupied(s) - (0 if t["back"] else 1)
        s["observed"] = max(1, min(n, capacity(s) - 1)) if capacity(s) else 0
        s["retry_after"] = time.time() + 5
        s["successes"] = 0
    else:
        t["failures"] += 1
    state = "BLOCKED" if t["failures"] >= s["attempts"] else "RETRY"
    log(s, "THROTTLED" if throttle else state, task=key, ticket=ticket, reason=reason, run=t.get("run"))
    if t["kind"] == "first":
        s["held"].pop(key, None)
    if t["back"] and not throttle:
        # A failed second turn may already have seen the handoff. Rebuild its blind first turn.
        s["held"].pop(t["back"], None)
        reset(s["tasks"][t["back"]], "PENDING")
        log(s, "INVALIDATED", task=t["back"], reason=reason)
    if t["status"] == "SUBMITTED" and "reply_to" in t:
        # Native form paths are fixed. Archive a refused form before permitting its replacement.
        path = Path(t["reply"])
        archived = path.parent.parent / ("refused-" + ticket + ".json") if "packet" in t else path.parent / ("refused-" + ticket + ".json")
        if not archived.exists():
            dr.save(archived, {"ticket": ticket, "original": path.read_text(encoding="utf-8")})
        need(dr.read(archived)["original"] == path.read_text(encoding="utf-8"), "Refused evidence mismatch")
        log(s, "ARCHIVED", task=key, retained=pin(s, archived))
        del s["pins"][str(path)]
    reset(t, state)


def reconcile(s, key, action, reason):
    need(dr.clean(reason) and key in s["stage"], "Record the host evidence and current task")
    t = s["tasks"][key]
    if action == "retry":
        need(t["status"] == "BLOCKED", "Only blocked tasks need a manual retry")
        t.update(status="RETRY", failures=0)
    else:
        need(t["kind"] == "first" and t["status"] == "VERIFIED", "Select a retained first turn")
        other, = [p for p in s["tasks"].values() if p["back"] == key]
        need(other["status"] in (*WAIT, "BLOCKED"), "Reconcile the active continuation by ticket")
        if action == "lost":
            t["failures"] += 1
            reset(t, "BLOCKED" if t["failures"] >= s["attempts"] else "RETRY")
        else:
            need(action == "park" and key in s["held"], "Only park a confirmed resumable session")
        s["held"].pop(key, None)
    log(s, action.upper(), task=key, reason=reason)

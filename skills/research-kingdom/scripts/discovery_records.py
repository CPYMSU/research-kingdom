"""Shared custody of anonymous assignments. Only the coordinator can read the project."""
import hashlib
import json
import re
import secrets
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def clean(text):
    return (isinstance(text, str) and bool(text.strip()) and text.strip().lower()
            not in {"tbd", "todo", "?", "-", "...", "n/a", "unknown", "pending", "待補"})


def fields(row, names):
    require(isinstance(row, dict), "Expected an object")
    for name in names.split():
        require(clean(row.get(name)), "Supply substantive " + name)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def stamp(data):
    return digest(json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False).encode())


def unique(items):
    obj = dict(items)
    require(len(items) == len(obj), "Duplicate JSON key")
    return obj


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def save(path, data):
    with path.open("xb") as stream:
        stream.write(encoded(data))


def freeze(root, name, data):
    """Keep an independent copy of the returned digest in the host run log."""
    save(root / (name + ".json"), data)
    key = digest(encoded(data))
    (root / (name + ".sha256")).write_text(key + "\n", encoding="ascii")
    return key


def locked(root, name):
    path = root / (name + ".json")
    require(digest(path.read_bytes()) == (root / (name + ".sha256")).read_text().strip(),
            name + " changed after sealing")
    return read(path)


def dispatch(root, jobs, private):
    """Only one file in packets/ may leave the host per session. Hide order and filenames."""
    secrets.SystemRandom().shuffle(jobs)
    packets = root / "packets"
    packets.mkdir()
    (root / "inbox").mkdir()
    index = {}
    for job, payload, keys in jobs:
        token = secrets.token_hex(12)
        card = {"id": token, **payload, "return_fields": keys.split()}
        save(packets / (token + ".json"), card)
        sha = digest(encoded(card))
        index[token] = {"job": job, "packet_sha256": sha}
        # This empty receipt travels with its card. The host retains the original reply.
        save(root / "inbox" / (token + ".json"), {
            "id": token, "packet_sha256": sha, "run": "", "session_ref": "",
            "isolated": False, "recognized": False, "answer": dict.fromkeys(keys.split(), "")})
    return freeze(root, "manifest", {"private": private, "index": index})


def register(row, used):
    fields(row, "run session_ref")
    require(row.get("isolated") is True, "Unverified isolation")
    for key in ("run", "session_ref"):
        text = row[key].strip().casefold()
        require(text not in used[key], "Reused " + key)
        used[key].add(text)


def sessions():
    return {"run": set(), "session_ref": set()}


def inspect(root, used):
    manifest = locked(root, "manifest")
    expected = {token + ".json" for token in manifest["index"]}
    for sub in ("packets", "inbox"):
        require({p.name for p in (root / sub).glob("*.json")} == expected,
                "Missing or extra " + sub + " files")
    rows, originals = {}, set()
    for token, info in manifest["index"].items():
        require(re.fullmatch("[0-9a-f]{24}", token), "Invalid packet")
        path = root / "packets" / (token + ".json")
        card = read(path)
        path2 = root / "inbox" / path.name
        row = read(path2)
        require(token == row["id"] == card["id"] and
                row["packet_sha256"] == digest(path.read_bytes()) == info["packet_sha256"],
                "Wrong card or packet changed")
        register(row, used)
        require(type(row.get("recognized")) is bool, "Declare prior recognition")
        answer = row["answer"]
        require(isinstance(answer, dict), "Expected a structured answer")
        expected_fields = card["return_fields"]
        if "decline_fields" in card and answer.get("status") == "NO_OPENING":
            expected_fields = card["decline_fields"]
        fields(answer, " ".join(expected_fields))
        require(set(answer) == set(expected_fields), "Wrong reply schema")
        signature = stamp({k: v.casefold().strip() for k, v in answer.items()})
        require(signature not in originals, "Duplicate answer")
        originals.add(signature)
        rows[token] = {"reply": row, "file_sha256": digest(path2.read_bytes())}
    return {"manifest": stamp(manifest), "responses": rows}


def collect(root, used):
    return freeze(root, "sealed", inspect(root, used))


def verify(root, used):
    retained = locked(root, "sealed")
    require(retained == inspect(root, used), "Reply or assignment changed after lock")
    return retained

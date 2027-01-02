"""Prepare separate ERES packets. Give each reader only its own packet, never the private folder."""
import argparse
import hashlib
import json
from pathlib import Path
import secrets

from economic_expression import POLICY, TESTS, filled, norm, require

PROMPTS = {
    "case": "State the rule, its mechanism and a boundary. Mark any premise you supplied.",
    "order": "Return the label sequence, which inference needs which predecessor, and valid alternatives.",
    "compression": "Compare A and B. Locate any lost fact, warrant, scope, uncertainty or judgment in either.",
    "transfer": "Decide the case, name a rival explanation and say what observation would reverse your choice.",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def prepare(spec, root, source):
    """The editor supplies anonymised material. Randomise order and A/B, keep keys outside packets."""
    root.mkdir(parents=True, exist_ok=False)
    lock = {"policy": POLICY, "source": digest(source), "tests": {}}
    for name in TESTS:
        item = spec[name]
        filled(item, "key", "location")
        require(item.get("masked") is True, "review all identifying clues before packet creation")
        secret = lock["tests"][name] = {k: item[k] for k in ("key", "location")}
        if name == "order":
            blocks = item["blocks"]
            require(isinstance(blocks, list) and len(blocks) >= 3 and
                    all(isinstance(v, str) and v.strip() for v in blocks) and
                    len(set(map(norm, blocks))) == len(blocks), "supply three or more distinct paragraphs")
            order = list(range(len(blocks)))
            while order == list(range(len(blocks))):
                secrets.SystemRandom().shuffle(order)
            body = {str(i+1): blocks[j] for i, j in enumerate(order)}
            secret["original"] = [str(order.index(i)+1) for i in range(len(blocks))]
        elif name == "compression":
            filled(item, "original", "short")
            require(len(item["short"]) < len(item["original"]), "compression needs a shorter text")
            secret["original"] = secrets.choice(["A", "B"])
            body = {v: item["original" if v == secret["original"] else "short"] for v in "AB"}
        else:
            filled(item, "text")
            body = item["text"]
            if name == "transfer":
                filled(item, "lesson")
                secret["lesson"] = item["lesson"]
        packet = {"id": secrets.token_hex(12), "test": name, "prompt": PROMPTS[name], "material": body}
        path = root / (name + ".json")
        write(path, packet)
        secret.update(packet=digest(path), id=packet["id"])
    write(root / "private.json", lock)


def reveal(root, before):
    """Commit the pre-reading response before issuing the second transfer packet."""
    lock = read(root / "private.json")
    test = lock["tests"]["transfer"]
    reply = read(before)
    filled(reply, "reader", "run", "answer")
    require(reply["id"] == test["id"], "wrong transfer packet")
    packet = root / "transfer.json"
    require(digest(packet) == test["packet"], "changed transfer prompt")
    after = root / "after.json"
    write(after, {**read(packet), "reading": test["lesson"], "commitment": digest(before)})
    write(root / "commit.json", {"before": digest(before), "after": digest(after)})


def verify(root, name, row, source):
    lock = read(root / "private.json")
    require(lock["policy"] == POLICY and lock["source"] == source, "stale test source")
    test = lock["tests"][name]
    require(digest(root / (name + ".json")) == test["packet"], "changed packet")
    reply = read(root / (name + ".reply.json"))
    filled(reply, "answer", "reader", "run", "receipt")
    require(reply["id"] == test["id"] and reply["run"] == row["run"] and
            reply["reader"] == row["reader"], "reader or packet mismatch")
    require(reply["withheld"] is True and reply["independent"] is True and
            reply["recognized"] is False, "ineligible response")
    if name == "transfer":
        commit = read(root / "commit.json")
        before = root / "before.json"
        after = root / "after.json"
        require(digest(before) == commit["before"] == reply["commitment"] and
                digest(after) == commit["after"] and read(after)["commitment"] == digest(before)
                and read(before)["id"] == test["id"] and read(before)["reader"] == reply["reader"]
                and read(before)["run"] == reply["run"], "transfer commitment failed")
    return {"packet": test["packet"], "response": digest(root / (name + ".reply.json")),
            "receipt": reply["receipt"], "key_file": digest(root / "private.json")}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    make = sub.add_parser("prepare")
    make.add_argument("source", type=Path)
    make.add_argument("spec", type=Path)
    make.add_argument("root", type=Path)
    show = sub.add_parser("reveal")
    show.add_argument("root", type=Path)
    args = cli.parse_args()
    try:
        if args.action == "prepare":
            prepare(read(args.spec), args.root, args.source)
        else:
            reveal(args.root, args.root / "before.json")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        cli.exit(2, f"Invalid blind packet: {exc}\n")

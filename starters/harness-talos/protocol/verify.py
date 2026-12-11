"""Verify sanitized observations captured from the candidate Harness controller."""
import argparse
import copy
import json
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parent
SCOPES = ("private", "shared", "public", "revoked")
ROLES = ("publisher", "recipient", "outsider")
KINDS = ("template", "meta", "tool")
HEX = set("0123456789abcdef")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX


def validate(record, part):
    require(record["format"] == "harness.catalog.evidence/v1", "unknown evidence format")
    require(set(record["resources"]) == set(KINDS), "missing resource kind")
    for kind in KINDS:
        item = record["resources"][kind]
        require(digest(item["digest"]), "missing edition digest")
        if part == "access":
            for scope in SCOPES:
                for role in ROLES:
                    expected = role == "publisher" or scope == "public" or (scope == "shared" and role == "recipient")
                    observed = item["access"][scope][role]
                    require(observed == {"listed": expected, "resolved": expected}, f"{kind} {scope} {role}")
        if part == "usage":
            first, replay = item["first"], item["replay"]
            require(first == replay, f"{kind} retry changed receipt")
            require(first["schema"] == "harness.catalog.resolve/v1" and first["kind"] == kind and
                    first["digest"] == item["digest"] and first["unit"] == "resolution" and
                    type(first["quantity"]) is int and first["quantity"] == 1, "incorrect usage unit or release")
            require(digest(first["actor"]) and digest(first["publisher_key"]) and first["actor"] != first["publisher_key"],
                    "incorrect recipient attribution")
            require(UUID(first["request_id"]).int != 0 and bool(first["recorded_at"]) and
                    type(first["policy_revision"]) is int and first["policy_revision"] == 2, "missing receipt binding")
            require(item["conflicting_retry_denied"] is True and item["revoked_retry_denied"] is True,
                    "invalid retry was admitted")


def self_test():
    from uuid import uuid4
    evidence = {"format": "harness.catalog.evidence/v1", "resources": {}}
    for kind in KINDS:
        receipt = {"schema": "harness.catalog.resolve/v1", "kind": kind, "digest": "a"*64,
                   "actor": "b"*64, "publisher_key": "c"*64, "request_id": str(uuid4()),
                   "policy_revision": 2, "recorded_at": "fixture", "unit": "resolution", "quantity": 1}
        access = {}
        for scope, visible in zip(SCOPES, [(True, False, False), (True, True, False),
                                            (True, True, True), (True, False, False)]):
            access[scope] = {role: {"listed": yes, "resolved": yes} for role, yes in zip(ROLES, visible)}
        evidence["resources"][kind] = {"digest": "a"*64, "access": access, "first": receipt, "replay": receipt,
                                       "conflicting_retry_denied": True, "revoked_retry_denied": True}
    for part in ("access", "usage"):
        validate(evidence, part)
        broken = copy.deepcopy(evidence)
        if part == "access":
            broken["resources"]["template"]["access"]["private"]["outsider"]["listed"] = True
        else:
            broken["resources"]["tool"]["conflicting_retry_denied"] = False
        try:
            validate(broken, part)
        except ValueError:
            continue
        raise AssertionError(f"{part} accepted inconsistent evidence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["access", "usage", "self-test"])
    parser.add_argument("--evidence", type=Path, default=ROOT / "catalog-evidence.json")
    args = parser.parse_args()
    if args.part == "self-test":
        self_test()
    else:
        validate(json.loads(args.evidence.read_text()), args.part)
    print("Passed", args.part)

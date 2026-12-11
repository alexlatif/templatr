"""Capture catalog qualification evidence using three disposable staging accounts."""
import argparse
import json
from pathlib import Path
from urllib import error, parse, request
from uuid import uuid4

from verify import KINDS, ROLES, validate


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", required=True, help="Candidate staging controller origin")
    parser.add_argument("--sessions", required=True, type=Path, help="Private JSON file with three test session cookies and a recipient handle")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dest = parse.urlsplit(args.origin)
    if dest.scheme not in ("http", "https") or not dest.hostname or dest.username or dest.password or dest.path or dest.query or dest.fragment:
        parser.error("Supply a controller origin only")
    if dest.scheme != "https" and dest.hostname not in ("localhost", "127.0.0.1", "::1"):
        parser.error("Remote controller origins require HTTPS")
    if args.sessions.stat().st_mode & 0o077:
        parser.error("Use a private session file (0600)")
    sessions = json.loads(args.sessions.read_text())
    if not all(sessions.get(k) for k in (*ROLES, "recipient_handle")) or len({sessions[k] for k in ROLES}) != 3:
        parser.error("Supply three distinct test sessions and the recipient handle")
    opener = request.build_opener(NoRedirect)
    def call(role, query=None, body=None, refused=None):
        url = args.origin + "/api/community-library"
        if query:
            url += "?" + parse.urlencode(query)
        headers = {"Origin": args.origin, "Cookie": sessions[role]}
        payload = json.dumps(body).encode() if body is not None else None
        try:
            with opener.open(request.Request(url, data=payload, headers=headers), timeout=15) as result:
                data = json.load(result)
        except error.HTTPError as exc:
            if refused and exc.code in (400, 403, 404) and json.load(exc).get("error") == refused:
                return None
            raise RuntimeError(f"Unexpected HTTP {exc.code} for {role}") from None
        return data

    def change(release, visibility):
        policy = {"visibility": visibility}
        if visibility == "shared":
            policy["readers"] = [sessions["recipient_handle"]]
        updated = call("publisher", body={"digest": release["digest"], "expected_access_revision": release["access_revision"], "access": policy})
        release.update(updated)

    prefix = "qualification-" + uuid4().hex[:12]
    common = {"repository": "example/qualification", "commit": "a"*40}
    packages = {"template": {"kind":"template", **common, "starter":"harness-talos"},
                "meta": {"kind":"meta", **common, "path":"protocol/access.json"},
                "tool": {"kind":"tool","server":"docs-tool","endpoint":"https://tools.example.test/mcp","review_digest":"a"*64}}
    def publish(slug, pkg):
        return call("publisher", body={"slug":slug, "title":slug, "package":pkg, "access":{"visibility":"private"}})

    evidence = {"format":"harness.catalog.evidence/v1","origin":args.origin,"resources":{}}
    unavailable = "This catalog version is unavailable"
    control = publish(prefix + "-control", packages["template"])
    change(control,"shared")
    try:
        for kind in KINDS:
            slug = prefix + "-" + kind
            release = publish(slug,packages[kind])
            item = {"digest":release["digest"],"access":{}}
            query = {"digest":release["digest"],"request_id":str(uuid4())}
            try:
                for scope in ("private","shared","public","revoked"):
                    if scope != "private":
                        change(release, "private" if scope == "revoked" else scope)
                    results = {}
                    for role in ROLES:
                        rows = call(role, {"kind":kind,"q":slug})["editions"]
                        resolved = call(role, {"digest":release["digest"]}, refused=unavailable)
                        results[role] = {"listed":any(row["digest"] == release["digest"] for row in rows),
                                         "resolved":resolved is not None and resolved["edition"]["digest"] == release["digest"]}
                    item["access"][scope] = results
                    if scope == "shared":
                        item["first"] = call("recipient",query)["usage"]
                        item["replay"] = call("recipient",query)["usage"]
                        other = {**query,"digest":control["digest"]}
                        item["conflicting_retry_denied"] = call("recipient",other,refused="Request ID already belongs to a different release") is None
                    if scope == "revoked":
                        item["revoked_retry_denied"] = call("recipient",query,refused=unavailable) is None
            finally:
                if release["visibility"] != "private":
                    change(release,"private")
            evidence["resources"][kind] = item
    finally:
        change(control,"private")
    for part in ("access","usage"):
        validate(evidence,part)
    with args.output.open("x") as output:
        json.dump(evidence,output,indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()

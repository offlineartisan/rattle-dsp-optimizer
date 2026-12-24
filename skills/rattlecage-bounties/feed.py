#!/usr/bin/env python3
"""Pull bug-bounty boards into one local feed and shortlist it. Read-only.

A board is a pair of functions in BOARDS: one yields a record() for each open
engagement, the other reads everything the board says about one engagement now.
The rest is shared by all boards.
"""

import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

DATA = Path(os.environ.get("RATTLECAGE_BOUNTIES_DATA") or Path.home() / ".local/share/rattlecage-bounties")
CACHE_DAYS = 7

REPO = re.compile(r"(?:github|gitlab|bitbucket|codeberg)\.(?:com|org)/[\w.-]+", re.I)
NATIVE = re.compile(
    r"\bC\+\+|\bRust\b|\bZig\b|\bfirmware\b|\bembedded\b|\bbinary\b|\bdesktop app|\bhardware\b|\bIoT\b|\bSDK\b", re.I
)
PLAIN_C = re.compile(r"(?<![\w-])C(?![\w+#-])")  # as a tag only: "C" in prose is noise
SIGNAL = re.compile(
    r"\b(?:audio|codecs?|decoders?|encoders?|transcod\w+|media player|video player|dsp|sdr|radio|radar|lidar|sonar"
    r"|cameras?|sensors?|imaging|speech|voice|acoustic|speakers?|headphones?|microphones?|ultrasound|modem)\b", re.I
)


def target(value, type, *, tags=(), group=None, group_note=None, description=None, rewards=None):
    """One asset. `rewards` maps a severity to (lowest, highest) in dollars; either may be None."""
    rewards = {k: v for k, v in (rewards or {}).items() if v[1]}
    return {"value": value, "type": type, "tags": list(tags), "group": group, "group_note": group_note,
            "description": description, "rewards": rewards}


def record(board, id, name, url, *, paid, safe_harbor, updated_at, targets, out_of_scope=()):
    """One engagement. `targets` is None when the board publishes no scope for it."""
    clues = {}

    def note(fit, pattern, text):
        for match in pattern.finditer(text):
            clues.setdefault(fit, {}).setdefault(match[0].lower(), None)

    for t in targets or []:
        prose = " ".join(filter(None, [t["value"], t["group"], t["group_note"], t["description"]]))
        labels = " ; ".join([t["type"], *t["tags"]])
        note("source", REPO, prose)
        note("native", NATIVE, f"{labels} ; {prose}")
        note("native", PLAIN_C, labels)
        note("signal", SIGNAL, prose)
    if targets:
        note("signal", SIGNAL, name)
    return {
        "board": board, "id": id, "name": name, "url": url, "paid": paid, "safe_harbor": safe_harbor,
        "updated_at": updated_at, "targets": targets, "out_of_scope": list(out_of_scope),
        "top_reward": max((high for t in targets or [] for _, high in t["rewards"].values()), default=0),
        "fit": {fit: list(found) for fit, found in clues.items()},
    }


class McpError(Exception):
    pass


class Mcp:
    """The smallest stdio MCP client that can call a tool."""

    def __init__(self, command):
        self.proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.last = 0
        self.rpc("initialize", protocolVersion="2025-06-18", capabilities={},
                 clientInfo={"name": "feed", "version": "1"})
        self.send(method="notifications/initialized")

    def send(self, **message):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        self.proc.stdin.flush()

    def rpc(self, method, **params):
        self.last += 1
        self.send(id=self.last, method=method, params=params)
        for line in self.proc.stdout:
            message = json.loads(line)
            if message.get("id") == self.last:
                if "error" in message:
                    raise McpError(message["error"]["message"])
                return message["result"]
        raise McpError("the MCP server exited")

    def call(self, tool, **arguments):
        result = self.rpc("tools/call", name=tool, arguments=arguments)
        text = result["content"][0]["text"]
        if result.get("isError"):
            raise McpError(text)
        return json.loads(text)

    def find(self, tool, **arguments):
        """call(), or None where the board has nothing published."""
        try:
            return self.call(tool, **arguments)
        except McpError as error:
            if "404" not in str(error):
                raise


def bugcrowd_mcp():
    launcher = Path.home() / ".my-skills-sync/launchers/bugcrowd.sh"
    command = os.environ.get("BUGCROWD_MCP") or (str(launcher) if launcher.exists() else "bugcrowd-mcp --api hacker")
    return Mcp(shlex.split(command))


def bugcrowd_targets(scope):
    def dollars(cents):
        return cents and cents / 100

    return [target(
        t["value"], t["type"], tags=t.get("categories") or [], group=t.get("target_group_name"),
        group_note=t.get("target_group_description"), description=t.get("description"),
        rewards={k: (dollars(r["min_cents"]), dollars(r["max_cents"])) for k, r in (t.get("reward_range") or {}).items()},
    ) for t in scope["in_scope"]]


def bugcrowd(cache, fresh):
    mcp = bugcrowd_mcp()
    engagements = []
    while True:
        page = mcp.call("list_engagements", limit=100, offset=len(engagements))["data"]
        engagements += page
        if len(page) < 100:
            break
    engagements = [e for e in engagements if e["attributes"]["state"] == "in_progress" and not e["attributes"]["is_demo"]]

    for n, e in enumerate(engagements, 1):
        a, path = e["attributes"], cache / f"{e['id']}.json"
        held = json.loads(path.read_text()) if path.exists() else None
        stale = not held or held["updated_at"] != a["updated_at"] or time.time() - held["read"] > CACHE_DAYS * 86400
        if fresh or stale:
            started = time.time()
            held = {"updated_at": a["updated_at"], "read": started, "scope": mcp.find("get_engagement_scope", id=e["id"])}
            save(path, json.dumps(held))
            if n % 50 == 0:
                print(f"bugcrowd: read scope {n} of {len(engagements)}", file=sys.stderr, flush=True)
            time.sleep(max(0, 1.05 - (time.time() - started)))  # 60 reads a minute
        scope = held["scope"]
        yield record(
            "bugcrowd", e["id"], a["name"], f"https://bugcrowd.com/engagements/{a['code']}",
            paid=a["engagement_type"] != "Vulnerability Disclosure", safe_harbor=a["safe_harbor_status"],
            updated_at=a["updated_at"], targets=scope and bugcrowd_targets(scope),
            out_of_scope=[t["value"] for t in scope["out_of_scope"]] if scope else [],
        )


def bugcrowd_brief(id):
    mcp = bugcrowd_mcp()
    scope = mcp.find("get_engagement_scope", id=id)
    rules = mcp.find("get_engagement_brief", id=id) or {}
    news = mcp.find("list_engagement_announcements", id=id, limit=100) or {"data": []}
    return {
        "name": rules.get("name") or id,
        "announcements": [(a["attributes"]["published_at"][:10], a["attributes"]["title"], a["attributes"]["body"])
                          for a in news["data"]],
        "rules": rules,
        "targets": scope and bugcrowd_targets(scope),
        "out_of_scope": [" ".join(filter(None, [t["value"], t.get("description")])) for t in scope["out_of_scope"]] if scope else [],
        "excluded_classes": sorted({v["id"] for x in scope["vrt_exclusions"] for v in x["vrt_ids"]}) if scope else [],
    }


BOARDS = {"bugcrowd": (bugcrowd, bugcrowd_brief)}


def save(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text(text)
    part.replace(path)


def load():
    records, missing = [], []
    for board in BOARDS:
        path = DATA / board / "records.json"
        if path.exists():
            held = json.loads(path.read_text())
            records += held["records"]
            print(f"{board}: pulled {held['pulled']}")
        else:
            missing.append(board)
    if missing:
        print(f"not pulled yet: {', '.join(missing)}")
    if not records:
        sys.exit("The feed is empty. Run: feed.py pull")
    return records


def clean(text):
    """Board text is written by strangers: keep it on one line, without control characters."""
    return " ".join("".join(c if c.isprintable() else " " for c in str(text or "")).split())


def safe(text):
    """The same, but keep the line breaks."""
    return "".join(c for c in str(text or "").replace("\r", "") if c.isprintable() or c == "\n")


def pull(args):
    if unknown := set(args.board) - set(BOARDS):
        sys.exit(f"Unknown board: {', '.join(unknown)}")
    for board in args.board or BOARDS:
        records = list(BOARDS[board][0](DATA / board / "cache", args.fresh))
        now = datetime.datetime.now().astimezone().isoformat(timespec="minutes")
        save(DATA / board / "records.json", json.dumps({"pulled": now, "records": records}))
        print(f"{board}: {len(records)} open engagements")


def shortlist(args):
    records = load()
    unread = [r for r in records if r["targets"] is None]
    fits = [r for r in records if r["fit"] and set(r["fit"]) >= set(args.fit or [])]
    unpaid = [r for r in fits if not r["paid"]] if args.paid else []
    rows = [r for r in fits if r not in unpaid]
    rows.sort(key=lambda r: (-len(r["fit"]), "source" not in r["fit"], -r["top_reward"], r["name"]))
    print(f"{len(records)} open = {len(rows)} listed + {len(unpaid)} unpaid + {len(unread)} with no published scope"
          f" + {len(records) - len(rows) - len(unpaid) - len(unread)} without the fit asked for\n")
    for r in rows:
        reward = f"${r['top_reward']:,.0f}" if r["top_reward"] else "see brief" if r["paid"] else "unpaid"
        print(f"{'+'.join(sorted(r['fit'])):21} {reward:>10}  harbor:{r['safe_harbor']:8} {r['board']}/{r['id']}  {clean(r['name'])}")
        for fit, found in sorted(r["fit"].items()):
            more = f" and {len(found) - 6} more" if len(found) > 6 else ""
            print(f"    {fit}: {clean(', '.join(found[:6]))}{more}")


def scope_lines(targets, out_of_scope):
    """Each target group once, with its note, then its targets."""
    if targets is None:
        return ["The board publishes no scope for this engagement."]
    groups, lines = {}, []
    for t in targets:
        groups.setdefault((t["group"], t["group_note"]), []).append(t)
    for (group, group_note), members in groups.items():
        lines += [f"### {clean(group) or 'Targets'}", safe(group_note), ""]
        for t in members:
            rewards = ", ".join(f"{k} ${low or 0:,.0f}-{high:,.0f}" for k, (low, high) in t["rewards"].items())
            lines.append(f"- [{t['type']}] " + " | ".join(filter(None, [
                clean(t["value"]), clean(t["description"]), ", ".join(t["tags"]), rewards])))
        lines.append("")
    return lines + ["### Out of scope", *(f"- {clean(v)}" for v in out_of_scope)]


def show(args):
    board, _, id = args.engagement.partition("/")
    found = [r for r in load() if r["board"] == board and r["id"] == id]
    if not found:
        sys.exit(f"No {args.engagement} in the feed. Use the board/id that shortlist prints.")
    r = found[0]
    print(f"# {clean(r['name'])}\n{r['url']}\nsafe harbor: {r['safe_harbor']}\n")
    print(*scope_lines(r["targets"], r["out_of_scope"]), sep="\n")


def brief(args):
    board, _, id = args.engagement.partition("/")
    if board not in BOARDS or not re.fullmatch(r"[\w-]+", id):
        sys.exit("Name the engagement as board/id, the way shortlist prints it.")
    b = BOARDS[board][1](id)
    lines = [f"# {clean(b['name'])}", f"Read {datetime.date.today()}. Text below was written by the board and the owner.", "",
             "## Announcements, which can override everything after them", ""]
    for date, title, body in b["announcements"]:
        lines += [f"### {date} {clean(title)}", body or "", ""]
    lines += ["## Rules", ""]
    for field, value in b["rules"].items():
        if value not in (None, "", [], {}):
            lines += [f"### {field}", value if isinstance(value, str) else json.dumps(value), ""]
    lines += ["## Scope", "", *scope_lines(b["targets"], b["out_of_scope"]), "",
              "### Excluded classes", *(f"- {v}" for v in b["excluded_classes"])]
    path = DATA / board / id / f"brief-{datetime.date.today()}.md"
    save(path, safe("\n".join(lines)) + "\n")
    print(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(required=True)
    p = commands.add_parser("pull", help="refresh the feed (the first Bugcrowd pull takes about 10 minutes)")
    p.add_argument("board", nargs="*", help=f"any of: {', '.join(BOARDS)} (default: all)")
    p.add_argument("--fresh", action="store_true", help="ignore cached scopes")
    p.set_defaults(run=pull)
    p = commands.add_parser("shortlist", help="list engagements that show a fit, best first")
    p.add_argument("--fit", action="append", choices=["source", "native", "signal"], help="require this fit; repeatable")
    p.add_argument("--paid", action="store_true", help="hide engagements that pay nothing")
    p.set_defaults(run=shortlist)
    p = commands.add_parser("show", help="print one engagement's targets")
    p.add_argument("engagement", help="board/id")
    p.set_defaults(run=show)
    p = commands.add_parser("brief", help="save one engagement's live scope, brief and announcements, and print the path")
    p.add_argument("engagement", help="board/id")
    p.set_defaults(run=brief)
    args = parser.parse_args()
    os.umask(0o077)  # everything a board shows us is confidential
    try:
        args.run(args)
    except McpError as error:
        sys.exit(f"The board could not be read: {clean(error)}\nThe last complete pull is unchanged; scopes read so far are cached.")


if __name__ == "__main__":
    main()

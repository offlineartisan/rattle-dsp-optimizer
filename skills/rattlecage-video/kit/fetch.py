"""Snapshot every pull request and issue one author opened, with replies. Writes github.json.

    python3 fetch.py offlineartisan 2026-12-18

It reads page by page and checks the count, because `gh search` stops at its --limit without saying so.
GitHub's search stops at 1,000 results. Past that the check fails, so fetch shorter date ranges.
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TALK = "author{login} body"
REPO = "repository{nameWithOwner isPrivate}"
QUERY = f"""query($q:String!,$c:String){{search(query:$q,type:ISSUE,first:50,after:$c){{
issueCount pageInfo{{hasNextPage endCursor}} nodes{{__typename
... on PullRequest{{number title url state isDraft createdAt closedAt mergedAt mergedBy{{login}} reviewDecision {REPO}
 reviews(first:20){{nodes{{state submittedAt {TALK}}}}} comments(first:50){{nodes{{createdAt {TALK}}}}}}}
... on Issue{{number title url state createdAt closedAt {REPO} comments(first:50){{nodes{{createdAt {TALK}}}}}}}}}}}}}"""


def fetch(kind, author, since):
    found, cursor = [], None
    while True:
        cmd = ["gh", "api", "graphql", "-f", f"query={QUERY}"]
        cmd += ["-f", f"q=author:{author} type:{kind} created:>={since} sort:created-asc"]
        cmd += ["-f", f"c={cursor}"] if cursor else []
        page = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)["data"]["search"]
        found += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            assert len(found) == page["issueCount"], (len(found), page["issueCount"])
            return found
        cursor = page["pageInfo"]["endCursor"]


if __name__ == "__main__":
    author, since = sys.argv[1:]
    items = [i for kind in ("pr", "issue") for i in fetch(kind, author, since) if not i["repository"]["isPrivate"]]
    at = datetime.now(timezone.utc).isoformat(timespec="minutes")
    Path(__file__).with_name("github.json").write_text(json.dumps({"at": at, "items": items}, indent=1))
    print(f"{len(items)} public items at {at}")

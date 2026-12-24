"""Run: python3 test_feed.py. Uses a fake board server, so it needs no account."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FEED = Path(__file__).with_name("feed.py")

FAKE = r'''
import json, os, sys
def engagement(id, name, kind="Bug Bounty", state="in_progress", demo=False):
    return {"id": id, "attributes": {"name": name, "code": id, "state": state, "is_demo": demo,
            "engagement_type": kind, "safe_harbor_status": "full", "updated_at": "2026-01-01"}}
def scope(value, *tags):
    return {"in_scope": [{"value": value, "type": "other", "categories": list(tags), "description": None,
            "target_group_name": "Main", "target_group_description": None,
            "reward_range": {"p1": {"min_cents": 100000, "max_cents": 500000}, "p5": {"min_cents": None, "max_cents": None}}}],
            "out_of_scope": [{"value": "*.example.com"}],
            "vrt_exclusions": [{"vrt_ids": [{"id": "denial_of_service"}]}]}
engagements = [engagement("lib", "Lib\x1b[31m"), engagement("vdp", "Player", "Vulnerability Disclosure"),
               engagement("web", "Shop"), engagement("hidden", "Hidden"),
               engagement("off", "Paused", state="in_progress_paused"), engagement("demo", "Demo", demo=True)]
scopes = {"lib": scope("https://github.com/x/codec audio codec", "C++"), "vdp": scope("video player"),
          "web": scope("shop.example.com", "Objective-C", "C#")}
for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m: continue
    p, error = m["params"], False
    if m["method"] == "initialize": result = {}
    else:
        a = p["arguments"]
        with open(os.environ["FAKE_LOG"], "a") as f: f.write(p["name"] + "\n")
        if p["name"] == "list_engagements": body = {"data": engagements[a["offset"]:]}
        elif p["name"] == "get_engagement_brief": body = {"description": "No automated scanning"}
        elif p["name"] == "list_engagement_announcements": body = {"data": [{"attributes": {"title": "Paused", "body": "Repos are out of scope", "published_at": "2026-02-01T00:00:00Z"}}]}
        elif os.environ.get("FAKE_DOWN"): body, error = "HTTP 500", True
        elif a["id"] in scopes: body = scopes[a["id"]]
        else: body, error = "HTTP 404 Not Found", True
        result = {"isError": error, "content": [{"text": body if error else json.dumps(body)}]}
    print(json.dumps({"id": m["id"], "result": result}), flush=True)
'''


class Feed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "fake.py").write_text(FAKE)
        self.log = self.root / "log"

    def feed(self, *args, **env):
        return subprocess.run([sys.executable, FEED, *args], capture_output=True, text=True, env={
            **os.environ, "RATTLECAGE_BOUNTIES_DATA": str(self.root / "data"), "FAKE_LOG": str(self.log),
            "BUGCROWD_MCP": f"{sys.executable} {self.root / 'fake.py'}", **env})

    def test_pull_then_shortlist(self):
        self.assertIn("bugcrowd: 4 open engagements", self.feed("pull").stdout)
        out = self.feed("shortlist").stdout
        self.assertIn("4 open = 2 listed + 0 unpaid + 1 with no published scope + 1 without", out)
        self.assertLess(out.index("bugcrowd/lib"), out.index("bugcrowd/vdp"))
        self.assertIn("native+signal+source", out)
        self.assertIn("$5,000", out)
        self.assertNotIn("bugcrowd/web", out)
        self.assertNotIn("\x1b", out)
        self.assertIn("1 listed + 1 unpaid", self.feed("shortlist", "--paid").stdout)
        self.assertIn("1 listed + 0 unpaid", self.feed("shortlist", "--fit", "source").stdout)
        self.assertIn("*.example.com", self.feed("show", "bugcrowd/lib").stdout)
        self.assertIn("github.com/x", out)
        self.assertIn("p1 $1,000-5,000", self.feed("show", "bugcrowd/lib").stdout)
        self.assertIn("publishes no scope", self.feed("show", "bugcrowd/hidden").stdout)

    def test_brief_is_saved_under_the_engagement(self):
        path = Path(self.feed("brief", "bugcrowd/lib").stdout.strip())
        self.assertEqual(path.parent, self.root / "data/bugcrowd/lib")
        text = path.read_text()
        for part in ("Repos are out of scope", "No automated scanning", "codec audio codec", "denial_of_service"):
            self.assertIn(part, text)
        self.assertIn("publishes no scope", Path(self.feed("brief", "bugcrowd/hidden").stdout.strip()).read_text())
        self.assertNotEqual(self.feed("brief", "bugcrowd/../../x").returncode, 0)

    def test_second_pull_uses_the_cache_and_fresh_does_not(self):
        reads = lambda: self.log.read_text().count("scope")
        self.feed("pull")
        self.feed("pull")
        self.assertEqual(reads(), 4)
        self.feed("pull", "--fresh")
        self.assertEqual(reads(), 8)

    def test_failed_pull_keeps_the_last_feed(self):
        self.feed("pull")
        before = self.feed("shortlist").stdout
        failed = self.feed("pull", "--fresh", FAKE_DOWN="1")
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("could not be read", failed.stderr)
        self.assertEqual(self.feed("shortlist").stdout, before)

    def test_files_are_private(self):
        self.feed("pull")
        self.feed("brief", "bugcrowd/lib")
        for path in (self.root / "data").rglob("*"):
            self.assertEqual(path.stat().st_mode & 0o077, 0, path)


if __name__ == "__main__":
    unittest.main()

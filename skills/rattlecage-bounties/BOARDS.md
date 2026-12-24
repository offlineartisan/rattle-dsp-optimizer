# Boards

[`feed.py`](feed.py) merges every board into one feed of the same records. Each section below lists only what the feed leaves out.

## Bugcrowd

**Access.** The `bugcrowd` MCP server ([Bugcrowd-MCP](https://github.com/offlineartisan/Bugcrowd-MCP)) with a researcher token, started with `--api hacker`. `feed.py` starts its own copy. If it finds none, set `BUGCROWD_MCP` to the command.

**Gaps.**

- Few engagements link their source. Before you drop one for having no code, look for the product in the owner's public repos. Then confirm that the scope covers it.
- Some engagements publish no scope through the API. The shortlist counts them, and the user can read them on the website.
- A scope can change without its engagement showing an update. The feed keeps a scope for up to a week. Trust the one `feed.py brief` fetches.
- Target tags are the owner's guesses. Read the descriptions.

**Rules** that apply on top of each brief. The brief wins where they differ:

- With no disclosure terms, or unclear ones, nothing may be published, whether or not the report was accepted. Revealing that a private program exists is an offense in itself. ([disclosure policy](https://docs.bugcrowd.com/researchers/disclosure/disclosure/), [behavior standards](https://www.bugcrowd.com/resources/hacker-resources/platform-behavior-standards/))
- AI tools are allowed if they keep confidential information confidential. A person must review and validate each report before it is sent. ([code of conduct](https://www.bugcrowd.com/resources/hacker-resources/code-of-conduct/))
- Unvalidated AI reports can bring a 30-day suspension, and ten invalid reports in a row bring an account review. One wrong report costs more than a missed one. ([March 2026 policy](https://www.bugcrowd.com/blog/bugcrowd-policy-changes-to-address-ai-slop-submissions/))
- If you meet anyone's personal data, stop and report at once.

**Submitting.** The API has no submit call, so the user files the report on the website. The severity category comes from the [Vulnerability Rating Taxonomy](https://bugcrowd.com/vulnerability-rating-taxonomy). Check the scope's `vrt_exclusions` first.

## Adding a board

1. Use the board's official researcher API, with the user's own account. Read its terms on automated access first.
2. Add its pair of functions to `BOARDS` in `feed.py`. Set `targets=None` where no scope is published, cache slow reads in the folder given, and keep to the board's rate limit.
3. Add a section here with the same four headings: access, gaps, rules and submitting.
4. Add a case to `test_feed.py`, then run it.

**Done when** `feed.py shortlist` lists the new board beside the others and its count line adds up.

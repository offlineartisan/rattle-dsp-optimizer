# Fast check

A **fast check** is the short recipe a person runs to see a red lead go **red** on the unmodified in-scope release. Agent logs, patched tests, Rattle proofs and films are preview. The person's run of the fast check is the reproduction.

Write `FAST_CHECK.md` in the engagement folder, mode `0600`. One finding per section, best first.

## Write it

1. Confirm identity first: the official binary or release, the version command, and a hash or other identity the person can recompute. If identity differs, the check stops.
2. Give copy-pasteable commands that start from that release. Name every fixture by its path in the same folder.
3. End each finding with **Red if** and a numbered list of observables. Every item must happen.
4. Name the time for each section. The person finishes from a terminal without reading the report. A required build is its own first section.
5. Close with: tell the agent you reproduced them; then you submit.

Run the same commands yourself on the unmodified release, in a fresh directory, before handing the file over. The report's numbered steps are these commands.

**Done when** every red lead has a section, your run of those commands went red, and the user has the path.

## Keep with the report

Cause, `file:line`, suggested fix, AI disclosure and proof scope stay in the report. The fast check holds identity, commands, and the red observables.

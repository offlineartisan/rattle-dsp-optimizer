---
name: rattlecage-catch-up
description: Rattlecage catch-up. Use when the user says “catch up” or “catch me up” in the rattlecage repo, or asks where parked `dsp_core` proof work stands or whether it is still worth finishing.
---

# rattlecage-catch-up

Get the user back into flow on parked `proofs/dsp_core/` work, or clear the thread if nobody needs that work any more.

Judge everything by its **statement**: a lemma's type, or a kernel's `requires` and `ensures`. Names, files and proof scripts can change freely. The statement is what callers rely on.

A catch-up authorizes rebasing this thread's own branch locally, repairing its proofs, stopping processes this thread started, and settling the thread on DROP. Everything stays on this machine. Pushing, merging, and work in library forks each need their own request.

## 1. Find the parked work

Run `git fetch origin`, then list the statements this thread added or changed under `proofs/dsp_core/`. Include uncommitted and untracked files, because proof work often sits that way in the main checkout.

Other threads share that checkout. Claim a dirty file only if this thread's history shows it made the edit. If the thread has no `dsp_core` work of its own, say so, list the branches that do, and ask which one to pick up:

```sh
git for-each-ref --format='%(refname:short)' refs/heads |
  while read -r b; do git log --oneline "origin/main..$b" -- proofs/dsp_core | sed "s|^|$b  |"; done
git worktree list    # then git status in each one
```

**Done when** every statement in the parked work is listed with where it lives: branch, worktree, or uncommitted.

## 2. Is it still needed?

Compare each statement with `origin/main`, and with every other branch and worktree from the listing above:

- **Landed:** `main` already proves the same statement or a stronger one (it requires less or ensures more), perhaps under another name.
- **Overtaken:** another line of work proves it, or replaced the spec it is about.
- **Unused:** no fork in `~/code/rattle-scratchpad/`, scout report or planned kernel would call it.

**DROP** when every statement is landed or overtaken, and you can name what replaces each one. Unused work, or any doubt, means **CONTINUE**, with the doubt reported in step 4. If only some statements are replaced, continue with the rest.

**Done when** every statement is marked landed, overtaken, unused or needed, with the evidence.

## 3A. DROP

1. Stop processes this thread started, by recorded task ID or PID after checking its command line. The Bazel servers are shared, so leave them running.
2. Keep every branch, worktree and uncommitted file. Unpushed proofs may be the only copy, so deleting them is the user's call.
3. Reply with a receipt: what replaced each statement, and what was kept and where. In T3 Code, call `t3_thread_organize` with `settle` as your last tool call before it. If anything failed, report that and leave the thread unsettled.

## 3B. CONTINUE: refresh the proofs

A proof that passed on an old base is unknown on a new one, and a clean merge doesn't settle it. Only the build does.

1. **Make a disposable tree** from the parked commit. Copy in this thread's uncommitted work and leave the original files alone. A worktree lacks the git-ignored toolchain, so link it. A `--override_module` flag isn't enough, because it skips `rattle/user.bazelrc`.

   ```sh
   tree=~/scratch/rattlecage-catch-up-<topic>/tree    # $RATTLE_DSP is the main checkout
   git worktree add --detach "$tree" <parked-commit>
   ln -s "$RATTLE_DSP"/{rattle,antt,x86-model} "$tree/"
   ```

2. **Rebase it** onto `origin/main`, or onto the unmerged branch it was built on. When `DSP_CORE.md` or `proofs/README.md` conflicts, merge the tables entry by entry. Taking one side silently drops the other's lemmas from the index.

3. **Check it**, from `$tree/proofs`:

   ```sh
   bazel test --nocache_test_results \
     --disk_cache="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}" //dsp_core/...
   grep -rnE '^\s*(proved *= *False|unproved|axioms)|^\s*(pub )?(axiom|postulate)\b' dsp_core
   ```

   The work is **proved** when the first command exits 0 and the second prints nothing.

4. **Repair what broke**, reading [rattle](../rattle/SKILL.md) and [antt](../antt/SKILL.md) first. Repairs change proof scripts, imports and renamed references. Stop and take it to step 4 if the goal needs a different statement or a redesign, or if this thread has read copyleft source, which bars it from editing `dsp_core` ([rattlecage-copyleft](../rattlecage-copyleft/SKILL.md)).

5. **Compare statements** using `git range-diff <old-base>..<parked-commit> <new-base>..HEAD`. Each one must read as it did before.

6. **Hand it back.** If the work is proved, committed, and its own checkout is clean, note the old SHA and move the branch to the rebased commit from that checkout. Otherwise leave the original as it was and report what the tree showed. Commit uncommitted work only when asked. Remove the tree and its `~/scratch` folder once nothing in it is needed.

**Done when** the refreshed work is proved with its statements unchanged, or you can name the first goal that fails and why.

## 4. ELI5

After CONTINUE, leave the thread unsettled and reply with something the user can scan in 15 seconds. Say what each theorem means for audio or signal code before giving its name, and leave out commit logs and proof steps.

- **What this is:** one sentence on what it lets us prove or reuse, and why that still matters.
- **Where it's at:** the branch or checkout, what is proved on today's base, and what is uncommitted or unpushed.
- **What's left:** 1–3 bullets on open goals, statements someone else has replaced, or missing provenance ([LICENSING.md §4](../../docs/dsp/LICENSING.md)).
- **Next step:** one action or one decision, with your recommendation first.

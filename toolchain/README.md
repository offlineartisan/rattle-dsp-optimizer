# Rattle toolchain

Rattle, AnTT and the x86 model are Anthropic's work, so this repository does not include them. `./start toolchain` downloads them from [anthropics/rattle](https://github.com/anthropics/rattle) into `rattle/`, `antt/` and `x86-model/`, which Git ignores. You need them only to build the compiler or to check proofs.

| File | Contents |
|---|---|
| [`pin`](pin) | The upstream commit, and the Git tree hash that each folder must have after the patches |
| [`avx512-evex.patch`](avx512-evex.patch) | Our one change. It adds AVX-512 float masking, broadcast and exception-suppression forms to the assembly logic and its proofs |
| [`fetch.sh`](fetch.sh) | What `./start toolchain` runs. It checks the hashes before it writes any file |

You can run the command again safely. It keeps `rattle/build/`, `rattle/user.bazelrc` and your edits, and stops if an update would overwrite an edit.

## Change the sources

Run these from the repository root. This Git state is separate from the repository's own.

```sh
srcgit() { git -c diff.mnemonicPrefix=false -c diff.noprefix=false --git-dir=toolchain/.git-src --work-tree=. "$@"; }
commit=$(awk '$1 == "commit" { print $2 }' toolchain/pin)
srcgit diff --stat                                   # your edits since the last fetch
srcgit add -u                                        # also add any new files by name, with -f
srcgit diff --cached --binary --full-index "$commit" -- rattle antt x86-model > toolchain/avx512-evex.patch
tree=$(srcgit write-tree)
for d in rattle antt x86-model; do srcgit rev-parse "$tree:$d"; done   # new hashes for the pin
```

## Move to a newer Rattle

Change `commit` in `pin` and run `./start toolchain`. If the patch still applies, the command prints the new hash of each folder that changed and installs nothing. Review the upstream changes, put the hashes in `pin` and run it again. Then [rebuild the compiler](../README.md#building-the-toolchain) and run the proofs again.

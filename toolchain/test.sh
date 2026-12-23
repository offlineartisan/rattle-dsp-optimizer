#!/usr/bin/env bash
# Exercise fetch.sh offline against a tiny stand-in for Anthropic's repository.
set -euo pipefail
unset CDPATH
here=$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
fail() { printf 'FAIL  %s\n' "$*" >&2; exit 1; }
up=$tmp/up
ugit() { git -C "$up" -c user.name=test -c user.email=test@example.invalid "$@"; }

git init -q "$up"
mkdir -p "$up"/{rattle,antt,x86-model,skills}
printf 'one\n' > "$up/rattle/bootstrap.sh"
printf 'keep\n' > "$up/rattle/other"
printf 'a\n' > "$up/antt/Cargo.toml"
printf 'x\n' > "$up/x86-model/README.md"
printf 'no\n' > "$up/skills/unwanted"
ln -s ../antt/Cargo.toml "$up/rattle/link"
ugit add -A && ugit commit -qm one
first=$(ugit rev-parse HEAD)

# The patch adds a line. Hashes in the pin include it.
printf 'one\npatched\n' > "$up/rattle/bootstrap.sh"
ugit diff --binary --full-index > "$tmp/ours.patch"
write_pin() {   # commit
    local tree
    ugit checkout -qf "$1" && ugit apply --index "$tmp/ours.patch" && tree=$(ugit write-tree)
    printf 'url file://%s\ncommit %s\n' "$up" "$1"
    for d in rattle antt x86-model; do printf '%s %s\n' "$d" "$(ugit rev-parse "$tree:$d")"; done
    ugit reset -q --hard
}
new_checkout() {
    root=$tmp/$1
    mkdir -p "$root/toolchain"
    git init -q "$root"
    printf '/rattle/\n/antt/\n/x86-model/\n/toolchain/.git-src/\n' > "$root/.gitignore"
    cp "$here/fetch.sh" "$root/toolchain/"
    cp "$tmp/ours.patch" "$root/toolchain/"
    cp "$tmp/pin1" "$root/toolchain/pin"
}
fetch() { "$root/toolchain/fetch.sh" > "$tmp/output" 2>&1; }

write_pin "$first" > "$tmp/pin1"
printf 'two\n' > "$up/rattle/other"
printf 'new\n' > "$up/antt/added"
ugit add -A && ugit commit -qm two
second=$(ugit rev-parse HEAD)
write_pin "$second" > "$tmp/pin2"
ugit checkout -qf "$second"

# An existing compiler and settings survive the first install.
new_checkout main
mkdir -p "$root/rattle/build"
printf 'compiler' > "$root/rattle/build/rattle"
printf 'mine' > "$root/rattle/user.bazelrc"
fetch || { cat "$tmp/output"; fail install; }
grep -q patched "$root/rattle/bootstrap.sh" || fail 'patch missing'
[[ -L $root/rattle/link && ! -e $root/skills ]] || fail 'wrong contents'
[[ $(<"$root/rattle/build/rattle") == compiler && $(<"$root/rattle/user.bazelrc") == mine ]] || fail 'local files lost'
fetch && grep -q 'match toolchain/pin' "$tmp/output" || fail repeat
echo 'PASS  install, patch and repeat, keeping the compiler'

cp "$tmp/pin2" "$root/toolchain/pin"
printf 'my edit\n' > "$root/rattle/other"
if fetch; then fail 'update overwrote an edit'; fi
[[ $(<"$root/rattle/other") == 'my edit' && ! -e $root/antt/added ]] || fail 'partial update'
printf 'keep\n' > "$root/rattle/other"
printf 'a\nunrelated edit\n' > "$root/antt/Cargo.toml"
fetch || { cat "$tmp/output"; fail update; }
[[ $(<"$root/rattle/other") == two && -f $root/antt/added ]] || fail 'update contents'
grep -q unrelated "$root/antt/Cargo.toml" && grep -q 'antt/Cargo.toml' "$tmp/output" || fail 'unrelated edit lost'
echo 'PASS  update, and edits kept'

new_checkout bad
sed 's/^antt .*/antt 0000000000000000000000000000000000000000/' "$tmp/pin1" > "$root/toolchain/pin"
if fetch; then fail 'hash mismatch accepted'; fi
grep -q 'Mismatch: antt' "$tmp/output" && [[ ! -e $root/rattle && ! -e $root/antt ]] || fail 'installed a mismatch'
echo 'PASS  mismatched sources rejected'

new_checkout foreign
mkdir "$root/rattle"
printf 'someone else' > "$root/rattle/bootstrap.sh"
if fetch; then fail 'replaced existing sources'; fi
[[ $(<"$root/rattle/bootstrap.sh") == 'someone else' ]] || fail 'existing sources changed'
echo 'PASS  existing sources left alone'

new_checkout interrupted
fetch
: > "$root/toolchain/.git-src/installing"
rm "$root/toolchain/.git-src/index" "$root/rattle/other"
printf 'half' > "$root/antt/Cargo.toml"
fetch || fail resume
[[ $(<"$root/rattle/other") == keep && $(<"$root/antt/Cargo.toml") == a ]] || fail 'resume contents'
echo 'PASS  interrupted install resumed'

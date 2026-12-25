#!/usr/bin/env bash
# Exercise the first run without Python, compilers, network or real user skills.
set -euo pipefail
unset CDPATH
root=$(cd -P "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/test home"
mkdir -p "$HOME" "$tmp/bin"
for tool in bash ln mkdir readlink rm uname; do
    ln -s "$(command -v "$tool")" "$tmp/bin/$tool"
done
cd "$HOME"
skills=$HOME/.agents/skills
names=(rattlecage-scout rattlecage rattlecage-synth rattlecage-pr rattlecage-copyleft rattlecage-bounties rattlecage-catch-up rattlecage-video)
start() { PATH="$tmp/bin" "$root/start" "$@"; }
fail() { printf 'FAIL  %s\n' "$*" >&2; exit 1; }
reject() {
    if start "$@" > "$tmp/output" 2>&1; then fail "unexpected success: $*"; fi
}

out=$(start)
for value in rattlecage 3.771219 0.492248 7.54x 'sample 47' '60/60 samples in range'; do
    [[ $out == *"$value"* ]] || fail "demo missing $value"
done
[[ $(start demo) == "$out" ]] || fail 'default demo'
[[ $(start doctor) == *'Optional proofs'* && ! -e $skills ]] || fail 'read-only doctor'
reject demo extra
reject install --skills-dir
echo 'PASS  offline demo, doctor and option checks'

# A bad recorded sample must fail validation even if the first few are correct.
mkdir "$tmp/demo"
cp "$root/start" "$tmp/start"
sed '30s/0.500000000$/0.500000001/' "$root/demo/envelope.csv" > "$tmp/demo/envelope.csv"
if PATH="$tmp/bin" "$tmp/start" > "$tmp/output" 2>&1; then fail 'out-of-range response'; fi
grep -q 'Unexpected sample' "$tmp/output" || fail 'sample validation did not run'
echo 'PASS  corrupted recording rejected'

[[ $(start install) == *'Use rattlecage to scout for improvements.'* ]] || fail 'first prompt'
[[ $(start install) == *Ready* ]] || fail 'reinstall'
for name in "${names[@]}"; do
    [[ -L $skills/$name && $skills/$name -ef $root/skills/$name ]] || fail "$name"
    [[ $root/.agents/skills/$name -ef $skills/$name ]] || fail "repo discovery: $name"
    grep -Fxq "name: $name" "$skills/$name/SKILL.md" || fail "skill identity: $name"
done
start uninstall >/dev/null
start uninstall >/dev/null
for name in "${names[@]}"; do
    [[ ! -L $skills/$name && ! -e $skills/$name ]] || fail "remove $name"
done
echo 'PASS  install, repeat install and uninstall'

last=$skills/rattlecage-synth
printf 'private' > "$last"
reject install
[[ ! -L $skills/rattlecage-scout && $(<"$last") == private ]] || fail 'preflight'
rm "$last"
ln -s "$tmp/missing" "$last"
reject install
start uninstall >/dev/null
[[ -L $last ]] || fail 'broken link removed'
echo 'PASS  conflicting file and broken link preserved'

custom='agent skills'
mkdir "$custom"
ln -s "$root/skills/rattlecage-synth" "$tmp/alias"
ln -s "$tmp/alias" "$custom/rattlecage-synth"
start install --skills-dir "$custom" >/dev/null
[[ $(start doctor --skills-dir "$custom") == *equivalent* ]] || fail 'indirect link'
rm "$custom/rattlecage"
ln -s "$HOME" "$custom/rattlecage"
start uninstall --skills-dir "$custom" >/dev/null
[[ $custom/rattlecage -ef $HOME && -L $custom/rattlecage-synth && ! -L $custom/rattlecage-scout ]] ||
    fail 'custom directory or changed link'
echo 'PASS  custom path, indirect links and changed targets'

# Only retire direct links installed from this checkout. Their old targets
# may no longer exist after a pull.
mkdir upgrade
ln -s "$root/skills/rattle-dsp-flow" upgrade/rattle-dsp-flow
ln -s "$tmp/other/skills/rattle-dsp-scout" upgrade/rattle-dsp-scout
printf 'private' > upgrade/rattle-gedk
start install --skills-dir upgrade >/dev/null
[[ ! -L upgrade/rattle-dsp-flow && -f upgrade/rattlecage/SKILL.md ]] || fail 'upgrade'
[[ -L upgrade/rattle-dsp-scout && $(<upgrade/rattle-gedk) == private ]] || fail 'foreign old names'
ln -s "$root/skills/rattle-gedk" upgrade/rattle-dsp-flow
ln -s "$root/skills/rattle-dsp-scout" upgrade/old
start uninstall --skills-dir upgrade >/dev/null
[[ -L upgrade/rattle-dsp-scout && -L upgrade/rattle-dsp-flow && -L upgrade/old ]] || fail 'foreign links'
echo 'PASS  upgrade and preservation of unrelated legacy entries'

# Force an error on the second link to check rollback on a partial install.
ln_bin=$(command -v ln)
rm "$tmp/bin/ln"
printf '%s\n' '#!/usr/bin/env bash' "[[ \$2 != */rattlecage ]] || exit 1" \
    "exec \"$ln_bin\" \"\$@\"" > "$tmp/bin/ln"
chmod +x "$tmp/bin/ln"
mkdir partial
ln -s "$root/skills/rattle-dsp-flow" partial/rattle-dsp-flow
reject install --skills-dir partial
[[ -L partial/rattle-dsp-flow ]] || fail 'old link lost on failure'
[[ ! -L partial/rattlecage-scout ]] || fail 'partial install'
echo 'PASS  installer rollback'

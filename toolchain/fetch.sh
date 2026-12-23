#!/usr/bin/env bash
# Put the pinned Rattle sources, with our patches, into rattle/, antt/ and x86-model/.
# Their Git state is kept in toolchain/.git-src, so local edits are detected and never overwritten.
set -euo pipefail
export LC_ALL=C
unset CDPATH GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR

die() { printf 'Error: %s\n' "$*" >&2; exit 1; }

here=$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
root=$(dirname "$here")
state=$here/.git-src
folders=(rattle antt x86-model)
command -v git >/dev/null || die 'git is required.'

pin() {
    local key value
    while read -r key value; do
        if [[ $key == "$1" ]]; then printf '%s' "$value"; return; fi
    done < "$here/pin"
    die "toolchain/pin has no $1"
}
src() { git --git-dir="$state" --work-tree="$root" -c core.autocrlf=false -c core.symlinks=true "$@"; }
has_source() { [[ -e $root/rattle/bootstrap.sh || -e $root/antt/Cargo.toml || -e $root/x86-model/README.md ]]; }

url=$(pin url)
commit=$(pin commit)

if [[ ! -f $state/index && ! -f $state/installing ]] && has_source; then
    die 'rattle/, antt/ or x86-model/ already holds sources that this script did not put there. Move them away first. Keep rattle/build/ if you want to reuse the compiler.'
fi
[[ -d $state ]] || git init --quiet --bare "$state"

if ! src cat-file -e "$commit^{commit}" 2>/dev/null; then
    printf 'Downloading Rattle %s from %s\n' "${commit:0:9}" "$url"
    src fetch --quiet --depth 1 --no-tags "$url" "$commit"
fi

# Build the patched tree in a separate index and check it before touching any folder.
build=$state/build-index
rm -f "$build"
for folder in "${folders[@]}"; do
    GIT_INDEX_FILE=$build src read-tree --prefix="$folder/" "$commit:$folder"
done
for patch in "$here"/*.patch; do
    [[ -e $patch ]] || continue
    (cd "$root" && GIT_INDEX_FILE=$build src apply --cached --whitespace=nowarn "$patch") ||
        die "${patch##*/} does not apply to $commit"
done
new=$(GIT_INDEX_FILE=$build src write-tree)
rm -f "$build"
mismatch=0
for folder in "${folders[@]}"; do
    hash=$(src rev-parse "$new:$folder")
    if [[ $hash != "$(pin "$folder")" ]]; then
        printf 'Mismatch: %s %s (toolchain/pin has %s)\n' "$folder" "$hash" "$(pin "$folder")" >&2
        mismatch=1
    fi
done
(( mismatch == 0 )) || die 'The sources differ from toolchain/pin. Nothing was installed.'

if [[ -f $state/installing || ! -f $state/index ]]; then
    # A first install, or one that was interrupted.
    : > "$state/installing"
    rm -f "$state/index.lock"
    src read-tree --reset -u "$new"
    rm "$state/installing"
else
    old=$(src write-tree)
    src update-index -q --refresh >/dev/null || true
    if [[ $old != "$new" ]]; then
        src read-tree -m -u "$old" "$new" ||
            die 'Local edits are in the way. Nothing was changed. See toolchain/README.md.'
    fi
fi

if src diff-files --quiet; then
    printf 'Ready    rattle/, antt/ and x86-model/ match toolchain/pin\n'
else
    printf 'Ready    toolchain/pin is installed. Local edits kept:\n'
    src diff-files --name-only | head -20
fi
if [[ -x $root/rattle/build/rattle ]]; then
    printf 'Found    rattle/build/rattle\n'
else
    printf 'Next     Build the compiler (4-6 hours). See README.md, "Building the toolchain".\n'
fi

# SPDX-License-Identifier: BSD-2-Clause-Patent
# make_patch.sh: export every change in src/ (tracked and new, not ignored) as patches/tb322fc.patch and prove it rebuilds the same tree.
# Uses temporary indexes and an own object folder: the src repository is not changed.
set -e
cd "$(dirname "$0")/.."; P=$PWD/patches/tb322fc.patch; BASE=29b27cecc430568be41aa9b692626b3a2fd43341; T=$(mktemp -d); mkdir -p patches "$T/o"
export GIT_OBJECT_DIRECTORY="$T/o" GIT_ALTERNATE_OBJECT_DIRECTORIES="$PWD/src/.git/objects"
cd src
GIT_INDEX_FILE="$T/a" git read-tree $BASE; GIT_INDEX_FILE="$T/a" git add -A .; A=$(GIT_INDEX_FILE="$T/a" git write-tree)
git diff --binary --full-index $BASE "$A" > "$P"
GIT_INDEX_FILE="$T/b" git read-tree $BASE; GIT_INDEX_FILE="$T/b" git apply --cached "$P"; B=$(GIT_INDEX_FILE="$T/b" git write-tree)
rm -rf "$T"; [ "$A" = "$B" ] && echo "patch rebuilds the same tree $A"; grep -c '^diff --git' "$P"

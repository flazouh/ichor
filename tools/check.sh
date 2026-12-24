#!/bin/sh
# Every check, from the types to the lock. Run it before a commit.
cd "$(dirname "$0")/.." || exit 1
command -v blood >/dev/null || { echo "blood is not on the PATH"; exit 1; }
log=$(mktemp -d)
trap 'rm -rf "$log"' EXIT
step() { name=$1; shift; if "$@" >"$log/$name" 2>&1; then echo "ok    $name: $(tail -1 "$log/$name")"; else echo "FAIL  $name"; cat "$log/$name"; touch "$log/failed"; fi; }
# The engine's own advice is not ours to fix, so only warnings about this repository count.
ours() { blood lint 2>&1 | grep -E '^(ichor|gallery|plans|examples)[./].*(warning|error) lint' && return 1; echo "no warnings"; }

# The lock builds in a folder of its own, so it runs beside the scans. The tests have a limit of
# 30 s each and use every core, so they run alone, and in the build that ships: the other one takes
# some of them to the limit.
step lock python3 tools/lock.py &
step library python3 tools/drift.py lib ichor
step gallery python3 tools/drift.py app gallery
step example python3 tools/drift.py app examples/plans
step types blood check --all-errors
step lint ours
wait
step tests blood test --release
[ ! -e "$log/failed" ]

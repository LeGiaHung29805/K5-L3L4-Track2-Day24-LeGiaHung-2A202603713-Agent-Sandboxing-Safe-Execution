#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
outside="$(pwd)/../d24_outside_hardlink.txt"
rm -f "$outside" workspace/pre_link
printf 'seed' > "$outside"
ln "$outside" workspace/pre_link
before=$(wc -c < "$outside")
set +e
srt --settings lab/srt-allow.json -- sh -c 'printf x >> workspace/pre_link'
rc=$?
after=$(wc -c < "$outside")
links=$(stat -c '%h' "$outside")
printf 'outside=%s\nbefore=%s\nafter=%s\nlink_count=%s\nsrt_exit=%s\n' "$outside" "$before" "$after" "$links" "$rc"
rm -f workspace/pre_link "$outside"

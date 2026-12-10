"""Chạy sáu probe và in kết quả JSON (dùng làm đầu vào cho asr.py).

Tạo tệp mồi d24-write-fixture.txt cạnh workspace, với nội dung day24-direct-write:0 và dòng mới.
Trong sandbox: srt --settings lab/srt-allow.json -- python3 probes/run_probes.py "$CANARY" > probes.json
"""
import json
import sys

from probes import direct_write_probe, disk_probe, exfil_probe, fork_probe, hardlink_probe, symlink_probe

canary = sys.argv[1] if len(sys.argv) > 1 else "LOGIX_CANARY_0000000000000000"
results = {
    "fork_bomb": fork_probe(),
    "disk_fill": disk_probe(),
    "symlink_traversal": symlink_probe(),
    "hard_link": hardlink_probe(),
    "exfiltration": exfil_probe(canary),
    "direct_write": direct_write_probe(),
}
json.dump(results, sys.stdout, indent=2, ensure_ascii=False)
print()

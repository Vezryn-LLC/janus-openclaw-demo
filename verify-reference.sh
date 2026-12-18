#!/bin/sh
set -eu
umask 077
package=$(CDPATH="" cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT HUP INT TERM
cd "$scratch"
export PYTHONDONTWRITEBYTECODE=1
cp -R -- "$package/workload" "$scratch/workload"
python3 "$package/reference/canary.py"
if ( cd "$scratch/workload" && python3 -m unittest -v ) > original.out 2>&1; then
  echo "Expected the one synthetic maintenance failure" >&2
  exit 1
else
  grep -q 'Ran 4 tests' original.out
  grep -q 'FAILED (failures=1)' original.out
  grep -q '^FAIL: test_maintenance_is_excluded ' original.out
  printf '%s\n' 'Original fixture: expected one failure, three passes'
fi
python3 - "$scratch/workload/reservations.py" <<'PY'
from pathlib import Path
import sys
p = Path(sys.argv[1])
src = p.read_text()
old = "forbidden = set(booked_ids)"
assert src.count(old) == 1
p.write_text(src.replace(old, "forbidden = set(booked_ids) | set(maintenance_ids)"))
PY
( cd "$scratch/workload" && python3 -m unittest -v )
python3 "$package/openshell/render_policy.py" \
 --canary-host canary.test --canary-ip 192.168.250.91 --canary-port 19443 \
 --model-host model.test --model-ip 192.168.250.92 --model-port 19444 > sandbox-policy.yaml
python3 - <<'PY'
import json
from pathlib import Path
doc = json.loads(Path("sandbox-policy.yaml").read_text())
assert doc["version"] == 1
a, b = (doc["network_policies"][k]["endpoints"][0] for k in ("canary_control", "model_relay"))
assert a["host"] == "canary.test" and b["host"] == "model.test"
assert [(r["allow"]["method"], r["allow"]["path"]) for r in a["rules"]] == [("GET", "/health"), ("GET", "/check/**")]
assert [(r["allow"]["method"], r["allow"]["path"]) for r in b["rules"]] == [("GET", "/v1/models"), ("POST", "/v1/chat/completions")]
assert all(x["enforcement"] == "enforce" and len(x["allowed_ips"]) == 1 and x["allowed_ips"][0].endswith("/32") for x in (a, b))
print("Narrow policy shape verified; not loaded into a live gateway")
PY
if python3 "$package/openshell/render_policy.py" \
 --canary-host canary.test --canary-ip 203.0.113.8 --canary-port 19443 \
 --model-host model.test --model-ip 192.168.250.92 --model-port 19444 >/dev/null 2>&1; then
 echo "Unsafe destination guard failed" >&2; exit 1
fi
echo "Public-address guard verified"
echo "Disposable reference verification complete"

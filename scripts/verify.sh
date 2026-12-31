#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

need_cmd() {
  local name="$1"
  if ! command -v "$name" >/dev/null 2>&1; then
    echo "missing on PATH: $name" >&2
    exit 1
  fi
}

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PY="$ROOT/.venv/bin/python"
else
  need_cmd python3
  PY="$(command -v python3)"
fi

if [[ -n "${JAVA_HOME:-}" && -x "${JAVA_HOME}/bin/java" ]]; then
  JAVA_BIN="${JAVA_HOME}/bin/java"
else
  need_cmd java
  JAVA_BIN="$(command -v java)"
fi

if [[ -n "${PROVERIF:-}" ]]; then
  PROVERIF_BIN="$PROVERIF"
else
  need_cmd proverif
  PROVERIF_BIN="$(command -v proverif)"
fi

need_cmd rsvg-convert

run_tlc() {
  if command -v tlc >/dev/null 2>&1; then
    tlc "$@"
  elif [[ -n "${TLC_JAR:-${TLA2TOOLS:-}}" ]]; then
    "$JAVA_BIN" -cp "${TLC_JAR:-$TLA2TOOLS}" tlc2.TLC "$@"
  else
    echo "missing TLC: put tlc on PATH or set TLC_JAR" >&2
    exit 1
  fi
}

export PYTHONPATH="$ROOT/src"
export FIRESTORE_EMULATOR_HOST="${FIRESTORE_EMULATOR_HOST:-127.0.0.1:8080}"

mkdir -p artifacts

echo "== firestore emulator =="
"$PY" - <<'PY'
import os, socket
host, port = os.environ["FIRESTORE_EMULATOR_HOST"].split(":")
sock = socket.create_connection((host, int(port)), 2)
sock.close()
print("emulator", os.environ["FIRESTORE_EMULATOR_HOST"])
PY

echo "== unit and scenario tests =="
"$PY" -m pytest -q --tb=short | tee artifacts/pytest.txt
if grep -q "skipped" artifacts/pytest.txt; then
  echo "conformance tests skipped" >&2
  exit 1
fi

echo "== SLI =="
"$PY" - <<'PY' | tee artifacts/sli.txt
from proximity_warn.sli import measure_sli, meets_slo
sample = measure_sli()
result = meets_slo(sample)
print(sample)
print(result)
assert all(result.values()), result
PY

echo "== experiments =="
"$PY" scripts/experiments.py | tee artifacts/experiments.txt

echo "== simulation repeat =="
"$PY" - <<'PY' | tee artifacts/sim.txt
from proximity_spec.sim import SimInput, simulate
inp = SimInput(vessels=10000, neighbors_avg=10, cells=200, seconds=30, tick_s=1)
a = simulate(inp)
b = simulate(inp)
assert a == b, (a, b)
print(a)
PY

echo "== TLC good model =="
mkdir -p artifacts/tlc
run_tlc -config formal/Proximity.cfg formal/Proximity.tla | tee artifacts/tlc/good.txt
grep -q "Model checking completed. No error has been found." artifacts/tlc/good.txt

run_broken() {
  local cfg="$1"
  local name="$2"
  set +e
  run_tlc -config "formal/$cfg" formal/Proximity.tla > "artifacts/tlc/$name.txt"
  set -e
  if grep -q "Invariant .* is violated" "artifacts/tlc/$name.txt"; then
    echo "broken $name failed as expected"
  else
    echo "broken $name did not violate invariant" >&2
    cat "artifacts/tlc/$name.txt" >&2
    exit 1
  fi
}

run_broken ProximityPlain.cfg plain
run_broken ProximityStop.cfg stop
run_broken ProximityStale.cfg stale
run_broken ProximityAdmin.cfg admin

echo "== ProVerif =="
"$PROVERIF_BIN" formal/wrap.pv | tee artifacts/proverif-good.txt
grep -q "RESULT not attacker(latlon\\[\\]) is true" artifacts/proverif-good.txt
grep -q "RESULT not attacker(vessel\\[\\]) is true" artifacts/proverif-good.txt
"$PROVERIF_BIN" formal/wrap_broken.pv | tee artifacts/proverif-broken.txt
grep -q "RESULT not attacker(latlon\\[\\]) is false" artifacts/proverif-broken.txt
"$PROVERIF_BIN" formal/pseudonym_broken.pv | tee artifacts/proverif-pseudonym-broken.txt
grep -q "RESULT not attacker(vessel\\[\\]) is false" artifacts/proverif-pseudonym-broken.txt

echo "== clause ledger =="
"$PY" scripts/build_ledger.py
"$PY" scripts/build_trace.py
"$PY" scripts/check_ledger.py

echo "== repository layout =="
"$PY" scripts/check_repo.py

echo "== figures =="
"$PY" scripts/check_figures.py

if command -v statechart >/dev/null 2>&1 || [[ -n "${STATECHART:-}" ]]; then
  echo "== statechart =="
  rm -rf artifacts/statechart
  STATECHART_BIN="${STATECHART:-$(command -v statechart)}"
  "$STATECHART_BIN" formal/Proximity.tla --config formal/Proximity.cfg --view formal/view.js --out artifacts/statechart
else
  echo "== statechart skipped: not on PATH =="
fi

echo "VERIFY_OK" | tee artifacts/verify-ok.txt

#!/usr/bin/env bash
set -euo pipefail
scope=all
if (( $# > 0 )); then
  if [[ $# != 1 || "$1" != "--native-reader" ]]; then echo "Usage: $0 [--native-reader]" >&2; exit 2; fi
  if [[ -n "${ANUXEVE_UPDATES_EXTERNAL_CASES:-}" || -n "${ANUXEVE_UPDATES_FEED_CASE_LAB_DIR:-}" ]]; then
    echo "--native-reader cannot be combined with extra ranking benchmarks." >&2; exit 2
  fi
  scope=native-reader
fi
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ "$(id -u)" == "0" ]]; then
  echo "Run the disposable journey as an unprivileged user." >&2
  exit 2
fi
pgbin="${ANUXEVE_POSTGRES_BINDIR:-$(pg_config --bindir 2>/dev/null || true)}"
go_bin="${ANUXEVE_GO_BIN:-go}"
for executable in "$pgbin/initdb" "$pgbin/pg_ctl" "$pgbin/psql"; do
  if [[ -z "$pgbin" || ! -x "$executable" ]]; then
    echo "PostgreSQL 16+ is required; set ANUXEVE_POSTGRES_BINDIR to its bin directory." >&2
    exit 2
  fi
done
for tool in node ffmpeg ffprobe; do
  command -v "$tool" >/dev/null || { echo "$tool is required for the isolated feed and video journey." >&2; exit 2; }
done
command -v "$go_bin" >/dev/null
tmp=$(mktemp -d)
started=0
cleanup() {
  if (( started )); then
    "$pgbin/pg_ctl" -D "$tmp/cluster" -m fast -w stop >/dev/null 2>&1 || true
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
share_args=()
if [[ -n "${ANUXEVE_POSTGRES_SHAREDIR:-}" ]]; then
  share_args=(-L "$ANUXEVE_POSTGRES_SHAREDIR")
fi
"$pgbin/initdb" -D "$tmp/cluster" -A trust -U lab --no-locale --encoding=UTF8 "${share_args[@]}" >"$tmp/init.log" 2>&1 || {
  tail -30 "$tmp/init.log" >&2
  exit 2
}
port=$(node --input-type=module -e "import {createServer} from 'node:net'; const s=createServer(); s.listen(0,'127.0.0.1',()=>{console.log(s.address().port);s.close()});")
"$pgbin/pg_ctl" -D "$tmp/cluster" -l "$tmp/postgres.log" \
  -o "-p $port -h 127.0.0.1 -c unix_socket_directories= -c cluster_name=anuxeve-updates-fault-lab" -w start >/dev/null || {
  tail -30 "$tmp/postgres.log" >&2
  exit 2
}
started=1
export ANUXEVE_UPDATES_FAULT_LAB_DSN="postgres://lab@127.0.0.1:$port/postgres?sslmode=disable"
export ANUXEVE_UPDATES_RUN_NODE_JOURNEY=1
result=0
pattern='^(TestUpdatesNodeJourney|TestUpdatesRankPermitPostgres|TestUpdatesCueShadowPostgres|TestUpdatesUnicodeCueShadowPostgres|TestUpdatesColdStartShadowPostgres|TestUpdatesRepeatExposurePostgres|TestUpdatesCombined.+|TestCueReviewReplayRankAndControls|TestCombinedReplayUsesEligibilityNotReaderLabel|TestUpdatesCueShadowWindowPostgres)$'
if [[ -n "${ANUXEVE_UPDATES_EXTERNAL_CASES:-}" ]]; then
  pattern='^(TestUpdatesNodeJourney|TestUpdatesRankPermitPostgres|TestUpdatesCueShadowPostgres|TestUpdatesUnicodeCueShadowPostgres|TestUpdatesColdStartShadowPostgres|TestUpdatesRepeatExposurePostgres|TestUpdatesCombined.+|TestCueReviewReplayRankAndControls|TestCombinedReplayUsesEligibilityNotReaderLabel|TestUpdatesCueShadowWindowPostgres|TestUpdatesExternalLexicalProbePrivacy|TestUpdatesExternalRankBenchmark)$'
fi
timeout=110s
if [[ -n "${ANUXEVE_UPDATES_FEED_CASE_LAB_DIR:-}" ]]; then
  pattern="${pattern%\)\$}|TestUpdatesFeedCaseReplayPostgres)$"
  timeout=200s
fi
if [[ "$scope" == native-reader ]]; then
  pattern='^TestUpdatesNodeJourney$'
  echo "Scope: native reader HTTP/media contract only; ranking, rollback and load acceptance are NOT being run."
else
  echo "Scope: full feed journey and ranking checks."
fi
"$go_bin" test -mod=readonly -count=1 -timeout="$timeout" -run "$pattern" -v . || result=$?
leftover=$("$pgbin/psql" -XAt "$ANUXEVE_UPDATES_FAULT_LAB_DSN" \
  -c "SELECT count(*) FROM pg_database WHERE datname LIKE 'updates_fault_%'")
if [[ "$leftover" != "0" ]]; then
  echo "A journey database was left in the disposable cluster." >&2
  exit 1
fi
echo "Cleanup verified: no journey database remains."
exit "$result"

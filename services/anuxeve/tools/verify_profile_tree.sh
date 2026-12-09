#!/usr/bin/env bash
# Offline, disposable, authenticated 127.0.0.1 only. Does not accept a DSN or locate a user database.
set -euo pipefail
here="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)"
service="$(cd "$here/.." && pwd -P)"
: "${TREE_PGBIN:?directory containing local PostgreSQL server and client binaries}"
: "${TREE_GOBIN:?directory containing Go 1.23 or later}"
if [[ $(id -u) -eq 0 ]]; then echo "requires an unprivileged account"; exit 2; fi
labwork="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
run="$(mktemp -d "$labwork/run.XXXXXXXX")"
[[ -d "$run" && "$run" == "$labwork"/run.* && ! -L "$run" ]] || exit 2
# This environment denies Unix-socket creation. Use ONLY password-authenticated loopback, never a supplied DSN.
port="$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1]); s.close()')"
secret="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
printf "%s\n" "$secret" > "$run/pg-password"; chmod 600 "$run/pg-password"
started=0
finish(){ status=$?; if [[ "$started" == 1 ]]; then "$TREE_PGBIN/pg_ctl" -D "$run/pgdata" -m fast -w stop >/dev/null || status=1; fi
 if [[ "$run" == "$labwork"/run.* && ! -L "$run" ]]; then
    rm -rf -- "$run"
 fi
 if [[ ! -e "$run" ]]; then echo "Private loopback PostgreSQL cluster and generated password removed."; else status=1; fi
 exit "$status"; }
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -m 700 "$run/gotemp"
args=(); if [[ -n "${TREE_PGSHARE:-}" ]]; then args=(-L "$TREE_PGSHARE"); fi
"$TREE_PGBIN/initdb" -D "$run/pgdata" --auth-local=reject --auth-host=scram-sha-256 --pwfile="$run/pg-password" -U lab --encoding=UTF8 --no-locale "${args[@]}" >"$run/init.log" 2>&1 || { tail -18 "$run/init.log";exit 2; }
"$TREE_PGBIN/pg_ctl" -D "$run/pgdata" -l "$run/postgres.log" -o "-h 127.0.0.1 -p $port -k '' -c cluster_name=anuxeve_tree_fixture" -w start >/dev/null || { tail -15 "$run/postgres.log";exit 2; }
started=1
export PGHOST=127.0.0.1 PGPORT="$port" PGUSER=lab PGDATABASE=postgres
unset PGHOSTADDR PGSERVICE PGSERVICEFILE PGPASSFILE PGOPTIONS DATABASE_URL
export PGPASSWORD="$secret"
"$TREE_PGBIN/createdb" tree_engine_disposable
export ANUXEVE_TREE_FIXTURE_DSN="host=127.0.0.1 port=$port user=lab dbname=tree_engine_disposable sslmode=disable"
export TREE_FIXTURE_PG_CTL="$TREE_PGBIN/pg_ctl" TREE_FIXTURE_DATA="$run/pgdata" TREE_FIXTURE_FRAME_JSON="$run/organ-frames.json"
export GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOTELEMETRY=off GOTMPDIR="$run/gotemp"
export GOCACHE="${TREE_GO_CACHE:-$run/go-cache}"
cd "$service"
"$TREE_GOBIN/go" test -mod=readonly -count=1 -timeout=140s -run '^TestProfileTree' -v .
if [[ -n "${TREE_EXPORT_DIR:-}" ]];then
  [[ -d "$TREE_EXPORT_DIR" && ! -e "$TREE_EXPORT_DIR/daily-organ-frames.json" ]] || exit 2
  (set -C; cat "$run/organ-frames.json" > "$TREE_EXPORT_DIR/daily-organ-frames.json")
  [[ -f "$run/synthetic-phenology-v2.json" && ! -e "$TREE_EXPORT_DIR/synthetic-phenology-v2.json" ]] || exit 2
  (set -C; cat "$run/synthetic-phenology-v2.json" > "$TREE_EXPORT_DIR/synthetic-phenology-v2.json")
fi
"$TREE_PGBIN/dropdb" tree_engine_disposable
res=$("$TREE_PGBIN/psql" -XAt -c "SELECT count(*) FROM pg_database WHERE datname='tree_engine_disposable'")
[[ "$res" == 0 ]] || { echo 'Database cleanup failed'; exit 1; }
echo "Confirmed: disposable database no longer exists."

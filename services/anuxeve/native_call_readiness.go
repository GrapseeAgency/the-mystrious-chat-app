package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"io"
	"os"
	"time"
)

type nativeCallReadiness struct {
	Version            int                 `json:"version"`
	TURNReady          bool                `json:"turnConfigurationReady"`
	SignalingReady     bool                `json:"signalingSchemaReady"`
	DirectExpiry       bool                `json:"directCallExpiryWorkerReady"`
	LocalReady         bool                `json:"localReady"`
	Blockers           []string            `json:"localBlockers"`
	Push               nativePushReadiness `json:"push"`
	ExternalNotChecked []string            `json:"externalNotChecked"`
}

func writeNativeCallReadiness(output io.Writer) bool {
	r := nativeCallReadiness{
		Version: 1, Blockers: []string{},
		ExternalNotChecked: []string{
			"TURN DNS, network reachability and TLS",
			"relay authentication and media between devices",
			"deployment and rollout approval",
		},
	}
	_, _, issue := checkedTurnConfig()
	r.TURNReady = issue == ""
	if issue != "" {
		r.Blockers = append(r.Blockers, issue)
	}
	r.SignalingReady, r.DirectExpiry, issue = checkNativeCallSchema()
	if issue != "" {
		r.Blockers = append(r.Blockers, issue)
	} else {
		if !r.SignalingReady {
			r.Blockers = append(r.Blockers, "required_call_signaling_schema")
		}
		if !r.DirectExpiry {
			r.Blockers = append(r.Blockers, "required_native_direct_call_expiry_index")
		}
	}
	r.Push = collectNativePushReadiness()
	r.LocalReady = r.TURNReady && r.SignalingReady && r.DirectExpiry && r.Push.LocalReady
	e := json.NewEncoder(output)
	e.SetIndent("", "  ")
	return e.Encode(r) == nil && r.LocalReady
}

func checkNativeCallSchema() (signaling, directExpiry bool, issue string) {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		return false, false, "database_configuration"
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		return false, false, "database_configuration"
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true})
	if err != nil {
		return false, false, "database_readonly_unavailable"
	}
	defer tx.Rollback()
	// Catalog inspection only: no user rows, relay allocations or provider calls.
	err = tx.QueryRowContext(ctx, `SELECT NOT EXISTS (
  SELECT 1 FROM (VALUES ('direct_calls','native_caller_session'),('direct_calls','native_callee_session'),
   ('direct_calls','caller_seen_at'),('direct_calls','callee_seen_at'),('direct_calls','answered_at'),
   ('native_call_signals','payload'),('native_call_signals','expires_at'),
   ('native_group_calls','ring_version'),('native_group_calls','ring_until'),('native_group_calls','ring_by'),
   ('native_group_call_members','attempt_id'),('native_group_call_members','seen_at'),('native_group_call_members','session_hash'),
   ('native_group_call_signals','sender_attempt'),('native_group_call_signals','recipient_attempt'),
   ('native_group_call_attempts','canceled'),('account_events','account_id')) required(relation_name,column_name)
  WHERE NOT EXISTS (SELECT 1 FROM pg_attribute a
   WHERE a.attrelid=to_regclass(required.relation_name) AND a.attname::text=required.column_name
   AND a.attnum>0 AND NOT a.attisdropped))
 AND EXISTS (SELECT 1 FROM pg_trigger t WHERE t.tgrelid=to_regclass('direct_calls')
  AND t.tgname='anuxeve_call_events' AND t.tgenabled IN ('O','A') AND NOT t.tgisinternal),
 EXISTS (SELECT 1 FROM pg_index WHERE indexrelid=to_regclass('native_direct_calls_live_expiry_idx')
  AND indrelid=to_regclass('direct_calls') AND indisvalid)`).Scan(&signaling, &directExpiry)
	if err != nil {
		return false, false, "call_schema_read_unavailable"
	}
	return signaling, directExpiry, ""
}

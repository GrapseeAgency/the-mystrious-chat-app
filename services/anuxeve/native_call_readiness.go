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
	GroupExpiry        bool                `json:"groupCallExpiryWorkerReady"`
	GroupHistory       bool                `json:"groupCallHistoryReady"`
	RingQueues         bool                `json:"callRingQueuesReady"`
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
	schema, issue := checkNativeCallSchema()
	r.SignalingReady, r.DirectExpiry = schema.signaling, schema.directExpiry
	r.GroupExpiry, r.GroupHistory, r.RingQueues = schema.groupExpiry, schema.groupHistory, schema.ringQueues
	if issue != "" {
		r.Blockers = append(r.Blockers, issue)
	} else {
		if !r.SignalingReady {
			r.Blockers = append(r.Blockers, "required_call_signaling_schema")
		}
		if !r.DirectExpiry {
			r.Blockers = append(r.Blockers, "required_native_direct_call_expiry_index")
		}
		if !r.GroupExpiry {
			r.Blockers = append(r.Blockers, "required_native_group_call_expiry_indexes")
		}
		if !r.GroupHistory {
			r.Blockers = append(r.Blockers, "required_native_group_call_history_schema")
		}
		if !r.RingQueues {
			r.Blockers = append(r.Blockers, "required_native_call_ring_queue_schema")
		}
	}
	r.Push = collectNativePushReadiness()
	r.LocalReady = r.TURNReady && r.SignalingReady && r.DirectExpiry && r.GroupExpiry &&
		r.GroupHistory && r.RingQueues && r.Push.LocalReady
	e := json.NewEncoder(output)
	e.SetIndent("", "  ")
	return e.Encode(r) == nil && r.LocalReady
}

type nativeCallSchemaReadiness struct {
	signaling, directExpiry, groupExpiry, groupHistory, ringQueues bool
}

func checkNativeCallSchema() (result nativeCallSchemaReadiness, issue string) {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		return result, "database_configuration"
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		return result, "database_configuration"
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true})
	if err != nil {
		return result, "database_readonly_unavailable"
	}
	defer tx.Rollback()
	// Catalog inspection only: no user rows, relay allocations or provider calls.
	err = tx.QueryRowContext(ctx, `WITH indexes AS (
 SELECT indexrelid,indrelid FROM pg_index WHERE indisvalid AND indisready AND indislive
), active_triggers AS (
 SELECT tgrelid,tgname,tgfoid FROM pg_trigger WHERE tgenabled IN ('O','A') AND NOT tgisinternal
)
SELECT NOT EXISTS (
  SELECT 1 FROM (VALUES ('direct_calls','native_caller_session'),('direct_calls','native_callee_session'),
   ('direct_calls','caller_seen_at'),('direct_calls','callee_seen_at'),('direct_calls','answered_at'),
   ('native_call_signals','payload'),('native_call_signals','expires_at'),
   ('native_group_calls','expires_at'),('native_group_calls','ring_version'),('native_group_calls','ring_until'),('native_group_calls','ring_by'),
   ('native_group_call_members','attempt_id'),('native_group_call_members','seen_at'),('native_group_call_members','session_hash'),
   ('native_group_call_signals','sender_attempt'),('native_group_call_signals','recipient_attempt'),
   ('native_group_call_signals','expires_at'),('native_group_call_signals','payload'),
   ('native_group_call_attempts','expires_at'),
   ('native_group_call_attempts','canceled'),('account_events','account_id')) required(relation_name,column_name)
  WHERE NOT EXISTS (SELECT 1 FROM pg_attribute a
   WHERE a.attrelid=to_regclass(required.relation_name) AND a.attname::text=required.column_name
   AND a.attnum>0 AND NOT a.attisdropped))
 AND EXISTS (SELECT 1 FROM active_triggers t WHERE t.tgrelid=to_regclass('direct_calls')
  AND t.tgname='anuxeve_call_events' AND t.tgfoid=to_regprocedure('anuxeve_call_event()')),
 EXISTS (SELECT 1 FROM indexes WHERE indexrelid=to_regclass('native_direct_calls_live_expiry_idx')
  AND indrelid=to_regclass('direct_calls')),
 NOT EXISTS (SELECT 1 FROM (VALUES
  ('native_group_calls','native_group_call_expiry_idx'),
  ('native_group_call_attempts','native_group_call_attempt_expiry_idx'),
  ('native_group_call_signals','native_group_call_signal_expiry_idx')
 ) required(relation_name,index_name) WHERE NOT EXISTS (SELECT 1 FROM indexes
  WHERE indexrelid=to_regclass(required.index_name) AND indrelid=to_regclass(required.relation_name))),
 NOT EXISTS (SELECT 1 FROM unnest(ARRAY['account_id','call_id','room_id','kind','joined_at']) required(column_name)
  WHERE NOT EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid=to_regclass('native_group_call_history')
   AND a.attname::text=required.column_name AND a.attnum>0 AND NOT a.attisdropped))
 AND EXISTS (SELECT 1 FROM active_triggers t WHERE t.tgrelid=to_regclass('native_group_call_members')
  AND t.tgname='anuxeve_record_group_call_admission' AND t.tgfoid=to_regprocedure('anuxeve_record_group_call_admission()'))
 AND NOT EXISTS (SELECT 1 FROM unnest(ARRAY['native_group_call_history_account_idx','native_group_call_history_expiry_idx']) required(index_name)
  WHERE NOT EXISTS (SELECT 1 FROM indexes WHERE indexrelid=to_regclass(required.index_name)
   AND indrelid=to_regclass('native_group_call_history'))),
 NOT EXISTS (SELECT 1 FROM (VALUES
  ('native_direct_ring_push_outbox','native_direct_ring_push_expiry_idx'),
  ('native_direct_ring_push_outbox','native_direct_ring_push_ready_idx'),
  ('native_group_ring_push_outbox','native_group_ring_push_expiry_idx'),
  ('native_group_ring_push_outbox','native_group_ring_push_ready_idx')
 ) q(relation_name,index_name) WHERE NOT EXISTS (SELECT 1 FROM indexes
  WHERE indexrelid=to_regclass(q.index_name) AND indrelid=to_regclass(q.relation_name))
  OR EXISTS (SELECT 1 FROM unnest(ARRAY['call_id','device_id','device_revision','expires_at','attempts','next_attempt_at']) required(column_name)
   WHERE NOT EXISTS (SELECT 1 FROM pg_attribute a WHERE a.attrelid=to_regclass(q.relation_name)
    AND a.attname::text=required.column_name AND a.attnum>0 AND NOT a.attisdropped)))`).Scan(
		&result.signaling, &result.directExpiry, &result.groupExpiry, &result.groupHistory, &result.ringQueues,
	)
	if err != nil {
		return nativeCallSchemaReadiness{}, "call_schema_read_unavailable"
	}
	return result, ""
}

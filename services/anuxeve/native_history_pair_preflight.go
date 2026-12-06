package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"os"
	"time"
	"unicode/utf8"
)

const historyPairBatchSize = 250

type historyReviewedPair struct {
	Low           string `json:"low"`
	High          string `json:"high"`
	SourceBlocked bool   `json:"source_blocked"`
}

type nativeHistoryPairPreflight struct {
	Version                   int    `json:"version"`
	Status                    string `json:"status"`
	Problem                   string `json:"problem,omitempty"`
	ScopeDigestsMatched       bool   `json:"scopeDigestsMatched"`
	TargetDatabaseNameMatched bool   `json:"targetDatabaseNameMatched"`
	TargetPairsChecked        bool   `json:"targetPairsChecked"`
	Pairs                     int64  `json:"pairs"`
	ClearPairs                int64  `json:"clearPairs"`
	PairsWithBlockers         int64  `json:"pairsWithBlockers"`
	MissingAccountPairs       int64  `json:"missingAccountPairs"`
	AccountDeletionPairs      int64  `json:"accountDeletionPairs"`
	SourceBlockedPairs        int64  `json:"sourceBlockedPairs"`
	TargetBlockedPairs        int64  `json:"targetBlockedPairs"`
	ActiveRoomCollisions      int64  `json:"activeRoomCollisions"`
	RetiredRoomConflicts       int64  `json:"retiredRoomConflicts"`
	WithoutCurrentAcceptance  int64  `json:"withoutCurrentAcceptance"`
	VerifiedAccountOwnership  bool   `json:"verifiedAccountOwnership"`
	MessageConflictsChecked   bool   `json:"messageConflictsChecked"`
	ImportAuthorized          bool   `json:"importAuthorized"`
}

func readReviewedHistoryPairs(input io.Reader, snapshotDigest, mapDigest, pairDigest string) ([]historyReviewedPair, error) {
	if !historyFileDigest.MatchString(snapshotDigest) || !historyFileDigest.MatchString(mapDigest) ||
		!historyFileDigest.MatchString(pairDigest) {
		return nil, errors.New("reviewed_pair_digests_required")
	}
	raw, err := io.ReadAll(io.LimitReader(input, historyMapMaxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > historyMapMaxBytes || !utf8.Valid(raw) {
		return nil, errors.New("invalid_pair_plan_input")
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != pairDigest {
		return nil, errors.New("reviewed_pair_plan_digest_mismatch")
	}
	doc, err := historyMapObject(raw, "version", "snapshot_sha256", "owner_map_sha256", "pairs")
	if err != nil {
		return nil, errors.New("invalid_pair_plan_shape")
	}
	var version int
	var snapshot, owners string
	if json.Unmarshal(doc["version"], &version) != nil || version != 1 ||
		json.Unmarshal(doc["snapshot_sha256"], &snapshot) != nil || snapshot != snapshotDigest ||
		json.Unmarshal(doc["owner_map_sha256"], &owners) != nil || owners != mapDigest {
		return nil, errors.New("pair_plan_scope_mismatch")
	}
	var items []json.RawMessage
	if json.Unmarshal(doc["pairs"], &items) != nil || len(items) == 0 || len(items) > 250_000 {
		return nil, errors.New("pair_plan_size_invalid")
	}
	pairs := make([]historyReviewedPair, 0, len(items))
	for _, item := range items {
		fields, err := historyMapObject(item, "low_account_id", "high_account_id", "source_blocked")
		if err != nil {
			return nil, errors.New("invalid_pair_entry")
		}
		var pair historyReviewedPair
		blocked := bytes.TrimSpace(fields["source_blocked"])
		if json.Unmarshal(fields["low_account_id"], &pair.Low) != nil || !historyTargetAccountID.MatchString(pair.Low) ||
			json.Unmarshal(fields["high_account_id"], &pair.High) != nil || !historyTargetAccountID.MatchString(pair.High) ||
			pair.Low >= pair.High || (!bytes.Equal(blocked, []byte("false")) && !bytes.Equal(blocked, []byte("true"))) {
			return nil, errors.New("invalid_pair_entry")
		}
		pair.SourceBlocked = bytes.Equal(blocked, []byte("true"))
		if i := len(pairs) - 1; i >= 0 {
			last := pairs[i]
			if pair.Low < last.Low || pair.Low == last.Low && pair.High <= last.High {
				return nil, errors.New("pairs_not_unique_or_canonical")
			}
		}
		pairs = append(pairs, pair)
	}
	return pairs, nil
}

// Categories may overlap. "Clear" means only that none of these exact
// pair-level blockers were observed. A retired room is distinct from an
// active collision, and is never an invitation to recreate the room.
const historyPairTargetSQL = `
 WITH nominated AS (
  SELECT * FROM jsonb_to_recordset($1::jsonb) AS p(low text,high text,source_blocked boolean)
 ), statuses AS (
  SELECT p.source_blocked,
   lo.id IS NULL OR hi.id IS NULL AS missing,
   dlo.owner_id IS NOT NULL OR dhi.owner_id IS NOT NULL AS deleting,
   EXISTS(SELECT 1 FROM blocks b
    WHERE (b.blocker=p.low AND b.blocked=p.high) OR (b.blocker=p.high AND b.blocked=p.low)) AS blocked,
   EXISTS(SELECT 1 FROM rooms r
    WHERE r.low_id=p.low AND r.high_id=p.high AND r.group_name IS NULL AND r.retired_at IS NULL) AS active_room,
   EXISTS(SELECT 1 FROM rooms r
    WHERE r.low_id=p.low AND r.high_id=p.high AND r.group_name IS NULL AND r.retired_at IS NOT NULL) AS retired_room,
   NOT EXISTS(SELECT 1 FROM connections c WHERE c.low_id=p.low AND c.high_id=p.high AND c.state='accepted') AS no_acceptance
  FROM nominated p
  LEFT JOIN accounts lo ON lo.id=p.low
  LEFT JOIN accounts hi ON hi.id=p.high
  LEFT JOIN native_account_deletion_requests dlo ON dlo.owner_id=lo.id
  LEFT JOIN native_account_deletion_requests dhi ON dhi.owner_id=hi.id
 )
 SELECT count(*),count(*) FILTER (WHERE NOT (source_blocked OR missing OR deleting
  OR blocked OR active_room OR retired_room OR no_acceptance)),
 count(*) FILTER (WHERE missing),count(*) FILTER (WHERE deleting),count(*) FILTER (WHERE source_blocked),
 count(*) FILTER (WHERE blocked),count(*) FILTER (WHERE active_room),count(*) FILTER (WHERE retired_room),
 count(*) FILTER (WHERE no_acceptance) FROM statuses`

func inspectNativeHistoryPairs(ctx context.Context, db *sql.DB, name string, pairs []historyReviewedPair,
	report nativeHistoryPairPreflight) nativeHistoryPairPreflight {
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		report.Problem = "readonly_target_unavailable"
		return report
	}
	defer tx.Rollback()
	var expected, readOnly bool
	err = tx.QueryRowContext(ctx, `SELECT current_database()=$1,current_setting('transaction_read_only')='on'`, name).
		Scan(&expected, &readOnly)
	if err != nil || !readOnly {
		report.Problem = "readonly_target_unavailable"
		return report
	}
	if !expected {
		report.Problem = "destination_database_name_mismatch"
		return report
	}
	report.TargetDatabaseNameMatched = true
	var schema bool
	if err := tx.QueryRowContext(ctx, historyTargetSchemaSQL).Scan(&schema); err != nil || !schema {
		report.Problem = "destination_history_schema_unavailable"
		return report
	}

	var totals [9]int64
	for start := 0; start < len(pairs); start += historyPairBatchSize {
		end := min(start+historyPairBatchSize, len(pairs))
		chunk, err := json.Marshal(pairs[start:end])
		if err != nil {
			report.Problem = "target_pairs_unconfirmed"
			return report
		}
		var found [9]int64
		err = tx.QueryRowContext(ctx, historyPairTargetSQL, string(chunk)).
			Scan(&found[0], &found[1], &found[2], &found[3], &found[4], &found[5], &found[6], &found[7], &found[8])
		if err != nil || found[0] != int64(end-start) || found[1] > found[0] {
			report.Problem = "target_pairs_unconfirmed"
			return report
		}
		for i, count := range found {
			totals[i] += count
		}
	}
	if err := tx.Commit(); err != nil {
		report.Problem = "target_pairs_unconfirmed"
		return report
	}
	report.TargetPairsChecked = true
	report.ClearPairs, report.PairsWithBlockers = totals[1], totals[0]-totals[1]
	report.MissingAccountPairs, report.AccountDeletionPairs = totals[2], totals[3]
	report.SourceBlockedPairs, report.TargetBlockedPairs = totals[4], totals[5]
	report.ActiveRoomCollisions, report.RetiredRoomConflicts = totals[6], totals[7]
	report.WithoutCurrentAcceptance = totals[8]
	report.Status = "target_pairs_clear_in_snapshot"
	if report.PairsWithBlockers > 0 {
		report.Status = "target_pair_blockers"
	}
	return report
}

func writeNativeHistoryPairPreflight(input io.Reader, output io.Writer) int {
	report := nativeHistoryPairPreflight{Version: 1, Status: "not_checked"}
	pairs, err := readReviewedHistoryPairs(input, os.Getenv("ANUXEVE_HISTORY_SOURCE_SHA256"),
		os.Getenv("ANUXEVE_HISTORY_OWNER_MAP_SHA256"), os.Getenv("ANUXEVE_HISTORY_PAIR_PLAN_SHA256"))
	exit := 1
	if err != nil {
		report.Problem, exit = err.Error(), 2 // only enumerated input diagnostics
	} else {
		report.ScopeDigestsMatched, report.Pairs = true, int64(len(pairs))
		dsn, name := os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE_URL"), os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE")
		if !explicitHistoryTarget(dsn, name) {
			report.Problem = "explicit_destination_required"
		} else if db, err := sql.Open("pgx", dsn); err != nil {
			report.Problem = "destination_configuration_unavailable"
		} else {
			defer db.Close()
			db.SetMaxOpenConns(1)
			ctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
			defer cancel()
			report = inspectNativeHistoryPairs(ctx, db, name, pairs, report)
			if report.Status == "target_pairs_clear_in_snapshot" {
				exit = 0
			}
		}
	}
	if err := json.NewEncoder(output).Encode(report); err != nil {
		return 1
	}
	return exit
}

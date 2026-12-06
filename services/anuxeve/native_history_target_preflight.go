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
	"net/url"
	"os"
	"regexp"
	"time"
	"unicode/utf8"
)

const historyMapMaxBytes = 32 * 1024 * 1024
const historyTargetBatchSize = 500

var historyTargetAccountID = regexp.MustCompile(`^[0-9a-f]{32}$`)
var historyLegacyAccountID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,128}$`)
var historyFileDigest = regexp.MustCompile(`^[0-9a-f]{64}$`)

type nativeHistoryTargetPreflight struct {
	Version                   int    `json:"version"`
	Status                    string `json:"status"`
	Problem                   string `json:"problem,omitempty"`
	ScopeDigestsMatched       bool   `json:"scopeDigestsMatched"`
	TargetDatabaseNameMatched bool   `json:"targetDatabaseNameMatched"`
	TargetHistorySchemaSeen   bool   `json:"targetHistorySchemaSeen"`
	TargetAccountsChecked     bool   `json:"targetAccountsChecked"`
	MappedAccounts            int64  `json:"mappedAccounts"`
	EligibleAccounts          int64  `json:"eligibleAccounts"`
	MissingAccounts           int64  `json:"missingAccounts"`
	PendingDeletion           int64  `json:"pendingDeletion"`
	DeletionInProgress        int64  `json:"deletionInProgress"`
	SourceCoverageChecked     bool   `json:"sourceCoverageChecked"`
	VerifiedAccountOwnership  bool   `json:"verifiedAccountOwnership"`
	ImportAuthorized          bool   `json:"importAuthorized"`
}

// Validate the exact object shape, including duplicate properties. Go's
// usual JSON object decoder would silently accept the last duplicate.
func historyMapObject(raw []byte, fields ...string) (map[string]json.RawMessage, error) {
	d := json.NewDecoder(bytes.NewReader(raw))
	bad := errors.New("invalid_mapping_shape")
	open, err := d.Token()
	if err != nil || open != json.Delim('{') {
		return nil, bad
	}
	allowed := make(map[string]bool, len(fields))
	for _, key := range fields {
		allowed[key] = true
	}
	out := make(map[string]json.RawMessage, len(fields))
	for d.More() {
		token, err := d.Token()
		key, ok := token.(string)
		if err != nil || !ok || !allowed[key] || out[key] != nil {
			return nil, bad
		}
		var value json.RawMessage
		if err := d.Decode(&value); err != nil {
			return nil, bad
		}
		out[key] = value
	}
	close, err := d.Token()
	if err != nil || close != json.Delim('}') || len(out) != len(fields) || d.Decode(new(any)) != io.EOF {
		return nil, bad
	}
	return out, nil
}

func historyMapTargets(input io.Reader, sourceDigest, mapDigest string) ([]string, error) {
	if !historyFileDigest.MatchString(sourceDigest) || !historyFileDigest.MatchString(mapDigest) {
		return nil, errors.New("reviewed_digests_required")
	}
	raw, err := io.ReadAll(io.LimitReader(input, historyMapMaxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > historyMapMaxBytes {
		return nil, errors.New("mapping_input_unavailable_or_oversize")
	}
	if !utf8.Valid(raw) {
		return nil, errors.New("invalid_mapping_encoding")
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != mapDigest {
		return nil, errors.New("reviewed_mapping_digest_mismatch")
	}
	doc, err := historyMapObject(raw, "version", "snapshot_sha256", "accounts")
	if err != nil {
		return nil, err
	}
	var version int
	var snapshot string
	if json.Unmarshal(doc["version"], &version) != nil || version != 1 ||
		json.Unmarshal(doc["snapshot_sha256"], &snapshot) != nil {
		return nil, errors.New("unsupported_mapping_version")
	}
	if snapshot != sourceDigest {
		return nil, errors.New("source_snapshot_mismatch")
	}
	var items []json.RawMessage
	if err := json.Unmarshal(doc["accounts"], &items); err != nil || len(items) == 0 {
		return nil, errors.New("mapping_accounts_missing")
	}
	legacy, targets := make(map[string]bool, len(items)), make(map[string]bool, len(items))
	ids := make([]string, 0, len(items))
	for _, item := range items {
		fields, err := historyMapObject(item, "legacy_id", "go_account_id")
		if err != nil {
			return nil, err
		}
		var source, target string
		if json.Unmarshal(fields["legacy_id"], &source) != nil || !historyLegacyAccountID.MatchString(source) ||
			json.Unmarshal(fields["go_account_id"], &target) != nil || !historyTargetAccountID.MatchString(target) {
			return nil, errors.New("invalid_mapping_account_id")
		}
		if legacy[source] || targets[target] {
			return nil, errors.New("mapping_not_one_to_one")
		}
		legacy[source], targets[target] = true, true
		ids = append(ids, target)
	}
	return ids, nil
}

const historyTargetSchemaSQL = `SELECT
 to_regclass('accounts') IS NOT NULL AND to_regclass('rooms') IS NOT NULL
 AND to_regclass('messages') IS NOT NULL AND to_regclass('native_group_members') IS NOT NULL
 AND to_regclass('message_media') IS NOT NULL AND to_regclass('message_observations') IS NOT NULL
 AND (SELECT count(*) FROM pg_attribute WHERE attrelid=to_regclass('messages') AND attnum>0 AND NOT attisdropped
  AND attname IN ('native_parent_id','deleted_at','expires_at','native_view_once','native_account_erased_at'))=5
 AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('rooms') AND attnum>0 AND NOT attisdropped
  AND attname='retired_at')
 AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('native_account_deletion_requests')
  AND attnum>0 AND NOT attisdropped AND attname='processing_started_at')`

// Read only approved destination IDs. No account profile, credentials, or
// chat history are fetched. If the snapshot fails, publish no partial totals.
func inspectNativeHistoryTarget(ctx context.Context, db *sql.DB, name string, ids []string,
	report nativeHistoryTargetPreflight) nativeHistoryTargetPreflight {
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
	report.TargetHistorySchemaSeen = true

	var eligible, missing, pending, processing int64
	for start := 0; start < len(ids); start += historyTargetBatchSize {
		end := min(len(ids), start+historyTargetBatchSize)
		chunk, err := json.Marshal(ids[start:end])
		if err != nil {
			report.Problem = "target_accounts_unconfirmed"
			return report
		}
		var e, m, p, r int64
		err = tx.QueryRowContext(ctx, `SELECT
 count(*) FILTER (WHERE a.id IS NOT NULL AND er.owner_id IS NULL),
 count(*) FILTER (WHERE a.id IS NULL),
 count(*) FILTER (WHERE a.id IS NOT NULL AND er.owner_id IS NOT NULL AND er.processing_started_at IS NULL),
 count(*) FILTER (WHERE a.id IS NOT NULL AND er.processing_started_at IS NOT NULL)
 FROM jsonb_array_elements_text($1::jsonb) AS requested(id)
 LEFT JOIN accounts a ON a.id=requested.id
 LEFT JOIN native_account_deletion_requests er ON er.owner_id=a.id`, string(chunk)).Scan(&e, &m, &p, &r)
		if err != nil || e+m+p+r != int64(end-start) {
			report.Problem = "target_accounts_unconfirmed"
			return report
		}
		eligible, missing, pending, processing = eligible+e, missing+m, pending+p, processing+r
	}
	if err := tx.Commit(); err != nil {
		report.Problem = "target_accounts_unconfirmed"
		return report
	}
	report.TargetAccountsChecked = true
	report.EligibleAccounts, report.MissingAccounts = eligible, missing
	report.PendingDeletion, report.DeletionInProgress = pending, processing
	report.Status = "target_accounts_clear_in_snapshot"
	if missing+pending+processing > 0 {
		report.Status = "target_account_blockers"
	}
	return report
}

func explicitHistoryTarget(dsn, database string) bool {
	if database == "" || os.Getenv("PGSERVICE") != "" || os.Getenv("PGHOSTADDR") != "" {
		return false
	}
	parsed, err := url.Parse(dsn)
	if err != nil || (parsed.Scheme != "postgres" && parsed.Scheme != "postgresql") ||
		parsed.Hostname() == "" || parsed.User == nil || parsed.User.Username() == "" ||
		parsed.Path != "/"+database || parsed.Fragment != "" {
		return false
	}
	query, err := url.ParseQuery(parsed.RawQuery)
	if err != nil {
		return false
	}
	// Connection parameters must not replace the selected host/database
	// or load an ambient libpq service definition.
	for key, values := range query {
		if len(values) != 1 {
			return false
		}
		switch key {
		case "sslmode", "sslrootcert", "sslcert", "sslkey", "connect_timeout", "application_name":
		default:
			return false
		}
	}
	return true
}

// No listener, workers, credentials from the ordinary app configuration,
// or schema/import writes. The exact reviewed owner map is read from stdin.
func writeNativeHistoryTargetPreflight(input io.Reader, output io.Writer) int {
	report := nativeHistoryTargetPreflight{Version: 1, Status: "not_checked"}
	ids, err := historyMapTargets(input, os.Getenv("ANUXEVE_HISTORY_SOURCE_SHA256"), os.Getenv("ANUXEVE_HISTORY_OWNER_MAP_SHA256"))
	exit := 1
	if err != nil {
		report.Problem = err.Error() // only enumerated input diagnostics
		exit = 2
	} else {
		report.ScopeDigestsMatched = true
		report.MappedAccounts = int64(len(ids))
		dsn := os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE_URL")
		name := os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE")
		if !explicitHistoryTarget(dsn, name) {
			report.Problem = "explicit_destination_required"
		} else if db, err := sql.Open("pgx", dsn); err != nil {
			report.Problem = "destination_configuration_unavailable"
		} else {
			defer db.Close()
			db.SetMaxOpenConns(1)
			ctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
			defer cancel()
			report = inspectNativeHistoryTarget(ctx, db, name, ids, report)
			if report.Status == "target_accounts_clear_in_snapshot" {
				exit = 0
			}
		}
	}
	if err := json.NewEncoder(output).Encode(report); err != nil {
		return 1
	}
	return exit
}

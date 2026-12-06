package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"io"
	"os"
	"path/filepath"
	"syscall"
	"time"
	"unicode/utf8"
)

type historyGroupMessageKey struct {
	Room        string `json:"room_id"`
	Message     string `json:"message_id"`
	Sender      string `json:"sender_id"`
	Client      string `json:"client_id"`
	SourceOrder int    `json:"source_order"`
}

type historyGroupMessageReport struct {
	Version                int    `json:"version"`
	Status                 string `json:"status"`
	Problem                string `json:"problem,omitempty"`
	ScopesMatched          bool   `json:"reviewedScopesMatched"`
	TargetChecked          bool   `json:"targetChecked"`
	AudienceGuardSeen      bool   `json:"audienceGuardSchemaSeen"`
	ArchiveTextGuardSeen   bool   `json:"archiveTextGuardSchemaSeen"`
	Groups                 int64  `json:"groups"`
	GroupsWithBlockers     int64  `json:"groupsWithBlockers"`
	UnavailableGroups      int64  `json:"groupsWithUnavailableAccounts"`
	BlockedGroups          int64  `json:"groupsWithTargetBlocks"`
	ExistingRooms          int64  `json:"groupsWithExistingRoomKeys"`
	RetiredRooms           int64  `json:"groupsWithRetiredRoomKeys"`
	Messages               int64  `json:"messages"`
	MessageIDCollisions    int64  `json:"messageIdCollisions"`
	ClientIDCollisions     int64  `json:"clientIdCollisions"`
	MessagesConflicting    int64  `json:"messagesWithKeyCollisions"`
	ArchiveIDCollisions    int64  `json:"archiveMessageIdCollisions"`
	ArchiveOrderCollisions int64  `json:"archiveSourceOrderCollisions"`
	ImportAuthorized       bool   `json:"importAuthorized"`
}

func readReviewedHistoryGroupMessages(input io.Reader, snapshot, owners, namespace, rosterDigest, digest string,
	roster []historyGroupCandidate) ([]historyGroupMessageKey, []historyGroupCandidate, error) {
	if !historyFileDigest.MatchString(digest) {
		return nil, nil, errors.New("reviewed_group_message_digest_required")
	}
	raw, err := io.ReadAll(io.LimitReader(input, historyMapMaxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > historyMapMaxBytes || !utf8.Valid(raw) {
		return nil, nil, errors.New("invalid_group_message_plan_input")
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != digest {
		return nil, nil, errors.New("reviewed_group_message_digest_mismatch")
	}
	doc, err := historyMapObject(raw, "version", "snapshot_sha256", "owner_map_sha256", "source_namespace", "group_roster_plan_sha256", "messages")
	if err != nil {
		return nil, nil, errors.New("invalid_group_message_plan_shape")
	}
	var version int
	if json.Unmarshal(doc["version"], &version) != nil || version != 1 {
		return nil, nil, errors.New("invalid_group_message_plan_version")
	}
	for key, want := range map[string]string{
		"snapshot_sha256": snapshot, "owner_map_sha256": owners, "source_namespace": namespace, "group_roster_plan_sha256": rosterDigest,
	} {
		var value string
		if json.Unmarshal(doc[key], &value) != nil || value != want {
			return nil, nil, errors.New("group_message_plan_scope_mismatch")
		}
	}
	var rows []json.RawMessage
	if json.Unmarshal(doc["messages"], &rows) != nil || len(rows) < 1 || len(rows) > historyMessageScopeMax {
		return nil, nil, errors.New("invalid_group_message_plan_size")
	}
	authors := make(map[string]map[string]bool, len(roster))
	for _, group := range roster {
		authors[group.Room] = make(map[string]bool, len(group.Members))
		for _, entry := range group.Members {
			authors[group.Room][entry.Account] = true
		}
	}
	ranks := map[string]map[int]bool{}
	lastByRoom := map[string]int{}
	clientIDs := make(map[string]bool, len(rows))
	result := make([]historyGroupMessageKey, 0, len(rows))
	previous := ""
	for _, rawRow := range rows {
		row, err := historyMapObject(rawRow, "room_id", "message_id", "sender_id", "client_id", "source_order")
		var key historyGroupMessageKey
		var rank int
		if err != nil || json.Unmarshal(row["room_id"], &key.Room) != nil ||
			json.Unmarshal(row["message_id"], &key.Message) != nil || json.Unmarshal(row["sender_id"], &key.Sender) != nil ||
			json.Unmarshal(row["client_id"], &key.Client) != nil || json.Unmarshal(row["source_order"], &rank) != nil ||
			!authors[key.Room][key.Sender] || !historyTargetAccountID.MatchString(key.Message) || key.Message <= previous ||
			!historyMigratedClientID.MatchString(key.Client) || clientIDs[key.Client] || rank < 1 || rank > len(rows) {
			return nil, nil, errors.New("invalid_group_message_candidate")
		}
		if ranks[key.Room] == nil {
			ranks[key.Room] = map[int]bool{}
		}
		if ranks[key.Room][rank] {
			return nil, nil, errors.New("duplicate_group_message_source_order")
		}
		ranks[key.Room][rank], clientIDs[key.Client] = true, true
		lastByRoom[key.Room] = max(lastByRoom[key.Room], rank)
		previous = key.Message
		key.SourceOrder = rank
		result = append(result, key)
	}
	affected := make([]historyGroupCandidate, 0, len(ranks))
	for _, group := range roster {
		if positions, ok := ranks[group.Room]; ok {
			if len(positions) != lastByRoom[group.Room] {
				return nil, nil, errors.New("incomplete_group_message_source_order")
			}
			affected = append(affected, group)
		}
	}
	return result, affected, nil
}

// Only compare the approved keys and source positions; never select text.
func historyGroupMessageTargetSQL(archiveReady bool) string {
	archiveKeys := `false AS archive_id_collision,false AS archive_order_collision`
	if archiveReady {
		archiveKeys = `EXISTS(SELECT 1 FROM native_group_archive_text a WHERE a.message_id=p.message_id) AS archive_id_collision,
 EXISTS(SELECT 1 FROM native_group_archive_text a WHERE a.room_id=p.room_id AND a.source_order=p.source_order) AS archive_order_collision`
	}
	return `WITH nominated AS (
 SELECT * FROM jsonb_to_recordset($1::jsonb) AS p(room_id text,message_id text,sender_id text,client_id text,source_order integer)
 ), conflicts AS (
 SELECT EXISTS(SELECT 1 FROM messages m WHERE m.id=p.message_id) AS id_collision,
 EXISTS(SELECT 1 FROM messages m WHERE m.room_id=p.room_id AND m.sender_id=p.sender_id AND m.client_id=p.client_id) AS client_collision,
 ` + archiveKeys + `
 FROM nominated p
 )
 SELECT count(*),count(*) FILTER (WHERE id_collision),count(*) FILTER (WHERE client_collision),
 count(*) FILTER (WHERE id_collision OR client_collision OR archive_id_collision OR archive_order_collision),
 count(*) FILTER (WHERE archive_id_collision),count(*) FILTER (WHERE archive_order_collision) FROM conflicts`
}

const historyGroupArchivePreflightSchemaSQL = `WITH active_triggers AS (
 SELECT tgrelid,tgname,tgfoid FROM pg_trigger WHERE tgenabled IN ('O','A') AND NOT tgisinternal
 )
 SELECT to_regprocedure('anuxeve_group_archive_admission_visible(text,text)') IS NOT NULL
 AND NOT EXISTS (SELECT 1 FROM (VALUES
  ('native_group_archive_scope','anuxeve_seal_group_archive_audience'),
  ('native_group_archive_audience','anuxeve_guard_group_archive_audience'),
  ('native_group_archive_audience','anuxeve_fence_group_archive_owner')
 ) required(relation_name,trigger_name) WHERE NOT EXISTS(SELECT 1 FROM active_triggers t
   WHERE t.tgrelid=to_regclass(required.relation_name) AND t.tgname::text=required.trigger_name
   AND t.tgfoid=to_regprocedure(required.trigger_name||'()'))),
 (SELECT count(DISTINCT a.attname) FROM pg_attribute a WHERE a.attrelid=to_regclass('native_group_archive_text')
  AND a.attnum>0 AND NOT a.attisdropped AND a.attname IN ('room_id','message_id','source_order'))=3,
 NOT EXISTS (SELECT 1 FROM (VALUES
  ('anuxeve_guard_group_archive_text'),('anuxeve_fence_group_archive_owner')
 ) required(trigger_name) WHERE NOT EXISTS(SELECT 1 FROM active_triggers t
   WHERE t.tgrelid=to_regclass('native_group_archive_text') AND t.tgname::text=required.trigger_name
   AND t.tgfoid=to_regprocedure(required.trigger_name||'()')))`

func inspectNativeHistoryGroupMessages(ctx context.Context, db *sql.DB, name string, roster []historyGroupCandidate,
	messages []historyGroupMessageKey, report historyGroupMessageReport) historyGroupMessageReport {
	tx, err := db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		report.Problem = "readonly_target_unavailable"
		return report
	}
	defer tx.Rollback()
	var expected, readOnly, schema bool
	err = tx.QueryRowContext(ctx, `SELECT current_database()=$1,current_setting('transaction_read_only')='on'`, name).Scan(&expected, &readOnly)
	if err != nil || !readOnly || !expected {
		report.Problem = "explicit_readonly_destination_unconfirmed"
		return report
	}
	if err := tx.QueryRowContext(ctx, historyTargetSchemaSQL).Scan(&schema); err != nil || !schema {
		report.Problem = "destination_history_schema_unavailable"
		return report
	}

	var guardReady, archiveKeysReady, textGuardReady bool
	err = tx.QueryRowContext(ctx, historyGroupArchivePreflightSchemaSQL).
		Scan(&guardReady, &archiveKeysReady, &textGuardReady)
	if err != nil {
		report.Problem = "target_archive_guard_unconfirmed"
		return report
	}

	var groupTotals [6]int64
	for start := 0; start < len(roster); start += 24 {
		end := min(start+24, len(roster))
		raw, err := json.Marshal(roster[start:end])
		if err != nil {
			report.Problem = "target_groups_unconfirmed"
			return report
		}
		var counts [6]int64
		err = tx.QueryRowContext(ctx, historyGroupTargetSQL, string(raw)).
			Scan(&counts[0], &counts[1], &counts[2], &counts[3], &counts[4], &counts[5])
		if err != nil || counts[0] != int64(end-start) || counts[1] > counts[0] {
			report.Problem = "target_groups_unconfirmed"
			return report
		}
		for i, count := range counts {
			groupTotals[i] += count
		}
	}
	messageQuery := historyGroupMessageTargetSQL(archiveKeysReady)
	var messageTotals [6]int64
	for start := 0; start < len(messages); start += historyMessageBatchSize {
		end := min(start+historyMessageBatchSize, len(messages))
		raw, err := json.Marshal(messages[start:end])
		if err != nil {
			report.Problem = "target_group_messages_unconfirmed"
			return report
		}
		var counts [6]int64
		err = tx.QueryRowContext(ctx, messageQuery, string(raw)).
			Scan(&counts[0], &counts[1], &counts[2], &counts[3], &counts[4], &counts[5])
		if err != nil || counts[0] != int64(end-start) || counts[3] > counts[0] {
			report.Problem = "target_group_messages_unconfirmed"
			return report
		}
		for i, count := range counts {
			messageTotals[i] += count
		}
	}
	if err := tx.Commit(); err != nil {
		report.Problem = "target_group_messages_unconfirmed"
		return report
	}
	report.TargetChecked = true
	report.AudienceGuardSeen = guardReady
	report.ArchiveTextGuardSeen = archiveKeysReady && textGuardReady
	report.GroupsWithBlockers = groupTotals[0] - groupTotals[1]
	report.UnavailableGroups, report.BlockedGroups = groupTotals[2], groupTotals[3]
	report.ExistingRooms, report.RetiredRooms = groupTotals[4], groupTotals[5]
	report.MessageIDCollisions, report.ClientIDCollisions, report.MessagesConflicting = messageTotals[1], messageTotals[2], messageTotals[3]
	report.ArchiveIDCollisions, report.ArchiveOrderCollisions = messageTotals[4], messageTotals[5]
	report.Status = "target_group_message_keys_clear_in_snapshot"
	if report.GroupsWithBlockers > 0 || report.MessagesConflicting > 0 {
		report.Status = "target_group_message_blockers"
	} else if !guardReady {
		report.Status = "target_group_archive_guard_missing"
	} else if !report.ArchiveTextGuardSeen {
		report.Status = "target_group_archive_text_guard_missing"
	}
	return report
}

func writeNativeHistoryGroupMessagePreflight(input io.Reader, output io.Writer, rosterPath string) int {
	report := historyGroupMessageReport{Version: 1, Status: "not_checked"}
	emit := func(exit int) int {
		if json.NewEncoder(output).Encode(report) != nil {
			return 1
		}
		return exit
	}
	snapshot, owners := os.Getenv("ANUXEVE_HISTORY_SOURCE_SHA256"), os.Getenv("ANUXEVE_HISTORY_OWNER_MAP_SHA256")
	namespace := os.Getenv("ANUXEVE_HISTORY_SOURCE_NAMESPACE")
	rosterDigest := os.Getenv("ANUXEVE_HISTORY_GROUP_PLAN_SHA256")
	// Both files are private artifacts. Do not follow a roster symlink or
	// read a path whose opened inode differs from the explicitly supplied file.
	parent, err := os.Lstat(filepath.Dir(rosterPath))
	if err != nil || !parent.IsDir() || parent.Mode().Perm()&0o077 != 0 {
		report.Problem = "private_group_roster_directory_required"
		return emit(2)
	}
	before, err := os.Lstat(rosterPath)
	if err != nil || !before.Mode().IsRegular() || before.Mode().Perm()&0o077 != 0 ||
		before.Size() < 1 || before.Size() > historyMapMaxBytes {
		report.Problem = "private_group_roster_unavailable"
		return emit(2)
	}
	f, err := os.OpenFile(rosterPath, os.O_RDONLY|syscall.O_NOFOLLOW|syscall.O_NONBLOCK, 0)
	if err != nil {
		report.Problem = "private_group_roster_unavailable"
		return emit(2)
	}
	defer f.Close()
	after, err := f.Stat()
	if err != nil || !after.Mode().IsRegular() || !os.SameFile(before, after) || after.Mode().Perm()&0o077 != 0 {
		report.Problem = "private_group_roster_changed"
		return emit(2)
	}
	roster, err := readReviewedHistoryGroups(f, snapshot, owners, namespace, rosterDigest)
	if err != nil {
		report.Problem = err.Error()
		return emit(2)
	}
	messages, affected, err := readReviewedHistoryGroupMessages(input, snapshot, owners, namespace, rosterDigest,
		os.Getenv("ANUXEVE_HISTORY_GROUP_MESSAGE_PLAN_SHA256"), roster)
	if err != nil {
		report.Problem = err.Error()
		return emit(2)
	}
	report.ScopesMatched, report.Groups, report.Messages = true, int64(len(affected)), int64(len(messages))
	dsn, name := os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE_URL"), os.Getenv("ANUXEVE_HISTORY_TARGET_DATABASE")
	if !explicitHistoryTarget(dsn, name) {
		report.Problem = "explicit_destination_required"
		return emit(1)
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		report.Problem = "destination_configuration_unavailable"
		return emit(1)
	}
	defer db.Close()
	db.SetMaxOpenConns(1)
	ctx, cancel := context.WithTimeout(context.Background(), 25*time.Second)
	defer cancel()
	report = inspectNativeHistoryGroupMessages(ctx, db, name, affected, messages, report)
	if report.Status == "target_group_message_keys_clear_in_snapshot" {
		return emit(0)
	}
	return emit(1)
}

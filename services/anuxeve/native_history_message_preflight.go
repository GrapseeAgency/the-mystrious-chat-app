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
	"regexp"
	"time"
	"unicode/utf8"
)

const historyMessageBatchSize = 250
const historyMessageScopeMax = 100000

var historyMigratedClientID = regexp.MustCompile(`^migrated_[0-9a-f]{64}$`)

type historyPhotoCandidate struct {
	MIME string `json:"mime"`
	Size int64  `json:"size_bytes"`
	Hash string `json:"sha256"`
}

type historyMessageCandidate struct {
	Low                  string                 `json:"low_account_id"`
	High                 string                 `json:"high_account_id"`
	Room                 string                 `json:"room_id"`
	Message              string                 `json:"message_id"`
	Sender               string                 `json:"sender_id"`
	Client               string                 `json:"client_id"`
	SourceOrder          int                    `json:"source_order,omitempty"`
	RecipientUnreadState string                 `json:"recipient_unread_state,omitempty"`
	Photo                *historyPhotoCandidate `json:"photo,omitempty"`
}

type nativeHistoryMessagePreflight struct {
	Version                   int    `json:"version"`
	Status                    string `json:"status"`
	Problem                   string `json:"problem,omitempty"`
	ScopeDigestsMatched       bool   `json:"scopeDigestsMatched"`
	SourceOrderScopeValidated bool   `json:"sourceOrderScopeValidated"`
	UnreadScopeValidated      bool   `json:"unreadScopeValidated"`
	TargetUnreadSchemaSeen    bool   `json:"targetUnreadSchemaSeen"`
	TargetDatabaseNameMatched bool   `json:"targetDatabaseNameMatched"`
	TargetCandidatesChecked   bool   `json:"targetCandidatesChecked"`
	Candidates                int64  `json:"candidates"`
	ClearCandidates           int64  `json:"clearCandidates"`
	CandidatesWithBlockers    int64  `json:"candidatesWithBlockers"`
	UnavailableAccounts       int64  `json:"unavailableAccountCandidates"`
	RelationshipBlockers      int64  `json:"blockedOrUnacceptedCandidates"`
	RoomPairConflicts         int64  `json:"existingOrRetiredPairCandidates"`
	RoomIDCollisions          int64  `json:"proposedRoomIDCollisions"`
	MessageIDCollisions       int64  `json:"proposedMessageIDCollisions"`
	ClientIDCollisions        int64  `json:"proposedClientIDCollisions"`
	VerifiedAccountOwnership  bool   `json:"verifiedAccountOwnership"`
	ImportAuthorized          bool   `json:"importAuthorized"`
	PhotoCandidates           int64  `json:"photoCandidates"`
	TargetPhotoSchemaSeen     bool   `json:"targetPhotoSchemaSeen"`
}

func readReviewedHistoryMessages(input io.Reader, snapshot, owners, namespace, plan string) ([]historyMessageCandidate, error) {
	if !historyFileDigest.MatchString(snapshot) || !historyFileDigest.MatchString(owners) ||
		!historyFileDigest.MatchString(plan) || !historyTargetAccountID.MatchString(namespace) {
		return nil, errors.New("reviewed_message_scope_required")
	}
	raw, err := io.ReadAll(io.LimitReader(input, historyMapMaxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > historyMapMaxBytes || !utf8.Valid(raw) {
		return nil, errors.New("invalid_message_plan_input")
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != plan {
		return nil, errors.New("reviewed_message_plan_digest_mismatch")
	}
	doc, err := historyMapObject(raw, "version", "snapshot_sha256", "owner_map_sha256", "source_namespace", "messages")
	if err != nil {
		return nil, errors.New("invalid_message_plan_shape")
	}
	var version int
	var actualSnapshot, actualOwners, actualNamespace string
	if json.Unmarshal(doc["version"], &version) != nil || (version < 1 || version > 4) ||
		json.Unmarshal(doc["snapshot_sha256"], &actualSnapshot) != nil || actualSnapshot != snapshot ||
		json.Unmarshal(doc["owner_map_sha256"], &actualOwners) != nil || actualOwners != owners ||
		json.Unmarshal(doc["source_namespace"], &actualNamespace) != nil || actualNamespace != namespace {
		return nil, errors.New("message_plan_scope_mismatch")
	}
	var messages []json.RawMessage
	if json.Unmarshal(doc["messages"], &messages) != nil || len(messages) == 0 || len(messages) > historyMessageScopeMax {
		return nil, errors.New("message_plan_size_invalid")
	}
	result := make([]historyMessageCandidate, 0, len(messages))
	usedClients := make(map[string]bool, len(messages))
	byRoom := map[string][2]string{}
	byPair := map[[2]string]string{}
	roomRows := map[string]int{}
	maxOrder := map[string]int{}
	type orderKey struct {
		room string
		rank int
	}
	seenOrder := map[orderKey]bool{}
	keys := []string{"low_account_id", "high_account_id", "room_id", "message_id", "sender_id", "client_id"}
	if version >= 2 {
		keys = append(keys, "source_order")
	}
	if version >= 3 {
		keys = append(keys, "recipient_unread_state")
	}
	if version == 4 {
		keys = append(keys, "photo")
	}
	for _, rawMessage := range messages {
		row, err := historyMapObject(rawMessage, keys...)
		if err != nil {
			return nil, errors.New("invalid_message_candidate_shape")
		}
		var candidate historyMessageCandidate
		fields := []struct{ name string; value *string; pattern *regexp.Regexp }{
			{"low_account_id", &candidate.Low, historyTargetAccountID},
			{"high_account_id", &candidate.High, historyTargetAccountID},
			{"room_id", &candidate.Room, historyTargetAccountID},
			{"message_id", &candidate.Message, historyTargetAccountID},
			{"sender_id", &candidate.Sender, historyTargetAccountID},
			{"client_id", &candidate.Client, historyMigratedClientID},
		}
		for _, field := range fields {
			if json.Unmarshal(row[field.name], field.value) != nil || !field.pattern.MatchString(*field.value) {
				return nil, errors.New("invalid_message_candidate_id")
			}
		}
		if candidate.Low >= candidate.High || candidate.Sender != candidate.Low && candidate.Sender != candidate.High ||
			usedClients[candidate.Client] || len(result) > 0 && result[len(result)-1].Message >= candidate.Message {
			return nil, errors.New("message_candidate_not_unique_or_canonical")
		}
		pair := [2]string{candidate.Low, candidate.High}
		if existing, ok := byRoom[candidate.Room]; ok && existing != pair {
			return nil, errors.New("message_plan_room_pair_mismatch")
		}
		if existing, ok := byPair[pair]; ok && existing != candidate.Room {
			return nil, errors.New("message_plan_pair_split")
		}
		if version >= 2 {
			if json.Unmarshal(row["source_order"], &candidate.SourceOrder) != nil ||
				candidate.SourceOrder < 1 || candidate.SourceOrder > len(messages) {
				return nil, errors.New("invalid_message_source_order")
			}
			key := orderKey{candidate.Room, candidate.SourceOrder}
			if seenOrder[key] {
				return nil, errors.New("duplicate_message_source_order")
			}
			seenOrder[key] = true
			roomRows[candidate.Room]++
			maxOrder[candidate.Room] = max(maxOrder[candidate.Room], candidate.SourceOrder)
		}
		if version >= 3 {
			if json.Unmarshal(row["recipient_unread_state"], &candidate.RecipientUnreadState) != nil {
				return nil, errors.New("invalid_message_recipient_unread_state")
			}
			switch candidate.RecipientUnreadState {
			case "unread", "before_join", "observed", "legacy_exclusion":
			default:
				return nil, errors.New("invalid_message_recipient_unread_state")
			}
		}
		if version == 4 && !bytes.Equal(bytes.TrimSpace(row["photo"]), []byte("null")) {
			photo, err := historyMapObject(row["photo"], "mime", "size_bytes", "sha256")
			if err != nil {
				return nil, errors.New("invalid_message_photo_candidate")
			}
			var metadata historyPhotoCandidate
			if json.Unmarshal(photo["mime"], &metadata.MIME) != nil ||
				json.Unmarshal(photo["size_bytes"], &metadata.Size) != nil ||
				json.Unmarshal(photo["sha256"], &metadata.Hash) != nil ||
				!oneOf(metadata.MIME, "image/jpeg", "image/png", "image/webp") ||
				metadata.Size < 1 || metadata.Size > 10*1024*1024 || !historyFileDigest.MatchString(metadata.Hash) {
				return nil, errors.New("invalid_message_photo_candidate")
			}
			candidate.Photo = &metadata
		}
		usedClients[candidate.Client], byRoom[candidate.Room], byPair[pair] = true, pair, candidate.Room
		result = append(result, candidate)
	}
	for room, count := range roomRows {
		if maxOrder[room] != count {
			return nil, errors.New("incomplete_message_source_order")
		}
	}
	return result, nil
}

// Any existing key requires reconciliation, even if it might be a replay
// of the same material. We do not read message text, equate records, or
// replace rows based on a matching key.
const historyMessageTargetSQL = `
 WITH nominated AS (
  SELECT * FROM jsonb_to_recordset($1::jsonb) AS p(low_account_id text,high_account_id text,
   room_id text,message_id text,sender_id text,client_id text)
 ), flags AS (
  SELECT lo.id IS NULL OR hi.id IS NULL OR dlo.owner_id IS NOT NULL OR dhi.owner_id IS NOT NULL AS unavailable,
   (EXISTS(SELECT 1 FROM blocks b WHERE
    (b.blocker=p.low_account_id AND b.blocked=p.high_account_id) OR
    (b.blocker=p.high_account_id AND b.blocked=p.low_account_id)) OR
    NOT EXISTS(SELECT 1 FROM connections c WHERE c.low_id=p.low_account_id
     AND c.high_id=p.high_account_id AND c.state='accepted')) AS relationship,
   EXISTS(SELECT 1 FROM rooms r WHERE r.low_id=p.low_account_id AND r.high_id=p.high_account_id
    AND r.group_name IS NULL) AS room_pair,
   EXISTS(SELECT 1 FROM rooms r WHERE r.id=p.room_id) AS room_id_collision,
   EXISTS(SELECT 1 FROM messages m WHERE m.id=p.message_id) AS message_id_collision,
   EXISTS(SELECT 1 FROM messages m WHERE m.room_id=p.room_id AND m.sender_id=p.sender_id
    AND m.client_id=p.client_id) AS client_id_collision
  FROM nominated p
  LEFT JOIN accounts lo ON lo.id=p.low_account_id
  LEFT JOIN accounts hi ON hi.id=p.high_account_id
  LEFT JOIN native_account_deletion_requests dlo ON dlo.owner_id=lo.id
  LEFT JOIN native_account_deletion_requests dhi ON dhi.owner_id=hi.id
 )
 SELECT count(*),count(*) FILTER (WHERE NOT (unavailable OR relationship OR room_pair OR room_id_collision
  OR message_id_collision OR client_id_collision)), count(*) FILTER (WHERE unavailable),
  count(*) FILTER (WHERE relationship), count(*) FILTER (WHERE room_pair), count(*) FILTER (WHERE room_id_collision),
  count(*) FILTER (WHERE message_id_collision), count(*) FILTER (WHERE client_id_collision) FROM flags`

func inspectNativeHistoryMessages(ctx context.Context, db *sql.DB, name string, candidates []historyMessageCandidate,
	report nativeHistoryMessagePreflight) nativeHistoryMessagePreflight {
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

	if report.UnreadScopeValidated {
		var unreadSchema bool
		err := tx.QueryRowContext(ctx, `SELECT count(*) FILTER (WHERE attname IN ('message_id','account_id','source'))=3
 AND count(*) FILTER (WHERE attname='receipt_shared' AND atttypid='bool'::regtype)=1
 FROM pg_attribute WHERE attrelid=to_regclass('message_observations') AND attnum>0 AND NOT attisdropped`).Scan(&unreadSchema)
		if err != nil || !unreadSchema {
			report.Problem = "destination_unread_schema_unavailable"
			return report
		}
		report.TargetUnreadSchemaSeen = true
	}

	if report.PhotoCandidates > 0 {
		var photoSchema bool
		err := tx.QueryRowContext(ctx, `SELECT
 (SELECT count(*) FROM pg_attribute WHERE attrelid=to_regclass('message_media')
   AND attnum>0 AND NOT attisdropped AND attname IN ('message_id','payload','digest'))=3
 AND (SELECT count(*) FROM pg_attribute WHERE attrelid=to_regclass('messages')
   AND attnum>0 AND NOT attisdropped AND attname IN ('media_type','media_size'))=2`).Scan(&photoSchema)
		if err != nil || !photoSchema {
			report.Problem = "destination_photo_schema_unavailable"
			return report
		}
		report.TargetPhotoSchemaSeen = true
	}

	var totals [8]int64
	for start := 0; start < len(candidates); start += historyMessageBatchSize {
		end := min(start+historyMessageBatchSize, len(candidates))
		// Send only destination keys to the collision query; private photo
		// fingerprints and source ordering never need to leave the operator.
		keys := make([]historyMessageCandidate, end-start)
		for i, row := range candidates[start:end] {
			keys[i] = historyMessageCandidate{
				Low: row.Low, High: row.High, Room: row.Room, Message: row.Message, Sender: row.Sender, Client: row.Client,
			}
		}
		chunk, err := json.Marshal(keys)
		if err != nil {
			report.Problem = "target_message_candidates_unconfirmed"
			return report
		}
		var found [8]int64
		err = tx.QueryRowContext(ctx, historyMessageTargetSQL, string(chunk)).
			Scan(&found[0], &found[1], &found[2], &found[3], &found[4], &found[5], &found[6], &found[7])
		if err != nil || found[0] != int64(end-start) || found[1] > found[0] {
			report.Problem = "target_message_candidates_unconfirmed"
			return report
		}
		for i, count := range found {
			totals[i] += count
		}
	}
	if err := tx.Commit(); err != nil {
		report.Problem = "target_message_candidates_unconfirmed"
		return report
	}
	report.TargetCandidatesChecked = true
	report.ClearCandidates, report.CandidatesWithBlockers = totals[1], totals[0]-totals[1]
	report.UnavailableAccounts, report.RelationshipBlockers, report.RoomPairConflicts = totals[2], totals[3], totals[4]
	report.RoomIDCollisions, report.MessageIDCollisions, report.ClientIDCollisions = totals[5], totals[6], totals[7]
	report.Status = "target_message_keys_clear_in_snapshot"
	if report.CandidatesWithBlockers > 0 {
		report.Status = "target_message_key_blockers"
	}
	return report
}

func writeNativeHistoryMessagePreflight(input io.Reader, output io.Writer) int {
	report := nativeHistoryMessagePreflight{Version: 1, Status: "not_checked"}
	candidates, err := readReviewedHistoryMessages(input, os.Getenv("ANUXEVE_HISTORY_SOURCE_SHA256"),
		os.Getenv("ANUXEVE_HISTORY_OWNER_MAP_SHA256"), os.Getenv("ANUXEVE_HISTORY_SOURCE_NAMESPACE"),
		os.Getenv("ANUXEVE_HISTORY_MESSAGE_PLAN_SHA256"))
	exit := 1
	if err != nil {
		report.Problem, exit = err.Error(), 2
	} else {
		report.ScopeDigestsMatched, report.Candidates = true, int64(len(candidates))
		report.SourceOrderScopeValidated = candidates[0].SourceOrder > 0
		report.UnreadScopeValidated = candidates[0].RecipientUnreadState != ""
		for _, candidate := range candidates {
			if candidate.Photo != nil {
				report.PhotoCandidates++
			}
		}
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
			report = inspectNativeHistoryMessages(ctx, db, name, candidates, report)
			if report.Status == "target_message_keys_clear_in_snapshot" {
				exit = 0
			}
		}
	}
	if err := json.NewEncoder(output).Encode(report); err != nil {
		return 1
	}
	return exit
}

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
	"regexp"
	"time"
	"unicode/utf8"
)

var historyMigratedGroupID = regexp.MustCompile(`^g_[0-9a-f]{32}$`)

type historyGroupMember struct {
	Account string `json:"account_id"`
	Role    string `json:"role"`
}

type historyGroupCandidate struct {
	Room    string               `json:"room_id"`
	Members []historyGroupMember `json:"members"`
}

type historyGroupReport struct {
	Version            int    `json:"version"`
	Status             string `json:"status"`
	Problem            string `json:"problem,omitempty"`
	ScopeDigestsMatch  bool   `json:"scopeDigestsMatched"`
	TargetGroupsChecked bool   `json:"targetGroupsChecked"`
	Groups             int64  `json:"groups"`
	Clear              int64  `json:"clearGroups"`
	Unavailable        int64  `json:"groupsWithUnavailableAccounts"`
	Blocked            int64  `json:"groupsWithTargetBlocks"`
	ActiveCollision    int64  `json:"groupsWithExistingRoomKeys"`
	RetiredCollision   int64  `json:"groupsWithRetiredRoomKeys"`
	ImportAuthorized   bool   `json:"importAuthorized"`
}

func readReviewedHistoryGroups(input io.Reader, snapshot, owners, namespace, digest string) ([]historyGroupCandidate, error) {
	if !historyFileDigest.MatchString(snapshot) || !historyFileDigest.MatchString(owners) ||
		!historyTargetAccountID.MatchString(namespace) || !historyFileDigest.MatchString(digest) {
		return nil, errors.New("reviewed_group_scope_required")
	}
	raw, err := io.ReadAll(io.LimitReader(input, historyMapMaxBytes+1))
	if err != nil || len(raw) == 0 || len(raw) > historyMapMaxBytes || !utf8.Valid(raw) {
		return nil, errors.New("invalid_group_plan_input")
	}
	sum := sha256.Sum256(raw)
	if hex.EncodeToString(sum[:]) != digest {
		return nil, errors.New("reviewed_group_plan_digest_mismatch")
	}
	doc, err := historyMapObject(raw, "version", "snapshot_sha256", "owner_map_sha256", "source_namespace", "groups")
	if err != nil {
		return nil, errors.New("invalid_group_plan_shape")
	}
	var version int
	var source, mapping, space string
	if json.Unmarshal(doc["version"], &version) != nil || version != 1 ||
		json.Unmarshal(doc["snapshot_sha256"], &source) != nil || source != snapshot ||
		json.Unmarshal(doc["owner_map_sha256"], &mapping) != nil || mapping != owners ||
		json.Unmarshal(doc["source_namespace"], &space) != nil || space != namespace {
		return nil, errors.New("group_plan_scope_mismatch")
	}
	var groups []json.RawMessage
	if json.Unmarshal(doc["groups"], &groups) != nil || len(groups) < 1 || len(groups) > 10000 {
		return nil, errors.New("invalid_group_plan_size")
	}
	result := make([]historyGroupCandidate, 0, len(groups))
	priorRoom, seats := "", 0
	for _, rawGroup := range groups {
		group, err := historyMapObject(rawGroup, "room_id", "members")
		if err != nil {
			return nil, errors.New("invalid_group_candidate_shape")
		}
		var candidate historyGroupCandidate
		var members []json.RawMessage
		if json.Unmarshal(group["room_id"], &candidate.Room) != nil ||
			!historyMigratedGroupID.MatchString(candidate.Room) || candidate.Room <= priorRoom ||
			json.Unmarshal(group["members"], &members) != nil || len(members) < 1 || len(members) > 250 {
			return nil, errors.New("invalid_group_candidate")
		}
		seats += len(members)
		if seats > 100000 {
			return nil, errors.New("invalid_group_plan_size")
		}
		priorRoom = candidate.Room
		priorMember, admin := "", false
		candidate.Members = make([]historyGroupMember, 0, len(members))
		for _, rawMember := range members {
			member, err := historyMapObject(rawMember, "account_id", "role")
			var entry historyGroupMember
			if err != nil || json.Unmarshal(member["account_id"], &entry.Account) != nil ||
				json.Unmarshal(member["role"], &entry.Role) != nil || !historyTargetAccountID.MatchString(entry.Account) ||
				entry.Account <= priorMember || !oneOf(entry.Role, "admin", "member") {
				return nil, errors.New("invalid_group_candidate_member")
			}
			priorMember = entry.Account
			admin = admin || entry.Role == "admin"
			candidate.Members = append(candidate.Members, entry)
		}
		if !admin {
			return nil, errors.New("group_candidate_no_admin")
		}
		result = append(result, candidate)
	}
	return result, nil
}

const historyGroupTargetSQL = `
 WITH nominated AS (
  SELECT * FROM jsonb_to_recordset($1::jsonb) AS g(room_id text,members jsonb)
 ), membership AS MATERIALIZED (
  SELECT n.room_id,m.account_id FROM nominated n
  CROSS JOIN LATERAL jsonb_to_recordset(n.members) AS m(account_id text)
 ), unavailable AS (
  SELECT DISTINCT m.room_id FROM membership m LEFT JOIN accounts a ON a.id=m.account_id
  LEFT JOIN native_account_deletion_requests d ON d.owner_id=m.account_id
  WHERE a.id IS NULL OR d.owner_id IS NOT NULL
 ), blocked AS (
  SELECT DISTINCT m.room_id FROM membership m JOIN blocks b ON b.blocker=m.account_id
  JOIN membership peer ON peer.room_id=m.room_id AND peer.account_id=b.blocked
 ), flags AS (
  SELECT u.room_id IS NOT NULL AS unavailable,b.room_id IS NOT NULL AS blocked,
   r.id IS NOT NULL AND r.retired_at IS NULL AS existing,
   r.id IS NOT NULL AND r.retired_at IS NOT NULL AS retired
  FROM nominated n LEFT JOIN rooms r ON r.id=n.room_id
  LEFT JOIN unavailable u ON u.room_id=n.room_id LEFT JOIN blocked b ON b.room_id=n.room_id
 )
 SELECT count(*),count(*) FILTER (WHERE NOT(unavailable OR blocked OR existing OR retired)),
  count(*) FILTER (WHERE unavailable),count(*) FILTER (WHERE blocked),
  count(*) FILTER (WHERE existing),count(*) FILTER (WHERE retired) FROM flags`

func inspectNativeHistoryGroups(ctx context.Context, db *sql.DB, name string, groups []historyGroupCandidate, report nativeHistoryGroupReport) nativeHistoryGroupReport {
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
	var totals [6]int64
	for start := 0; start < len(groups); start += 24 {
		end := min(start+24, len(groups))
		raw, err := json.Marshal(groups[start:end])
		if err != nil {
			report.Problem = "target_groups_unconfirmed"
			return report
		}
		var batch [6]int64
		err = tx.QueryRowContext(ctx, historyGroupTargetSQL, string(raw)).
			Scan(&batch[0], &batch[1], &batch[2], &batch[3], &batch[4], &batch[5])
		if err != nil || batch[0] != int64(end-start) || batch[1] > batch[0] {
			report.Problem = "target_groups_unconfirmed"
			return report
		}
		for i, count := range batch {
			totals[i] += count
		}
	}
	if err := tx.Commit(); err != nil {
		report.Problem = "target_groups_unconfirmed"
		return report
	}
	report.TargetGroupsChecked = true
	report.Clear, report.Unavailable, report.Blocked = totals[1], totals[2], totals[3]
	report.ActiveCollision, report.RetiredCollision = totals[4], totals[5]
	report.Status = "target_group_rosters_clear_in_snapshot"
	if report.Clear != report.Groups {
		report.Status = "target_group_roster_blockers"
	}
	return report
}

func writeNativeHistoryGroupPreflight(input io.Reader, output io.Writer) int {
	report := nativeHistoryGroupReport{Version: 1, Status: "not_checked"}
	groups, err := readReviewedHistoryGroups(input, os.Getenv("ANUXEVE_HISTORY_SOURCE_SHA256"),
		os.Getenv("ANUXEVE_HISTORY_OWNER_MAP_SHA256"), os.Getenv("ANUXEVE_HISTORY_SOURCE_NAMESPACE"),
		os.Getenv("ANUXEVE_HISTORY_GROUP_PLAN_SHA256"))
	exit := 1
	if err != nil {
		report.Problem, exit = err.Error(), 2
	} else {
		report.ScopeDigestsMatch, report.Groups = true, int64(len(groups))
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
			report = inspectNativeHistoryGroups(ctx, db, name, groups, report)
			if report.Status == "target_group_rosters_clear_in_snapshot" {
				exit = 0
			}
		}
	}
	if err := json.NewEncoder(output).Encode(report); err != nil {
		return 1
	}
	return exit
}

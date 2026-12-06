package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"io"
	"net/url"
	"os"
	"regexp"
	"time"
)

var archiveRehearsalDatabaseName = regexp.MustCompile(`^anuxeve_archive_rehearsal_[a-z0-9_]{1,28}$`)

type archiveRehearsalReport struct {
	Version                 int    `json:"version"`
	Problem                 string `json:"problem,omitempty"`
	EmptyLocalTarget        bool   `json:"emptyLocalTarget"`
	ReviewedAdmissionOK     bool   `json:"reviewedAdmissionOnly"`
	SealedAudienceImmutable bool   `json:"sealedAudienceImmutable"`
	SealedTextImmutable     bool   `json:"sealedTextImmutable"`
	NewMemberDenied         bool   `json:"newMemberDenied"`
	RejoinedMemberDenied    bool   `json:"rejoinedMemberDenied"`
	ExpiredTextHidden       bool   `json:"expiredTextHidden"`
	LiveTimelineUnchanged   bool   `json:"liveTimelineUnchanged"`
	RollbackConfirmed       bool   `json:"rollbackConfirmed"`
	ImportAuthorized        bool   `json:"importAuthorized"`
}

func allowedArchiveRehearsalTarget(dsn, database string) bool {
	if !archiveRehearsalDatabaseName.MatchString(database) || !explicitHistoryTarget(dsn, database) {
		return false
	}
	p, err := url.Parse(dsn)
	return err == nil && (p.Hostname() == "127.0.0.1" || p.Hostname() == "::1")
}

const archiveRehearsalEmptySQL = `SELECT
 current_database()=$1 AND coalesce(inet_server_addr() IN ('127.0.0.1'::inet,'::1'::inet),false)
 AND NOT EXISTS(SELECT 1 FROM accounts)
 AND NOT EXISTS(SELECT 1 FROM rooms)
 AND NOT EXISTS(SELECT 1 FROM messages)
 AND NOT EXISTS(SELECT 1 FROM native_group_archive_scope)`

func runGroupArchiveRehearsal(ctx context.Context, db *sql.DB, database string) (out archiveRehearsalReport) {
	out.Version = 1
	out.Problem = "archive_rehearsal_unavailable"
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return out
	}
	defer tx.Rollback()
	var eligible bool
	err = tx.QueryRowContext(ctx, archiveRehearsalEmptySQL, database).Scan(&eligible)
	if err != nil || !eligible {
		out.Problem = "empty_local_archive_rehearsal_required"
		return out
	}
	if _, err = tx.ExecContext(ctx, `LOCK TABLE accounts,rooms,messages,native_group_archive_scope
 IN SHARE ROW EXCLUSIVE MODE NOWAIT`); err != nil {
		out.Problem = "isolated_archive_rehearsal_lock_unavailable"
		return out
	}
	err = tx.QueryRowContext(ctx, archiveRehearsalEmptySQL, database).Scan(&eligible)
	if err != nil || !eligible {
		out.Problem = "empty_local_archive_rehearsal_required"
		return out
	}
	out.EmptyLocalTarget = true
	owner, e1 := randomHex(16)
	member, e2 := randomHex(16)
	outsider, e3 := randomHex(16)
	groupKey, e4 := randomHex(16)
	bodyKey, e5 := randomHex(16)
	oldKey, e6 := randomHex(16)
	if errors.Join(e1,e2,e3,e4,e5,e6) != nil {
		return out
	}
	room := "g_" + groupKey
	for _, id := range []string{owner, member, outsider} {
		_, err = tx.ExecContext(ctx, `INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style)
 VALUES($1,'Synthetic archive rehearsal',$2,$3,'!not-a-sign-in-hash!','2000-01-01','oak')`,
			id, "ar_"+id[:24], id+"@archive.invalid")
		if err != nil {
			return out
		}
	}
	steps := []struct {
		query string
		args  []any
	}{
		{`INSERT INTO rooms(id,group_name) VALUES($1,'Synthetic archive rehearsal')`, []any{room}},
		{`INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'admin'),($1,$3,'member')`, []any{room,owner,member}},
		{`INSERT INTO native_group_archive_scope(room_id,roster_digest) VALUES($1,repeat('a',64))`, []any{room}},
		{`INSERT INTO native_group_archive_audience(room_id,account_id,admission_joined_at)
 SELECT room_id,account_id,joined_at FROM native_group_members WHERE room_id=$1 AND account_id=$2`, []any{room,owner}},
		{`INSERT INTO native_group_archive_audience(room_id,account_id,admission_joined_at)
 SELECT room_id,account_id,joined_at FROM native_group_members WHERE room_id=$1 AND account_id=$2`, []any{room,member}},
		{`INSERT INTO native_group_archive_text(room_id,source_order,message_id,sender_id,created_at,retained_until,body)
 VALUES($1,1,$2,$4,now()-interval '2 days',now()+interval '1 day','Synthetic retained entry'),
 ($1,2,$3,$4,now()-interval '2 days',now()-interval '1 day','Synthetic expired entry')`, []any{room,bodyKey,oldKey,owner}},
		{`UPDATE native_group_archive_scope SET sealed_at=clock_timestamp() WHERE room_id=$1`, []any{room}},
	}
	for _, step := range steps {
		if _, err = tx.ExecContext(ctx, step.query, step.args...); err != nil {
			out.Problem = "archive_rehearsal_fixture_setup_failed"
			return out
		}
	}
	var allowedOwner, allowedMember, allowedOutsider bool
	err = tx.QueryRowContext(ctx, `SELECT anuxeve_group_archive_admission_visible($1,$2),
 anuxeve_group_archive_admission_visible($1,$3),anuxeve_group_archive_admission_visible($1,$4)`,
		room, owner, member, outsider).Scan(&allowedOwner, &allowedMember, &allowedOutsider)
	if err != nil {
		return out
	}
	out.ReviewedAdmissionOK = allowedOwner && allowedMember && !allowedOutsider

	_, err = tx.ExecContext(ctx, `INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'member')`, room, outsider)
	if err != nil {
		return out
	}
	out.SealedAudienceImmutable, err = archiveRehearsalRejects(ctx, tx, `INSERT INTO native_group_archive_audience(room_id,account_id,admission_joined_at)
 SELECT room_id,account_id,joined_at FROM native_group_members WHERE room_id=$1 AND account_id=$2`, room, outsider)
	if err != nil {
		return out
	}
	out.SealedTextImmutable, err = archiveRehearsalRejects(ctx, tx,
		`UPDATE native_group_archive_text SET body='Unexpected rewrite' WHERE room_id=$1 AND source_order=1`, room)
	if err != nil {
		return out
	}
	if _, err = tx.ExecContext(ctx, `UPDATE native_group_members SET left_at=statement_timestamp()
 WHERE room_id=$1 AND account_id=$2`, room, member); err != nil {
		return out
	}
	if _, err = tx.ExecContext(ctx, `UPDATE native_group_members SET left_at=NULL,joined_at=joined_at+interval '1 microsecond'
 WHERE room_id=$1 AND account_id=$2`, room, member); err != nil {
		return out
	}
	var liveArchiveRows int
	err = tx.QueryRowContext(ctx, `SELECT NOT anuxeve_group_archive_admission_visible($1,$2),
 NOT anuxeve_group_archive_admission_visible($1,$3),
 (SELECT count(*) FROM native_group_archive_text WHERE room_id=$1 AND retained_until>statement_timestamp()
 AND anuxeve_group_archive_admission_visible($1,$4)),
 NOT EXISTS(SELECT 1 FROM messages WHERE room_id=$1)`,
		room, outsider, member, owner).Scan(&out.NewMemberDenied, &out.RejoinedMemberDenied, &liveArchiveRows, &out.LiveTimelineUnchanged)
	if err != nil {
		return out
	}
	out.ExpiredTextHidden = liveArchiveRows == 1
	if err = tx.Rollback(); err != nil {
		out.Problem = "archive_rehearsal_rollback_unconfirmed"
		return out
	}
	err = db.QueryRowContext(ctx, `SELECT NOT EXISTS(SELECT 1 FROM accounts WHERE id IN ($1,$2,$3))
 AND NOT EXISTS(SELECT 1 FROM rooms WHERE id=$4)
 AND NOT EXISTS(SELECT 1 FROM native_group_archive_text WHERE room_id=$4)`,
		owner, member, outsider, room).Scan(&out.RollbackConfirmed)
	if err != nil || !out.RollbackConfirmed {
		out.Problem = "archive_rehearsal_rollback_unconfirmed"
		return out
	}
	if !out.ReviewedAdmissionOK || !out.SealedAudienceImmutable || !out.SealedTextImmutable ||
		!out.NewMemberDenied || !out.RejoinedMemberDenied || !out.ExpiredTextHidden || !out.LiveTimelineUnchanged {
		out.Problem = "archive_rehearsal_contract_failed"
		return out
	}
	out.Problem = ""
	return out
}

func archiveRehearsalRejects(ctx context.Context, tx *sql.Tx, query string, args ...any) (bool, error) {
	if _, err := tx.ExecContext(ctx, "SAVEPOINT archive_expected_rejection"); err != nil {
		return false, err
	}
	_, rejected := tx.ExecContext(ctx, query, args...)
	if _, err := tx.ExecContext(ctx, "ROLLBACK TO SAVEPOINT archive_expected_rejection"); err != nil {
		return false, err
	}
	if _, err := tx.ExecContext(ctx, "RELEASE SAVEPOINT archive_expected_rejection"); err != nil {
		return false, err
	}
	var state interface{ SQLState() string }
	return errors.As(rejected, &state) && state.SQLState() == "P0001", nil
}

func writeNativeGroupArchiveRehearsal(output io.Writer) bool {
	report := archiveRehearsalReport{Version: 1, Problem: "explicit_local_archive_rehearsal_target_required"}
	dsn, name := os.Getenv("ANUXEVE_ARCHIVE_REHEARSAL_DATABASE_URL"), os.Getenv("ANUXEVE_ARCHIVE_REHEARSAL_DATABASE")
	if allowedArchiveRehearsalTarget(dsn, name) {
		if db, err := sql.Open("pgx", dsn); err != nil {
			report.Problem = "archive_rehearsal_target_unavailable"
		} else {
			defer db.Close()
			db.SetMaxOpenConns(1)
			ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
			defer cancel()
			report = runGroupArchiveRehearsal(ctx, db, name)
		}
	}
	return json.NewEncoder(output).Encode(report) == nil && report.Problem == ""
}

package main

import (
	"database/sql"
	"errors"
	"net/http"
	"strconv"
	"time"
	"unicode/utf16"
)

func (s *server) nativeAccountReport(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	reporter, err := s.actor(r)
	if err != nil {
		return err
	}
	target := r.PathValue("peer")
	if !nativeCursorID.MatchString(target) || target == reporter {
		return fail(http.StatusBadRequest, "Choose another account to report.")
	}
	if r.Method == http.MethodGet {
		return s.nativeAccountReportHistory(w, r, reporter, target)
	}

	var input struct {
		UserID   string  `json:"userId"`
		Reason   string  `json:"reason"`
		Details  *string `json:"details"`
		ClientID *string `json:"clientId"`
	}
	if err = decode(w, r, &input); err != nil {
		return err
	}
	if input.UserID != reporter {
		return fail(http.StatusForbidden, "Account mismatch.")
	}
	if !oneOf(input.Reason, "spam", "harassment", "impersonation", "inappropriate", "scam", "other") {
		return fail(http.StatusBadRequest, "Choose an available reporting reason.")
	}
	details := ""
	if input.Details != nil {
		details = *input.Details
	}
	if len(utf16.Encode([]rune(details))) > 500 {
		return fail(http.StatusBadRequest, "Details must be 500 characters or fewer.")
	}
	var operation string
	if input.ClientID != nil {
		operation = *input.ClientID
		if !clientIDRE.MatchString(operation) {
			return fail(http.StatusBadRequest, "Invalid report operation.")
		}
	} else {
		operation, err = randomHex(24)
		if err != nil {
			return err
		}
	}

	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	// Both a report write and the same reporter's other submissions use the
	// same ordered account locks. Neither a replay nor an edit can race a quota decision.
	if err = lockAccounts(ctx, tx, reporter, target); err != nil {
		return err
	}
	if err = validSession(ctx, tx, r, reporter); err != nil {
		return err
	}
	if err = nativeAccountReportStorage(r, tx); err != nil {
		return err
	}
	digest := s.digest("native-account-report-v1", reporter, target, input.Reason, details)
	respondAccepted := func(id string, revision int64, when time.Time, updated, replayed bool) {
		receipt := map[string]any{
			"ok": true, "reported": true, "reportReceiptVersion": 1,
			"reporterId": reporter, "reportedId": target, "reason": input.Reason,
			"details": details, "updated": updated, "replayed": replayed,
			"reportId": id, "evidenceRev": revision, "reportedAt": nativeStamp(when),
		}
		if input.ClientID != nil {
			receipt["clientId"] = operation
		}
		status := http.StatusCreated
		if updated || replayed {
			status = http.StatusOK
		}
		respond(w, status, receipt)
	}

	var priorDigest, id string
	var revision int64
	var acceptedAt time.Time
	var updated bool
	if input.ClientID != nil {
		err = tx.QueryRowContext(ctx, `SELECT digest,report_id,evidence_rev,accepted_at,was_update
 FROM native_account_report_operations WHERE reporter_id=$1 AND client_id=$2`, reporter, operation).
			Scan(&priorDigest, &id, &revision, &acceptedAt, &updated)
		if err == nil {
			if priorDigest != digest {
				return fail(http.StatusConflict, "This report ID was already used for different evidence.")
			}
			if err = tx.Commit(); err != nil {
				return err
			}
			respondAccepted(id, revision, acceptedAt, updated, true)
			return nil
		}
		if !errors.Is(err, sql.ErrNoRows) {
			return err
		}
	}
	var recent int
	var oldest *time.Time
	var now time.Time
	if err = tx.QueryRowContext(ctx, `SELECT count(*),min(accepted_at),now() FROM native_account_report_operations
 WHERE reporter_id=$1 AND accepted_at>now()-interval '1 hour'`, reporter).
		Scan(&recent, &oldest, &now); err != nil {
		return err
	}
	if recent >= 20 && oldest != nil {
		wait := int64(oldest.Add(time.Hour).Sub(now)/time.Second) + 1
		w.Header().Set("Retry-After", strconv.FormatInt(max(wait, 1), 10))
		return fail(http.StatusTooManyRequests, "Too many reports. Try again later.")
	}

	err = tx.QueryRowContext(ctx, `UPDATE native_account_reports SET details=$4,evidence_rev=evidence_rev+1,reported_at=now()
 WHERE reporter_id=$1 AND reported_id=$2 AND reason=$3 RETURNING id,evidence_rev,reported_at`,
		reporter, target, input.Reason, details).Scan(&id, &revision, &acceptedAt)
	if err == nil {
		updated = true
	} else if errors.Is(err, sql.ErrNoRows) {
		id, err = randomHex(24)
		if err != nil {
			return err
		}
		if err = tx.QueryRowContext(ctx, `INSERT INTO native_account_reports(id,reporter_id,reported_id,reason,details)
 VALUES($1,$2,$3,$4,$5) RETURNING evidence_rev,reported_at`, id, reporter, target, input.Reason, details).
			Scan(&revision, &acceptedAt); err != nil {
			return err
		}
	} else {
		return err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO native_account_report_operations
 (reporter_id,client_id,report_id,digest,evidence_rev,accepted_at,was_update) VALUES($1,$2,$3,$4,$5,$6,$7)`,
		reporter, operation, id, digest, revision, acceptedAt, updated); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respondAccepted(id, revision, acceptedAt, updated, false)
	return nil
}

func nativeAccountReportStorage(r *http.Request, tx *sql.Tx) error {
	var installed bool
	if err := tx.QueryRowContext(r.Context(), `SELECT to_regclass('native_account_reports') IS NOT NULL
 AND to_regclass('native_account_report_operations') IS NOT NULL`).Scan(&installed); err != nil {
		return err
	}
	if !installed {
		return fail(http.StatusServiceUnavailable, "Account reporting is temporarily unavailable.")
	}
	return nil
}

func (s *server) nativeAccountReportHistory(w http.ResponseWriter, r *http.Request, reporter, target string) error {
	if values := r.URL.Query()["userId"]; len(values) != 1 || values[0] != reporter {
		return fail(http.StatusForbidden, "Account mismatch.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, reporter); err != nil {
		return err
	}
	if err = nativeAccountReportStorage(r, tx); err != nil {
		return err
	}
	var exists bool
	if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM accounts WHERE id=$1)", target).Scan(&exists); err != nil {
		return err
	}
	if !exists {
		return fail(http.StatusNotFound, "Account unavailable.")
	}
	rows, err := tx.QueryContext(ctx, `SELECT reason,reported_at FROM native_account_reports
 WHERE reporter_id=$1 AND reported_id=$2 ORDER BY reported_at DESC,id LIMIT 6`, reporter, target)
	if err != nil {
		return err
	}
	defer rows.Close()
	reasons := make([]map[string]string, 0, 6)
	for rows.Next() {
		var reason string
		var at time.Time
		if err = rows.Scan(&reason, &at); err != nil {
			return err
		}
		reasons = append(reasons, map[string]string{"reason": reason, "at": nativeStamp(at)})
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if err = rows.Close(); err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, map[string]any{"reportHistoryVersion": 1,
		"reporterId": reporter, "reportedId": target, "reasons": reasons})
	return nil
}

// Settles only the caller's exact prior operation; never returns evidence text.
func (s *server) nativeAccountReportReceipt(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	reporter, err := s.actor(r)
	if err != nil {
		return err
	}
	q := r.URL.Query()
	target, operation := r.PathValue("peer"), q.Get("clientId")
	if !nativeCursorID.MatchString(target) || target == reporter ||
		len(q["userId"]) != 1 || q.Get("userId") != reporter ||
		len(q["clientId"]) != 1 || !clientIDRE.MatchString(operation) {
		return fail(http.StatusBadRequest, "Invalid account report receipt scope.")
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, reporter); err != nil {
		return err
	}
	if err = nativeAccountReportStorage(r, tx); err != nil {
		return err
	}
	var id, reason string
	var revision int64
	var at time.Time
	err = tx.QueryRowContext(ctx, `SELECT a.id,a.reason,o.evidence_rev,o.accepted_at
 FROM native_account_report_operations o JOIN native_account_reports a
 ON a.reporter_id=o.reporter_id AND a.id=o.report_id
 WHERE o.reporter_id=$1 AND o.client_id=$2 AND a.reported_id=$3`, reporter, operation, target).
		Scan(&id, &reason, &revision, &at)
	if err != nil && !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	out := map[string]any{"observationVersion": 1, "reporterId": reporter, "reportedId": target,
		"clientId": operation, "state": "unconfirmed"}
	if err == nil {
		out["state"], out["reportId"], out["reason"] = "accepted", id, reason
		out["evidenceRev"], out["reportedAt"] = revision, nativeStamp(at)
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	respond(w, http.StatusOK, out)
	return nil
}

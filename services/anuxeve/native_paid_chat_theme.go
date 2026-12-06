package main

import (
	"context"
	"database/sql"
	"net/http"
	"time"
)

type nativePaidChatThemeState struct {
	Version          int    `json:"version"`
	OwnerID          string `json:"ownerId"`
	Theme            string `json:"theme"`
	Revision         int64  `json:"revision"`
	CanCustomize     bool   `json:"canCustomize"`
	DisplayForMillis int64  `json:"displayForMillis"`
}

func validNativePaidChatTheme(theme string) bool {
	return oneOf(theme, "standard", "aurora", "neon", "ember")
}

func nativePaidBenefitUntil(ctx context.Context, tx *sql.Tx, owner string, eliteOnly bool) (time.Time, error) {
	const expiry = `LEAST(COALESCE(expires_at,'infinity'::timestamptz),COALESCE(revoked_at,'infinity'::timestamptz))`
	filter := "kind IN ('pro','elite','legacy')"
	reviewFilter := "tier IN ('pro','elite')"
	if eliteOnly {
		filter = "kind IN ('elite','legacy')"
		reviewFilter = "tier='elite'"
	}
	store := ""
	if inStoreReviewContext(ctx) {
		if err := requireStoreReviewDatabase(ctx, tx); err != nil {
			return time.Time{}, err
		}
		filter = "kind='legacy'"
		store = " UNION ALL SELECT expires_at FROM native_store_review_memberships WHERE account_id=$1 AND " + reviewFilter + " AND expires_at>clock_timestamp()"
	}
	var remaining int64
	started := time.Now()
	err := tx.QueryRowContext(ctx, `SELECT COALESCE(GREATEST(0,FLOOR(EXTRACT(EPOCH FROM
		(LEAST(MAX(end_at),clock_timestamp()+interval '25 seconds')-clock_timestamp()))*1000)::bigint),0)
		FROM (SELECT `+expiry+` AS end_at FROM membership_grants WHERE account_id=$1 AND `+filter+`
		AND issued_at<=clock_timestamp() AND `+expiry+`>clock_timestamp()`+store+`) e HAVING COUNT(*)>0`, owner).Scan(&remaining)
	if err == sql.ErrNoRows {
		return time.Time{}, nil
	}
	if err != nil || remaining <= 0 {
		return time.Time{}, err
	}
	return started.Add(time.Duration(remaining) * time.Millisecond), nil
}

func (s *server) nativePaidChatTheme(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx := r.Context()
	var in struct {
		Theme    string `json:"theme"`
		Revision *int64 `json:"revision"`
	}
	write := r.Method == http.MethodPatch
	opts := &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead}
	if write {
		if err = decode(w, r, &in); err != nil {
			return err
		}
		if !validNativePaidChatTheme(in.Theme) || in.Revision == nil || *in.Revision < 0 || *in.Revision >= 1<<63-1 {
			return fail(400, "Review your current chat appearance before saving.")
		}
		opts = nil
	}
	tx, err := s.db.BeginTx(ctx, opts)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if write {
		if err = lockAccounts(ctx, tx, owner); err != nil {
			return err
		}
	}
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	p, err := readChatPrefs(ctx, tx, owner)
	if err != nil {
		return err
	}
	deadline, err := nativePaidBenefitUntil(ctx, tx, owner, false)
	if err != nil {
		return err
	}
	if write {
		if p.Revision != *in.Revision {
			return fail(409, "Chat preferences changed. Refresh and review again.")
		}
		if !deadline.After(time.Now()) && in.Theme != "standard" {
			return fail(403, "Paid membership required.")
		}
		if in.Theme != p.Theme {
			if _, err = tx.ExecContext(ctx, `INSERT INTO chat_preferences(account_id,theme,revision)
				VALUES($1,$2,$3) ON CONFLICT(account_id) DO UPDATE
				SET theme=excluded.theme,revision=excluded.revision`, owner, in.Theme, p.Revision+1); err != nil {
				return err
			}
			p.Theme = in.Theme
			p.Revision++
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	out := nativePaidChatThemeState{Version: 1, OwnerID: owner, Revision: p.Revision, Theme: "standard"}
	if remaining := time.Until(deadline).Milliseconds(); remaining > 0 {
		out.CanCustomize = true
		out.Theme = p.Theme
		out.DisplayForMillis = remaining
	}
	respond(w, 200, out)
	return nil
}

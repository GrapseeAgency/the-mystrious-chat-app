package main

import (
	"database/sql"
	"net/http"
	"time"
)

func (s *server) nativeCallVideoQuality(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if err = validSession(ctx, tx, r, owner); err != nil {
		return err
	}
	deadline, err := nativePaidBenefitUntil(ctx, tx, owner, true)
	if err != nil {
		return err
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	remaining := time.Until(deadline).Milliseconds()
	if remaining < 0 {
		remaining = 0
	}
	respond(w, 200, map[string]any{"version": 1, "ownerId": owner, "validForMillis": remaining})
	return nil
}

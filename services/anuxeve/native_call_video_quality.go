package main

import (
	"database/sql"
	"net/http"
	"os"
	"time"
)

func (s *server) nativeCallVideoQuality(w http.ResponseWriter, r *http.Request) error {
	return s.nativeCallMediaQuality(w,r,false)
}

func (s *server) nativeCallVoiceQuality(w http.ResponseWriter,r *http.Request) error {
	return s.nativeCallMediaQuality(w,r,true)
}

func (s *server) nativeCallMediaQuality(w http.ResponseWriter, r *http.Request, voice bool) error {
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
	if voice&&(os.Getenv("ANUXEVE_ELITE_VOICE_PROFILE_ON")!="1"||inStoreReviewContext(ctx)){
		if err=tx.Commit();err!=nil{return err}
		respond(w,200,map[string]any{"version":1,"ownerId":owner,"validForMillis":0})
		return nil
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

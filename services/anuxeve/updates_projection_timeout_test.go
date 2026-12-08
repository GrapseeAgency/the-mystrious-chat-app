package main

import (
	"context"
	"database/sql"
	"net/http"
	"testing"
	"time"
)

func TestUpdatesProjectionTimeoutPreservesAuthoritativeErrors(t *testing.T) {
	parent := context.Background()
	expired, cancel := context.WithDeadline(parent, time.Unix(0, 0))
	defer cancel()
	if !updatesProjectionTimedOut(parent, expired, sql.ErrTxDone) {
		t.Fatal("a timed-out projection rollback should surface as retryable")
	}
	if updatesProjectionTimedOut(parent, expired, fail(http.StatusUnauthorized, "Sign in again.")) {
		t.Fatal("do not replace an authoritative authentication result")
	}
	canceled, stop := context.WithCancel(parent)
	stop()
	if updatesProjectionTimedOut(canceled, expired, context.DeadlineExceeded) {
		t.Fatal("do not advertise a retry on a canceled request")
	}
	if updatesProjectionTimedOut(parent, expired, nil) {
		t.Fatal("do not replace a successful write")
	}
}

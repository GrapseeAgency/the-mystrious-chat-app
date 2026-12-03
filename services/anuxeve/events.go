package main

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"sync"
	"time"

	"github.com/jackc/pgx/v5"
)

const accountEventChannel = "anuxeve_account_refresh_v1"

// The hub carries hints, never message content. A full queue already means
// refresh is pending, so a slow consumer cannot stall the database listener.
type accountEventHub struct {
	mu sync.Mutex
	subs map[string]map[chan struct{}]struct{}
}

func (h *accountEventHub) subscribe(owner string) (<-chan struct{}, func()) {
	digest := sha256.Sum256([]byte(owner))
	key := hex.EncodeToString(digest[:])
	ch := make(chan struct{}, 1)
	h.mu.Lock()
	if h.subs == nil {
		h.subs = make(map[string]map[chan struct{}]struct{})
	}
	if h.subs[key] == nil {
		h.subs[key] = make(map[chan struct{}]struct{})
	}
	h.subs[key][ch] = struct{}{}
	h.mu.Unlock()
	return ch, func() {
		h.mu.Lock()
		defer h.mu.Unlock()
		delete(h.subs[key], ch)
		if len(h.subs[key]) == 0 {
			delete(h.subs, key)
		}
	}
}

func (h *accountEventHub) notify(key string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	for ch := range h.subs[key] {
		select {
		case ch <- struct{}{}:
		default:
		}
	}
}

func (h *accountEventHub) listen(ctx context.Context, dsn string) {
	// LISTEN is connection-scoped. Never pin a request-pool connection or
	// hold a transaction open while waiting for notifications.
	for ctx.Err() == nil {
		h.listenOnce(ctx, dsn)
		timer := time.NewTimer(3 * time.Second)
		select {
		case <-ctx.Done():
			timer.Stop()
			return
		case <-timer.C:
		}
	}
}

func (h *accountEventHub) listenOnce(ctx context.Context, dsn string) {
	setup, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()
	conn, err := pgx.Connect(setup, dsn)
	if err != nil {
		return
	}
	defer func() {
		closeCtx, closeCancel := context.WithTimeout(context.Background(), time.Second)
		defer closeCancel()
		_ = conn.Close(closeCtx)
	}()
	if _, err = conn.Exec(setup, "LISTEN "+accountEventChannel); err != nil {
		return
	}
	cancel()
	for ctx.Err() == nil {
		wait, cancelWait := context.WithTimeout(ctx, 30*time.Second)
		n, err := conn.WaitForNotification(wait)
		timedOut := wait.Err() == context.DeadlineExceeded
		cancelWait()
		if err != nil {
			if !timedOut || ctx.Err() != nil {
				return
			}
			ping, cancelPing := context.WithTimeout(ctx, 3*time.Second)
			err = conn.Ping(ping)
			cancelPing()
			if err != nil {
				return
			}
			continue
		}
		if n != nil && n.Channel == accountEventChannel && len(n.Payload) == 64 {
			h.notify(n.Payload)
		}
	}
}

// SSE carries only a refresh hint. Every write is authorized again; REST is
// the authority for content. A bounded durable check covers listener gaps,
// older schemas and database configurations without a session-bound listener.
func (s *server) events(w http.ResponseWriter, r *http.Request) error {
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	select {
	case s.streams <- struct{}{}:
		defer func() { <-s.streams }()
	default:
		return fail(429, "Live connection capacity reached.")
	}
	flusher, ok := w.(http.Flusher)
	if !ok {
		return fail(503, "Live connection unavailable.")
	}
	ctx, cancel := context.WithTimeout(r.Context(), 20*time.Second)
	defer cancel()
	notifications, unsubscribe := s.accountEventHub.subscribe(owner)
	defer unsubscribe()

	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "private, no-store, no-transform")
	w.Header().Set("Vary", "Authorization")
	w.Header().Set("X-Accel-Buffering", "no")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	w.WriteHeader(200)
	emit := func(kind string) bool {
		data, _ := json.Marshal(map[string]string{"ownerId": owner, "kind": kind})
		if _, err := fmt.Fprintf(w, "event: %s\ndata: %s\n\n", kind, data); err != nil {
			return false
		}
		flusher.Flush()
		return true
	}
	authorize := func() bool {
		id, err := s.actor(r.WithContext(ctx))
		if err != nil {
			var denied apiError
			if errors.As(err, &denied) && denied.Status == http.StatusUnauthorized {
				emit("closed")
			}
			return false
		}
		if id != owner {
			emit("closed")
			return false
		}
		return true
	}
	if !authorize() || !emit("refresh") {
		return nil
	}

	// Consume at most one pending hint every 300ms. Keep the channel buffered
	// until the tick so a burst or slow transport doesn't generate extra work.
	flush := time.NewTicker(300 * time.Millisecond)
	defer flush.Stop()
	reconcile := time.NewTicker(4 * time.Second)
	defer reconcile.Stop()
	seen := map[int64]struct{}{}
	for {
		select {
		case <-ctx.Done():
			return nil
		case <-flush.C:
			select {
			case <-notifications:
				if !authorize() || !emit("refresh") {
					return nil
				}
			default:
			}
		case <-reconcile.C:
			if !authorize() {
				return nil
			}
			rows, err := s.db.QueryContext(ctx, "SELECT seq FROM account_events WHERE account_id=$1 AND created_at>now()-interval '30 seconds' ORDER BY seq DESC LIMIT 256", owner)
			if err != nil {
				return nil
			}
			next := make(map[int64]struct{})
			changed := false
			for rows.Next() {
				var seq int64
				if err = rows.Scan(&seq); err != nil {
					rows.Close()
					return nil
				}
				next[seq] = struct{}{}
				if _, known := seen[seq]; !known {
					changed = true
				}
			}
			err = rows.Err()
			rows.Close()
			if err != nil {
				return nil
			}
			seen = next
			if changed {
				if !emit("refresh") {
					return nil
				}
			} else {
				if _, err = fmt.Fprint(w, ": heartbeat\n\n"); err != nil {
					return nil
				}
				flusher.Flush()
			}
		}
	}
}

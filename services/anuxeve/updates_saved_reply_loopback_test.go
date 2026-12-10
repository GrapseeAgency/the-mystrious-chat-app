package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"net/http"
	"testing"
	"time"
)

func checkUpdatesSavedReplyLab(t *testing.T, db *sql.DB, h http.Handler) {
	const viewer = "demo_saved_race"
	reader := faultAccount(t, db, viewer)
	writer := faultAccount(t, db, "demo_saved_race_writer")
	root := faultPublish(t, h, writer, "A discussion before an audience change.")
	id, e := randomHex(16)
	if e != nil {
		t.Fatal(e)
	}
	b, e := json.Marshal(map[string]string{"kind": "reply", "audience": "public", "parentId": root, "clientId": id, "body": "A reply visible at the start."})
	if e != nil {
		t.Fatal(e)
	}
	raw := requireFaultHTTP(t, h, "POST", updatesPath+"/posts/"+root+"/discussion", writer, string(b), 201)
	var child struct{ ID string }
	if e = json.Unmarshal([]byte(raw), &child); e != nil || child.ID == "" {
		t.Fatal("fixture reply unavailable")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer cancel()
	tx, e := db.BeginTx(ctx, nil)
	if e != nil {
		t.Fatal(e)
	}
	defer tx.Rollback()
	var pid int
	if e = tx.QueryRowContext(ctx, "SELECT pg_backend_pid()").Scan(&pid); e != nil {
		t.Fatal(e)
	}
	if _, e = tx.ExecContext(ctx, "UPDATE update_posts SET audience='connections' WHERE id=$1", root); e != nil {
		t.Fatal(e)
	}
	path := updatesPath + "/posts/" + root + "/discussion/" + child.ID + "/saved"
	result := make(chan int, 1)
	go func() { code, _, _ := faultHTTP(h, "PUT", path, reader, `{"enabled":true}`); result <- code }()
	waitUpdatesLabBlocker(t, ctx, db, pid)
	if e = tx.Commit(); e != nil {
		t.Fatal(e)
	}
	select {
	case code := <-result:
		if code != 404 {
			t.Fatalf("new saved reply after restriction returned %d", code)
		}
	case <-time.After(3 * time.Second):
		t.Fatal("private save did not resolve")
	}
	faultCount(t, db, 0, "SELECT count(*) FROM update_signals WHERE viewer_id=$1 AND post_id=$2", viewer, child.ID)
	// True HTTP exercise has left a single private bookmark for a different reader.
	faultCount(t, db, 1, "SELECT count(*) FROM update_signals WHERE viewer_id='demo_saved_peer' AND kind='save' AND NOT learning_eligible")
	faultCount(t, db, 0, `SELECT (SELECT count(*) FROM update_feed_outcomes WHERE viewer_id IN ($1,'demo_saved_peer'))
      +(SELECT count(*) FROM update_feed_pages WHERE viewer_id IN ($1,'demo_saved_peer'))
      +(SELECT count(*) FROM update_feed_impressions WHERE viewer_id IN ($1,'demo_saved_peer'))`, viewer)
}

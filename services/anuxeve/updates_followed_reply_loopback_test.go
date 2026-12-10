package main

import (
	"database/sql"
	"encoding/json"
	"net/http"
	"testing"
)

// The ordinary reader fixture is loopback-only. Only this newly created
// viewer's snapshot changes below, never an environment model or permit.
func checkFollowedReplyWindowLab(t *testing.T, db *sql.DB, h http.Handler, secret []byte) {
	const viewer = "demo_followed_window"
	reader := faultAccount(t, db, viewer)
	writer := faultAccount(t, db, "demo_followed_window_writer")
	carrier := faultPublish(t, h, writer, "Window-scoped followed discussion.")
	requireFaultHTTP(t, h, "PUT", updatesPath+"/following/demo_followed_window_writer", reader, `{"enabled":true}`, 204)
	client, e := randomHex(16)
	if e != nil {
		t.Fatal(e)
	}
	body, e := json.Marshal(map[string]string{"body": "The exact followed reply.", "kind": "reply", "audience": "public", "clientId": client, "parentId": carrier})
	if e != nil {
		t.Fatal(e)
	}
	raw := requireFaultHTTP(t, h, "POST", updatesPath+"/posts/"+carrier+"/discussion", writer, string(body), 201)
	var child struct{ ID string }
	if e = json.Unmarshal([]byte(raw), &child); e != nil || child.ID == "" {
		t.Fatal("invalid reply receipt")
	}
	page := decodePermitJourneyPage(t, requireFaultHTTP(t, h, "GET", updatesPath+"/feed?mode=for-you", reader, "", 200))
	found := false
	for _, row := range page.Items {
		found = found || row.ID == carrier
	}
	if !found {
		t.Fatal("followed carrier missing in issued window")
	}
	target := updatesPath + "/posts/" + carrier + "/followed-replies/" + child.ID + "?surface=for-you&snapshot=" + page.Snapshot
	d := &server{db: db, secret: secret, updatesEnabled: true, updatesRankPermit: &updatesRankPermit{}}
	gate := http.NewServeMux()
	d.registerUpdates(gate)
	requireFaultHTTP(t, gate, "GET", target, reader, "", 200)
	if _, e = db.Exec("UPDATE update_feed_pages SET rank_version='learned-unavailable-lab' WHERE id=$1 AND viewer_id=$2", page.Snapshot, viewer); e != nil {
		t.Fatal(e)
	}
	requireFaultHTTP(t, gate, "GET", target, reader, "", 404)
	// Expiry applies even when the baseline version itself remains allowed.
	if _, e = db.Exec("UPDATE update_feed_pages SET rank_version=$3,expires_at=now()-interval '1 second' WHERE id=$1 AND viewer_id=$2", page.Snapshot, viewer, page.RankVersion); e != nil {
		t.Fatal(e)
	}
	requireFaultHTTP(t, gate, "GET", target, reader, "", 404)
	faultCount(t, db, 1, "SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1", viewer)
	faultCount(t, db, 0, "SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1", viewer)
}

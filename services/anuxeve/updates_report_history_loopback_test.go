package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"slices"
	"strings"
	"testing"
	"time"
)

// Runs only inside the established disposable PostgreSQL journey. Report rows,
// timestamps and review markers below are synthetic; no staff tool is invoked.
func checkUpdatesReportHistoryLab(t *testing.T, db *sql.DB, handler http.Handler, s *server) {
	const reporter = "demo_receipt_owner"
	const author = "demo_receipt_post_owner"
	ownerKey := faultAccount(t, db, reporter)
	otherKey := faultAccount(t, db, "demo_receipt_foreign")
	faultAccount(t, db, author)
	const route = updatesPath + "/reports/history"
	type page struct {
		Viewer string                  `json:"viewerId"`
		Cursor string                  `json:"requestedCursor"`
		After  string                  `json:"requestedAfter"`
		Items  []updatesPrivateReceipt `json:"items"`
		Next   *string                 `json:"next"`
	}
	read := func(key, token, after string, want int) page {
		t.Helper()
		b, e := json.Marshal(updatesReportReviewRequest{token, after})
		if e != nil {
			t.Fatal(e)
		}
		code, data, headers := faultHTTP(handler, "POST", route, key, string(b))
		if code != want || !strings.Contains(headers.Get("Cache-Control"), "no-store") {
			t.Fatalf("receipt history %d, want %d: %s", code, want, data)
		}
		if want != 200 {
			return page{}
		}
		var p page
		d := json.NewDecoder(strings.NewReader(data))
		d.DisallowUnknownFields()
		if e = d.Decode(&p); e != nil {
			t.Fatal(e)
		}
		expected := reporter
		if key == otherKey {
			expected = "demo_receipt_foreign"
		}
		if p.Viewer != expected || p.Cursor != token || p.After != after || p.Items == nil || len(p.Items) > 30 {
			t.Fatal("incorrect private window envelope")
		}
		for _, row := range p.Items {
			if !nativeCursorID.MatchString(row.Post) || row.Submitted.IsZero() || !oneOf(row.State, "received", "reviewed") ||
				(row.Reviewed == nil) != (row.State == "received") {
				t.Fatalf("invalid returned receipt: %#v", row)
			}
		}
		return p
	}
	requireFaultHTTP(t, handler, "POST", route, "", "{}", 401)
	requireFaultHTTP(t, handler, "POST", route+"?cursor=bad", ownerKey, "{}", 400)
	requireFaultHTTP(t, handler, "POST", route, otherKey, `{"reporterId":"demo_receipt_owner"}`, 400)
	if n := len(read(ownerKey, "", "", 200).Items); n != 0 {
		t.Fatalf("expected empty receipts: %d", n)
	}
	faultExec(t, db, `INSERT INTO update_posts(id,author_id,audience,kind,body,client_id,intent_hash)
      SELECT 'receipt_post_'||lpad(g::text,2,'0'),$1,'connections','post','private unavailable source','rec-history-'||g,'fixture'
      FROM generate_series(1,34)g`, author)
	// Equal timestamps deliberately force the second ordering column on every row.
	faultExec(t, db, `INSERT INTO update_reports(reporter_id,post_id,reason,details,submitted_at,reviewed_at)
      SELECT $1,id,'other','private statement',now()-interval '2 hours',CASE WHEN id='receipt_post_33' THEN now()-interval '1 hour' END
      FROM update_posts WHERE author_id=$2 AND id<>'receipt_post_34' ORDER BY id`, reporter, author)
	first := read(ownerKey, "", "", 200)
	if len(first.Items) != 30 || first.Next == nil {
		t.Fatal("expected 30/33 with continuation")
	}
	for i, row := range first.Items {
		if row.Post != fmt.Sprintf("receipt_post_%02d", 33-i) {
			t.Fatalf("incorrect stable tied order %d: %v", i, row)
		}
	}
	firstItem := first.Items[0]
	if firstItem.State != "reviewed" || firstItem.Reviewed == nil {
		t.Fatal("reviewed receipt missing")
	}
	requireFaultHTTP(t, handler, "GET", updatesPath+"/posts/"+firstItem.Post, ownerKey, "", 404)
	if n := len(read(otherKey, "", "", 200).Items); n != 0 {
		t.Fatal("cross-reporter leak")
	}
	token, last := *first.Next, first.Items[len(first.Items)-1].Post
	read(otherKey, token, last, 409)
	read(ownerKey, token, "receipt_post_31", 409)
	read(ownerKey, token, "", 400)
	read(ownerKey, "bad", last, 409)
	read(ownerKey, token, "strange/route", 400)
	expired := s.updatesWindowToken("rr1", []string{"updates-reporter-history-v1", reporter, last}, updatesReadPoint{time.Now().Add(-16 * time.Minute).UnixMicro(), 0, firstItem.Submitted.UnixMicro()})
	read(ownerKey, expired, last, 409)
	// A new report after first read cannot move older results; losing the row
	// used as anchor cannot resurrect it or strand the remainder of the list.
	faultExec(t, db, `INSERT INTO update_reports(reporter_id,post_id,reason,details) VALUES($1,'receipt_post_34','spam','private new statement')`, reporter)
	faultExec(t, db, "DELETE FROM update_reports WHERE reporter_id=$1 AND post_id=$2", reporter, last)
	second := read(ownerKey, token, last, 200)
	ids := make([]string, 0, len(second.Items))
	for _, row := range second.Items {
		ids = append(ids, row.Post)
	}
	if second.Next != nil || !slices.Equal(ids, []string{"receipt_post_03", "receipt_post_02", "receipt_post_01"}) {
		t.Fatalf("wrong older page %v", ids)
	}
	if fresh := read(ownerKey, "", "", 200); fresh.Items[0].Post != "receipt_post_34" {
		t.Fatal("fresh page did not pick up new receipt")
	}
	faultExec(t, db, `UPDATE update_reports SET reviewed_at=clock_timestamp() WHERE reporter_id=$1 AND post_id='receipt_post_03'`, reporter)
	refreshed := read(ownerKey, token, last, 200)
	if refreshed.Items[0].State != "reviewed" || refreshed.Items[0].Reviewed == nil {
		t.Fatal("returning to a page replayed an old status")
	}
	faultCount(t, db, 0, `SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)
      +(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)`, reporter)
	t.Run("missing owner index fails closed without disabling exact receipts", func(t *testing.T) {
		faultExec(t, db, "ALTER INDEX update_reports_owner_history RENAME TO updates_fixture_unavailable_receipt_index")
		defer faultExec(t, db, "ALTER INDEX updates_fixture_unavailable_receipt_index RENAME TO update_reports_owner_history")
		read(ownerKey, "", "", 503)
		requireFaultHTTP(t, handler, "GET", updatesPath+"/posts/"+firstItem.Post+"/report", ownerKey, "", 200)
	})
	faultExec(t, db, "UPDATE sessions SET revoked_at=clock_timestamp() WHERE token_hash=$1", hashToken(ownerKey))
	read(ownerKey, token, last, 401)
}

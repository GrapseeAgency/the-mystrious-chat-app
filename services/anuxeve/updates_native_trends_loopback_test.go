package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"testing"
	"time"
)

// Existing disposable lab only. Synthesize independent authors and times; no
// actual person, research judgment or real-world popularity is implied.
func checkNativeRisingTopicLab(t *testing.T, db *sql.DB, h http.Handler, s *server) {
	const reader = "demo_rising_window"
	viewer := faultAccount(t, db, reader)
	outsider := faultAccount(t, db, "demo_rising_other")
	for i := 0; i < 5; i++ {
		faultAccount(t, db, fmt.Sprintf("demo_trends_author_%d", i))
	}
	faultExec(t, db, `INSERT INTO update_posts(id,author_id,audience,kind,body,language,client_id,intent_hash,created_at)
      SELECT 'lab_rising_'||lpad(g::text,2,'0'),'demo_trends_author_'||(g%5),'public','post',
      'Different observation '||g,'mn-mn','stable-'||g,'fixture',now()-interval '30 minutes'
      FROM generate_series(1,35)g ORDER BY g`)
	faultExec(t, db, `INSERT INTO update_post_topics(post_id,topic) SELECT id,'city-life' FROM update_posts WHERE id LIKE 'lab\_rising\_%' ESCAPE '\'`)
	seed := updatesTrendReviewRequest{Request: "00000000-0000-4000-8000-000000000003", Language: "mn", Topic: "city-life"}
	type row struct {
		ID       string   `json:"id"`
		Kind     string   `json:"kind"`
		Audience string   `json:"audience"`
		Topics   []string `json:"topics"`
	}
	type receipt struct {
		Viewer  string              `json:"viewerId"`
		Request string              `json:"requestId"`
		Lang    string              `json:"language"`
		Topic   string              `json:"topic"`
		Cursor  string              `json:"requestedCursor"`
		Open    string              `json:"openId"`
		Topics  []map[string]string `json:"topics"`
		Items   []row               `json:"items"`
		Next    *string             `json:"next"`
	}
	read := func(key string, input updatesTrendReviewRequest, want int) receipt {
		t.Helper()
		b, e := json.Marshal(input)
		if e != nil {
			t.Fatal(e)
		}
		code, raw, head := faultHTTP(h, "POST", updatesPath+"/trends/review", key, string(b))
		if code != want || !strings.Contains(head.Get("Cache-Control"), "no-store") {
			t.Fatalf("trend result %d want %d: %s", code, want, raw)
		}
		var p receipt
		if want != 200 {
			return p
		}
		if e = json.Unmarshal([]byte(raw), &p); e != nil {
			t.Fatal(e)
		}
		expected := reader
		if key == outsider {
			expected = "demo_rising_other"
		}
		if p.Viewer != expected || p.Request != input.Request || p.Lang != input.Language || p.Topic != input.Topic ||
			p.Cursor != input.Cursor || p.Open != input.Open || p.Items == nil || len(p.Items) > 30 || p.Topics == nil {
			t.Fatal("mismatched bounded receipt")
		}
		for _, x := range p.Topics {
			if len(x) != 2 || x["topic"] == "" || x["label"] == "" {
				t.Fatal("invalid topic; counts and identities must not be returned")
			}
		}
		for _, x := range p.Items {
			if x.ID == "" || x.Kind != "post" || x.Audience != "public" {
				t.Fatal("unexpected nonpublic topic row")
			}
		}
		return p
	}
	first := read(viewer, seed, 200)
	if len(first.Items) != 30 || len(first.Topics) != 1 || first.Next == nil {
		t.Fatal("missing signed first topic page")
	}
	seen := map[string]bool{}
	for _, r := range first.Items {
		seen[r.ID] = true
	}
	more := seed
	more.Cursor = *first.Next
	read(outsider, more, 409)
	wrong := more
	wrong.Language = "mn-mn"
	read(viewer, wrong, 409)
	wrong = more
	wrong.Topic = "sports"
	read(viewer, wrong, 409)
	wrong = more
	wrong.Request = "00000000-0000-4000-8000-000000000004"
	read(viewer, wrong, 409)
	wrong = more
	wrong.Cursor = s.updatesWindowToken("rt1", []string{"updates-rising-topic-v1", reader, seed.Request, seed.Language, seed.Topic},
		updatesReadPoint{time.Now().Add(-16 * time.Minute).UnixMicro(), 0, 1})
	read(viewer, wrong, 409)
	faultExec(t, db, `INSERT INTO update_posts(id,author_id,audience,kind,body,language,client_id,intent_hash)
      VALUES ('lab_rising_new','demo_trends_author_0','public','post','After the first read','mn','after-cutoff','fixture')`)
	faultExec(t, db, "INSERT INTO update_post_topics(post_id,topic) VALUES('lab_rising_new','city-life')")
	older := read(viewer, more, 200)
	if older.Next != nil || len(older.Items) != 5 {
		t.Fatal("incorrect continuation")
	}
	for _, r := range older.Items {
		if seen[r.ID] || r.ID == "lab_rising_new" {
			t.Fatal("repeated row or new post in an old page")
		}
		seen[r.ID] = true
	}
	if len(seen) != 35 {
		t.Fatal("incorrect full window")
	}
	if fresh := read(viewer, seed, 200); fresh.Items[0].ID != "lab_rising_new" {
		t.Fatal("fresh topic page did not see newer post")
	}
	// Still five qualifying authors, but one previously offered post became held.
	faultExec(t, db, "UPDATE update_posts SET held_at=clock_timestamp() WHERE id=$1", first.Items[0].ID)
	opened := seed
	opened.Open = first.Items[0].ID
	read(viewer, opened, 404)
	// A viewer's mute changes this threshold for that viewer only. A later account
	// privacy change withdraws the topic even from previously issued public pages.
	faultExec(t, db, "INSERT INTO update_mutes(viewer_id,author_id) VALUES($1,'demo_trends_author_1')", "demo_rising_other")
	read(outsider, seed, 404)
	faultExec(t, db, "UPDATE accounts SET private_account=true WHERE id='demo_trends_author_2'")
	read(viewer, more, 404)
	directory := seed
	directory.Topic = ""
	if p := read(viewer, directory, 200); len(p.Topics) != 0 || len(p.Items) != 0 || p.Next != nil {
		t.Fatal("withdrawn category leaked")
	}
	faultCount(t, db, 0, `SELECT (SELECT count(*) FROM update_feed_pages WHERE viewer_id=$1)
      +(SELECT count(*) FROM update_feed_impressions WHERE viewer_id=$1)+(SELECT count(*) FROM update_feed_outcomes WHERE viewer_id=$1)`, reader)
	// Five recent authors alone are insufficient if the category was already as
	// active during the preceding 24 hours. This fixture only checks that formula.
	faultExec(t, db, `INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style)
      SELECT 'lab_trend_rate_'||g,'Lab','lab_trend_rate_'||g,'rising-'||g||'@example.invalid','unused',DATE '1990-01-01','oak' FROM generate_series(1,20)g`)
	faultExec(t, db, `INSERT INTO update_posts(id,author_id,audience,kind,body,language,client_id,intent_hash,created_at)
      SELECT 'lab_rate_doc_'||g,'lab_trend_rate_'||((g-1)%20+1),'public','post','Rate example '||g,'is',
      'lab-rate-'||g,'fixture',now()-(CASE WHEN g>20 THEN interval '2 hours' ELSE interval '18 hours' END) FROM generate_series(1,25)g`)
	faultExec(t, db, `INSERT INTO update_post_topics(post_id,topic) SELECT id,'sports' FROM update_posts WHERE id LIKE 'lab\_rate\_doc\_%' ESCAPE '\'`)
	rates := directory
	rates.Language = "is"
	if p := read(outsider, rates, 200); len(p.Topics) != 0 {
		t.Fatal("steady category incorrectly rose")
	}
	faultExec(t, db, "UPDATE update_posts SET deleted_at=clock_timestamp() WHERE id='lab_rate_doc_20'")
	if p := read(outsider, rates, 200); len(p.Topics) != 1 || p.Topics[0]["topic"] != "sports" {
		t.Fatal("current higher rate not reflected")
	}
}

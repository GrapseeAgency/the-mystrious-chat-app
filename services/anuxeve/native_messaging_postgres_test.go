package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
	"time"
)

// Opt-in only: loopback or local socket, fresh DB with exactly this test name.
// Executes real authenticated handlers. It never starts push or email workers.
func TestNativeMessagingPostgres(t *testing.T) {
	dsn := os.Getenv("ANUXEVE_MESSAGING_TEST_DSN")
	if dsn == "" {
		t.Skip("requires a fresh local anuxeve_messaging_test database")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	var isolated bool
	if err = db.QueryRowContext(ctx, `SELECT current_database()='anuxeve_messaging_test'
 AND (inet_server_addr() IS NULL OR inet_server_addr() IN ('127.0.0.1'::inet,'::1'::inet))
 AND to_regclass('public.accounts') IS NULL AND current_schema()='public'`).Scan(&isolated); err != nil || !isolated {
		t.Fatal("requires an empty, named loopback test database; no writes performed", err)
	}
	exec := func(query string, args ...any) {
		t.Helper()
		if _, err := db.ExecContext(ctx, query, args...); err != nil {
			t.Fatal(err)
		}
	}
	schema, err := os.ReadFile("schema.sql")
	if err != nil {
		t.Fatal(err)
	}
	exec(string(schema))
	// Exercise an explicit upgrade from the previous interactive-message constraint.
	exec(`ALTER TABLE messages DROP CONSTRAINT messages_effect_check;
 ALTER TABLE messages ADD CONSTRAINT messages_effect_check CHECK(effect IN ('none','magic','explosive','emoji_burst','whisperline'))`)
	exec(string(schema))
	ready, err := nativeMaskSchemaReady(ctx, db)
	if err != nil || !ready {
		t.Fatalf("mask contract not ready: %v", err)
	}
	token := func(account string) string { return hashToken("messaging-test:" + account) }
	for _, id := range []string{"test_a", "test_b", "test_c", "test_d"} {
		exec(`INSERT INTO accounts(id,name,username,email,password_hash,birth_date,tree_style) VALUES ($1,$1,$1,$2,'fixture','1990-01-01','oak')`, id, id+"@example.invalid")
		exec(`INSERT INTO sessions(token_hash,account_id,expires_at) VALUES($1,$2,now()+interval '1 hour')`, hashToken(token(id)), id)
	}
	const dm = "room_messaging_1234567890"
	const group = "g_messaging_1234567890"
	exec(`INSERT INTO connections(low_id,high_id,state,requester,revision) VALUES ('test_a','test_b','accepted','test_a',1), ('test_a','test_c','accepted','test_a',1);
 INSERT INTO rooms(id,low_id,high_id) VALUES('room_messaging_1234567890','test_a','test_b');
 INSERT INTO rooms(id,group_name) VALUES('g_messaging_1234567890','Garden');
 INSERT INTO native_group_members(room_id,account_id,role) VALUES ('g_messaging_1234567890','test_a','admin'), ('g_messaging_1234567890','test_b','member'), ('g_messaging_1234567890','test_c','member')`)
	s := &server{db: db, secret: []byte("local-only-synthetic-test-secret-32"), maskTransportEnabled: ready}
	mux := s.routes()
	type object = map[string]any
	call := func(actor, method, path, body string, code int) object {
		t.Helper()
		r := httptest.NewRequest(method, path, strings.NewReader(body)).WithContext(ctx)
		r.Header.Set("Authorization", "Bearer "+token(actor))
		r.Header.Set("Content-Type", "application/json")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != code {
			t.Fatalf("%s %s as %s: want %d got %d: %s", method, path, actor, code, w.Code, w.Body.String())
		}
		var out object
		if err := json.Unmarshal(w.Body.Bytes(), &out); err != nil {
			t.Fatal(err)
		}
		return out
	}
	const direct = "/api/conversations/" + dm
	const circle = "/api/conversations/" + group
	const global = "/api/anuxeve/global-chat"
	const retirement = "/api/anuxeve/dm-deletion/" + dm
	const masks = circle + "/mask-sessions?maskVersion=2"
	const masked = "/api/v2/rooms/" + group + "/masked-messages?maskVersion=2"
	const proofs = "/api/v2/rooms/" + group + "/mask-reveal-proofs"
	send := func(id, effect, text string) string {
		return fmt.Sprintf(`{"senderId":"test_a","kind":"text","clientId":"test_message_%s","content":%q,"payload":{"effect":%q}}`, id, text, effect)
	}
	a, b, c, d := "test_a", "test_b", "test_c", "test_d"
	call(d, "GET", direct+"/messages", "", 404)
	for _, effect := range []string{"soundword", "magic", "explosive", "whisperline", "emoji_pop", "emoji_burst", "confetti", "lasers", "echo", "sparkles"} {
		text := "sea 🌊 বৃষ্টি bird"
		if effect == "emoji_pop" {
			text = "❤️"
		} else if effect == "emoji_burst" {
			text = "Ember"
		}
		input := send(effect, effect, text)
		sent := call(a, "POST", direct+"/messages", input, 201)["message"].(object)
		if sent["content"] != text || sent["sendClientId"] != "test_message_"+effect || sent["payload"] != `{"effect":"`+effect+`"}` {
			t.Fatalf("receipt lost effect: %+v", sent)
		}
		if replay := call(a, "POST", direct+"/messages", input, 200)["message"].(object); replay["id"] != sent["id"] {
			t.Fatal("retry duplicated send")
		}
	}
	call(a, "POST", direct+"/messages", send("soundword", "soundword", "different"), 409)
	call(a, "POST", direct+"/messages", send("badpop", "emoji_pop", "❤️ plus text"), 400)
	call(a, "POST", direct+"/messages", send("unknown", "unrecognized", "text"), 400)
	call(a, "POST", circle+"/messages", send("groupnote", "whisperline", "private"), 400)
	exec(`INSERT INTO native_settings(account_id,extras) VALUES('test_b','{"allowWhisperline":false}')`)
	call(a, "POST", direct+"/messages", send("disabled", "whisperline", "not delivered"), 403)
	// A new handler with no prior state must reconstruct every interaction from storage.
	mux = (&server{db: db, secret: s.secret, maskTransportEnabled: ready}).routes()
	history := call(b, "GET", direct+"/messages?syncFrom=2000-01-01T00:00:00Z", "", 200)
	if items := history["messages"].([]any); len(items) != 10 {
		t.Fatalf("reconnect count: %d", len(items))
	} else {
		for _, item := range items {
			m := item.(object)
			if m["sendClientId"] != nil || m["payload"] == nil {
				t.Fatal("reconnect returned a missing effect or another person's outbox identity")
			}
		}
	}
	t.Log("10 interactive effect receipts, idempotent retries, reconnect, private-note eligibility and invalid payloads passed")
	const theme = direct + "/theme"
	const apply = `{"clientId":"theme_request_0001","expectedRevision":0,"reviewedTheme":null,"theme":{"wallpaper":"forest","tint":"teal"}}`
	call(a, "PATCH", theme, apply, 200)
	call(a, "PATCH", theme, strings.Replace(apply, "0001", "0002", 1), 409)
	if call(a, "GET", theme, "", 200)["theme"].(object)["wallpaper"] != "forest" || call(b, "GET", theme, "", 200)["theme"] != nil {
		t.Fatal("room theme did not stay personal")
	}
	t.Log("theme persistence, stale review protection and participant isolation passed")
	const globalSend = `{"action":"send","clientId":"global_request_001","content":"A quiet afternoon"}`
	call(a, "POST", global, globalSend, 403)
	for _, user := range []string{a, b} {
		call(user, "POST", global, `{"action":"join","rulesVersion":"global-v1"}`, 200)
	}
	call(a, "POST", global, globalSend, 201)
	call(a, "POST", global, globalSend, 200)
	if !strings.Contains(fmt.Sprint(call(b, "GET", global, "", 200)), "A quiet afternoon") {
		t.Fatal("missing global message for second account")
	}
	t.Log("global join, retry and second account history passed")
	const start = `{"action":"start","avatar":"fox","clientId":"mask_session_00001"}`
	call(b, "POST", masks, start, 403) // b and c are not connected
	session := call(a, "POST", masks, start, 200)["session"].(object)["id"].(string)
	call(a, "POST", circle+"/messages", send("named", "soundword", "named"), 409)
	input := fmt.Sprintf(`{"senderId":"test_a","clientId":"mask_message_00001","content":"hello under leaves","maskSessionId":%q}`, session)
	msg := call(a, "POST", masked, input, 201)["message"].(object)
	call(a, "POST", masked, input, 200)
	page := call(b, "GET", circle+"/messages", "", 200)
	if rows := page["messages"].([]any); len(rows) != 1 || rows[0].(object)["anon"] != true || strings.Contains(fmt.Sprint(rows), a) || strings.Contains(fmt.Sprint(rows), "mask_message_00001") {
		t.Fatalf("unrevealed identity escaped into history: %v", rows)
	}
	// Neither the report receipt nor ordinary report history can act as a reveal oracle.
	const reports = "/api/v2/rooms/" + group + "/mask-reports"
	report := fmt.Sprintf(`{"messageId":%q,"sessionId":%q,"content":"hello under leaves","reason":"harassment"}`, msg["id"], session)
	call(d, "POST", reports, report, 404)
	call(a, "POST", reports, report, 404)
	call(b, "POST", reports, strings.Replace(report, "hello under leaves", "changed", 1), 404)
	for _, enabled := range []bool{true, false} {
		mux = (&server{db: db, secret: s.secret, maskTransportEnabled: enabled}).routes()
		accepted := call(b, "POST", reports, report, 200)
		if accepted["state"] != "accepted" || strings.Contains(fmt.Sprint(accepted), a) {
			t.Fatal("report receipt exposed identity")
		}
	}
	mux = s.routes()
	var reportsSaved, visible int
	if err = db.QueryRowContext(ctx, `SELECT (SELECT count(*) FROM native_mask_reports WHERE reporter_id=$1 AND reported_id=$2),
        (SELECT count(*) FROM native_account_reports WHERE reporter_id=$1 AND reported_id=$2)`, b, a).Scan(&reportsSaved, &visible); err != nil || reportsSaved != 1 || visible != 0 {
		t.Fatal("masked report not isolated or idempotent", err)
	}
	request := fmt.Sprintf(`{"version":2,"references":[{"messageId":%q,"sessionId":%q}]}`, msg["id"], session)
	if len(call(b, "POST", proofs, request, 200)["proofs"].([]any)) != 0 {
		t.Fatal("premature reveal")
	}
	call(a, "POST", masks, fmt.Sprintf(`{"action":"end","id":%q}`, session), 200)
	if len(call(c, "POST", proofs, request, 200)["proofs"].([]any)) != 0 {
		t.Fatal("ending must not reveal")
	}
	call(a, "POST", masks, fmt.Sprintf(`{"action":"reveal","id":%q}`, session), 200)
	if proof := call(b, "POST", proofs, request, 200)["proofs"].([]any); len(proof) != 1 || proof[0].(object)["authorName"] != a {
		t.Fatalf("missing intended reveal: %v", proof)
	}
	call(d, "POST", proofs, request, 404)
	exec(`INSERT INTO blocks(blocker,blocked) VALUES('test_c','test_a')`)
	call(a, "POST", masks, strings.Replace(start, "00001", "00002", 1), 404)
	t.Log("mask friendship gate, durable delivery, anonymous projection, explicit reveal and block gate passed")
	call(c, "GET", retirement, "", 404)
	call(a, "POST", retirement, `{}`, 400)
	confirm := func() string {
		snap := call(b, "GET", retirement, "", 200)
		return fmt.Sprintf(`{"confirm":"delete-for-both","updatedAt":%q,"metadataRev":%.0f}`, snap["updatedAt"], snap["metadataRev"])
	}
	stale := confirm()
	call(a, "POST", direct+"/messages", send("changed", "soundword", "another wave"), 201)
	call(b, "POST", retirement, stale, 409)
	current := confirm()
	call(b, "POST", retirement, current, 200)
	call(b, "POST", retirement, current, 200)
	for _, actor := range []string{a, b} {
		call(actor, "GET", direct+"/messages", "", 404)
		if !strings.Contains(fmt.Sprint(call(actor, "GET", "/api/anuxeve/dm-deletion/receipts", "", 200)), dm) {
			t.Fatal("retirement receipt missing")
		}
	}
	call(a, "POST", direct+"/messages", send("delayed", "soundword", "queued before deletion"), 404)
	var count int
	if err = db.QueryRowContext(ctx, "SELECT count(*) FROM messages WHERE room_id=$1", dm).Scan(&count); err != nil || count != 0 {
		t.Fatal("shared history retained", count, err)
	}
	t.Log("other participant cleared both histories; stale review, stale queue and outsider denied, receipt replay passed")
}

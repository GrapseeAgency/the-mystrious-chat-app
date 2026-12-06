package main

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"database/sql"
	"encoding/base64"
	"encoding/json"
	"net/http"
	"sort"
	"strings"
	"time"
	"unicode"
)

const nativeCommunityMentionPageSize = 40
const nativeCommunityMentionMaxHandles = 12

func nativeCommunityMentionAvailable(ctx context.Context, tx *sql.Tx) (bool, error) {
	var ready bool
	err := tx.QueryRowContext(ctx, "SELECT to_regclass('native_community_mentions') IS NOT NULL").Scan(&ready)
	return ready, err
}

func nativeCommunityHandleRune(r rune) bool {
	return r >= 'a' && r <= 'z' || r >= 'A' && r <= 'Z' || r >= '0' && r <= '9' || r == '_'
}

// Community chat is plain text. Recognize standalone handles, not email
// addresses, URL path fragments, escaped examples or longer Unicode words.
func nativeCommunityMentionHandles(body string) []string {
	runes := []rune(body)
	seen := map[string]bool{}
	handles := []string{}
	for i, r := range runes {
		if len(handles) >= nativeCommunityMentionMaxHandles {
			break
		}
		if r != '@' || i+1 == len(runes) || i > 0 &&
			!unicode.IsSpace(runes[i-1]) && !strings.ContainsRune("([{", runes[i-1]) {
			continue
		}
		end := i + 1
		for end < len(runes) && nativeCommunityHandleRune(runes[end]) {
			end++
		}
		n := end - i - 1
		if n < 3 || n > 20 {
			continue
		}
		if end < len(runes) {
			r := runes[end]
			if unicode.IsLetter(r) || unicode.IsNumber(r) || unicode.IsMark(r) || strings.ContainsRune("@/#", r) ||
				(r == '.' && end+1 < len(runes) && (unicode.IsLetter(runes[end+1]) || unicode.IsDigit(runes[end+1]))) {
				continue
			}
		}
		handle := strings.ToLower(string(runes[i+1 : end]))
		if !seen[handle] {
			seen[handle] = true
			handles = append(handles, handle)
		}
	}
	return handles
}

// a names the recipient or candidate author. Review grants never escape
// the isolated store-review database.
func nativeCommunityMentionTier(ctx context.Context, tx *sql.Tx, elite bool) (string, error) {
	filter := "g.kind IN ('pro','elite','legacy')"
	reviewFilter := "v.tier IN ('pro','elite')"
	if elite {
		filter = "g.kind IN ('elite','legacy')"
		reviewFilter = "v.tier='elite'"
	}
	review := ""
	if inStoreReviewContext(ctx) {
		if err := requireStoreReviewDatabase(ctx, tx); err != nil {
			return "", err
		}
		filter = "g.kind='legacy'"
		review = " OR EXISTS(SELECT 1 FROM native_store_review_memberships v WHERE v.account_id=a.id AND " + reviewFilter + " AND v.expires_at>clock_timestamp())"
	}
	return "(EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND " + filter +
		" AND g.issued_at<=now() AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now()))" + review + ")", nil
}

func recordNativeCommunityMentions(ctx context.Context, tx *sql.Tx, owner string, c community, m communityMessage) error {
	handles := nativeCommunityMentionHandles(m.Body)
	if len(handles) == 0 {
		return nil
	}
	ready, err := nativeCommunityMentionAvailable(ctx, tx)
	if err != nil || !ready {
		return err
	}
	body, err := json.Marshal(handles)
	if err != nil {
		return err
	}
	stage,err:=nativeMentionStage(ctx,tx,true);if err!=nil{return err}
	if stage.mode=="off"{return nil}
	args:=[]any{m.ID,owner,c.ID,string(body),c.CreatorID}
	eligible := "true"
	if c.LegacyOnly {
		eligible = `EXISTS(SELECT 1 FROM membership_grants g WHERE g.account_id=a.id AND g.kind='legacy'
			AND g.issued_at<=now() AND (g.expires_at IS NULL OR g.expires_at>now()) AND (g.revoked_at IS NULL OR g.revoked_at>now()))
			AND NOT EXISTS(SELECT 1 FROM native_legacy_lounge_exclusions x WHERE x.community_id=$3 AND x.account_id=a.id)`
	} else if c.Premium {
		eligible, err = nativeCommunityMentionTier(ctx, tx, false)
		if err != nil {
			return err
		}
	}
	if stage.preview(){
		tier,e:=nativeCommunityMentionTier(ctx,tx,stage.mode=="alpha")
		if e!=nil{return e}
		eligible += ` AND ` + tier + ` AND EXISTS(SELECT 1 FROM native_preview_enrollments enroll
		 WHERE enroll.account_id=a.id AND enroll.feature='community-mentions' AND enroll.stage=$6
		 AND enroll.stage_revision=$7 AND enroll.enabled)`
		args=append(args,stage.mode,stage.revision)
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO native_community_mentions(message_id,recipient_id,community_id,created_at,recipient_joined_at)
		SELECT msg.id,a.id,msg.community_id,msg.created_at,member.joined_at
		FROM community_messages msg
		JOIN community_members member ON member.community_id=msg.community_id AND member.state='joined' AND member.joined_at<=msg.created_at
		JOIN accounts a ON a.id=member.account_id AND a.id<>$2
		WHERE msg.id=$1 AND msg.sender_id=$2 AND msg.community_id=$3 AND a.username IN (SELECT jsonb_array_elements_text($4::jsonb))
		AND `+eligible+`
		AND NOT EXISTS(SELECT 1 FROM blocks b WHERE
		 (b.blocker=$2 AND b.blocked=a.id) OR (b.blocked=$2 AND b.blocker=a.id) OR
		 (b.blocker=$5 AND b.blocked=a.id) OR (b.blocked=$5 AND b.blocker=a.id))
		ON CONFLICT(message_id,recipient_id) DO NOTHING`, args...)
	return err
}

type nativeCommunityMentionCursor struct {
	Owner, Community, Key string
	Before, Expires       time.Time
}

func (s *server) nativeCommunityMentionMAC(data []byte) []byte {
	mac := hmac.New(sha256.New, s.secret)
	mac.Write([]byte("native-community-mentions-v1:"))
	mac.Write(data)
	return mac.Sum(nil)
}
func (s *server) readNativeCommunityMentionCursor(raw, owner, id string) (nativeCommunityMentionCursor, error) {
	var c nativeCommunityMentionCursor
	if raw == "" {
		return c, nil
	}
	bad := fail(400, "Invalid mentions page.")
	part, signature, ok := strings.Cut(raw, ".")
	if !ok || len(raw) > 1400 {
		return c, bad
	}
	body, err := base64.RawURLEncoding.DecodeString(part)
	if err != nil {
		return c, bad
	}
	sum, err := base64.RawURLEncoding.DecodeString(signature)
	if err != nil || !hmac.Equal(sum, s.nativeCommunityMentionMAC(body)) {
		return c, bad
	}
	if json.Unmarshal(body, &c) != nil || c.Owner != owner || c.Community != id || !validCommunityID(c.Key) ||
		c.Before.IsZero() || c.Expires.IsZero() {
		return c, bad
	}
	if !c.Expires.After(time.Now()) {
		return c, fail(410, "Mentions page expired. Return to recent mentions.")
	}
	return c, nil
}

type nativeCommunityMentionRow struct {
	ID         string    `json:"id"`
	Name       string    `json:"name"`
	Body       string    `json:"body"`
	CreatedAt  time.Time `json:"createdAt"`
	Priority   bool      `json:"priority"`
	sender     string
}

func (s *server) nativeCommunityMentions(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	id := r.PathValue("community")
	if !validCommunityID(id) {
		return fail(404, "Community unavailable.")
	}
	raw := r.URL.Query().Get("before")
	cursor, err := s.readNativeCommunityMentionCursor(raw, owner, id)
	if err != nil {
		return err
	}
	ctx := r.Context()
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	entry, err := lockCommunity(ctx, tx, r, owner, id)
	if err != nil {
		return err
	}
	if err = communityAccess(ctx, tx, owner, entry); err != nil {
		return err
	}
	ready, err := nativeCommunityMentionAvailable(ctx, tx)
	if err != nil {
		return err
	}
	if !ready {
		return fail(404, "Community mentions unavailable.")
	}
	stage,err:=nativeMentionStage(ctx,tx,false);if err!=nil{return err}
	deadline,err:=nativeMentionsEntitlement(ctx,tx,owner,stage)
	if err!=nil{return err}
	if !deadline.After(time.Now()){return fail(404,"Community mentions unavailable.")}
	boosted, err := nativeCommunityMentionTier(ctx, tx, true)
	if err != nil {
		return err
	}
	rows, err := tx.QueryContext(ctx, `SELECT m.id,a.name,m.body,x.created_at,a.id,`+boosted+`
		FROM native_community_mentions x
		JOIN community_members own ON own.community_id=x.community_id AND own.account_id=x.recipient_id AND own.state='joined'
		 AND own.joined_at=x.recipient_joined_at
		JOIN community_messages m ON m.id=x.message_id AND m.community_id=x.community_id
		JOIN accounts a ON a.id=m.sender_id
		WHERE x.community_id=$1 AND x.recipient_id=$2 AND `+visibleCommunityMessage+` AND x.created_at>=now()-interval '30 days'
		AND ($3='' OR (x.created_at,x.message_id)<($4,$3))
		AND EXISTS(SELECT 1 FROM community_members cm WHERE cm.community_id=$1 AND cm.account_id=a.id AND cm.state='joined' AND cm.joined_at<=x.created_at)
		AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=a.id) OR (b.blocked=$2 AND b.blocker=a.id))
		ORDER BY x.created_at DESC,x.message_id DESC LIMIT $5`, id, owner, cursor.Key, cursor.Before, nativeCommunityMentionPageSize+1)
	if err != nil {
		return err
	}
	items := []nativeCommunityMentionRow{}
	for rows.Next() {
		var row nativeCommunityMentionRow
		if err = rows.Scan(&row.ID, &row.Name, &row.Body, &row.CreatedAt, &row.sender, &row.Priority); err != nil {
			rows.Close()
			return err
		}
		items = append(items, row)
	}
	err = rows.Err()
	rows.Close()
	if err != nil {
		return err
	}
	var next string
	if len(items) > nativeCommunityMentionPageSize {
		items = items[:nativeCommunityMentionPageSize]
		last := items[len(items)-1]
		expiry := cursor.Expires
		if raw == "" {
			expiry = time.Now().Add(15 * time.Minute)
		}
		data, e := json.Marshal(nativeCommunityMentionCursor{Owner: owner, Community: id, Key: last.ID, Before: last.CreatedAt, Expires: expiry})
		if e != nil {
			return e
		}
		next = base64.RawURLEncoding.EncodeToString(data) + "." + base64.RawURLEncoding.EncodeToString(s.nativeCommunityMentionMAC(data))
	}
	// Rank only within a chronological page; preserve one placement per
	// eligible author and a majority of the page for unranked mentions.
	placed := map[string]bool{}
	for i := range items {
		row := &items[i]
		if row.Priority && !placed[row.sender] && len(placed) < 8 {
			placed[row.sender] = true
		} else {
			row.Priority = false
		}
	}
	sort.SliceStable(items, func(i, j int) bool { return items[i].Priority && !items[j].Priority })
	if err = tx.Commit(); err != nil {
		return err
	}
	remaining:=time.Until(deadline).Milliseconds()
	if remaining<=0{return fail(404,"Community mentions unavailable.")}
	respond(w, 200, map[string]any{"version": 1, "ownerId": owner, "communityId": id, "before": raw, "next": next, "mentions": items,"displayForMillis":remaining})
	return nil
}


// Expire resolved handles independently of ordinary community chat retention.
func (s *server) pruneNativeCommunityMentions(ctx context.Context) {
	var ready bool
	if s.db.QueryRowContext(ctx, "SELECT to_regclass('native_community_mentions') IS NOT NULL").Scan(&ready) != nil || !ready {
		return
	}
	_, _ = s.db.ExecContext(ctx, `WITH expired AS (
		SELECT message_id,recipient_id FROM native_community_mentions
		WHERE created_at<now()-interval '30 days'
		ORDER BY created_at LIMIT 4000 FOR UPDATE SKIP LOCKED
	) DELETE FROM native_community_mentions m USING expired
	WHERE m.message_id=expired.message_id AND m.recipient_id=expired.recipient_id`)
}

package main

import (
	"crypto/hmac"
	"encoding/hex"
	"encoding/json"
	"database/sql"
	"net/http"
	"strconv"
	"strings"
	"time"
)

const globalPageSize = 40

const globalHistoryBase = "SELECT " + globalColumns +
	" FROM global_messages m JOIN accounts a ON a.id=m.author_id WHERE " + globalVisible
const globalPreciseOrder = ` ORDER BY m.created_at DESC,m.id COLLATE "C" DESC LIMIT 41`
const globalPreciseBefore = ` AND (m.created_at,m.id COLLATE "C")<($2,$3)`

// The previous feed sorted by truncated milliseconds then ID. Existing
// cursors keep that order for their whole traversal; new traversals use the
// real PostgreSQL timestamp so posts in the same millisecond stay in order.
const globalLegacyOrder = " ORDER BY date_trunc('milliseconds',m.created_at) DESC,m.id DESC LIMIT 41"
const globalLegacyBefore = " AND (date_trunc('milliseconds',m.created_at),m.id)<($2,$3)"

type globalHistoryCursor struct {
	at     time.Time
	id     string
	legacy bool
}

func parseGlobalHistoryCursor(value string, now time.Time) (globalHistoryCursor, error) {
	if value == "" {
		return globalHistoryCursor{}, nil
	}
	var cursor globalHistoryCursor
	timestamp, id, ok := strings.Cut(value, ".")
	if !ok || len(timestamp) == 0 || len(timestamp) > 20 || !uuidRE.MatchString(id) {
		return cursor, fail(400, "Invalid cursor.")
	}
	cursor.legacy = !strings.HasPrefix(timestamp, "u")
	if !cursor.legacy {
		timestamp = timestamp[1:]
	}
	for _, c := range timestamp {
		if c < '0' || c > '9' {
			return globalHistoryCursor{}, fail(400, "Invalid cursor.")
		}
	}
	stamp, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return globalHistoryCursor{}, fail(400, "Invalid cursor.")
	}
	if cursor.legacy {
		cursor.at = time.UnixMilli(stamp).UTC()
	} else {
		cursor.at = time.UnixMicro(stamp).UTC()
	}
	if cursor.at.After(now.AddDate(1, 0, 0)) {
		return globalHistoryCursor{}, fail(400, "Invalid cursor.")
	}
	cursor.id = id
	return cursor, nil
}

func (c globalHistoryCursor) next(m globalMessage) string {
	if c.legacy {
		return strconv.FormatInt(m.CreatedAt.UnixMilli(), 10) + "." + m.ID
	}
	return "u" + strconv.FormatInt(m.CreatedAt.UnixMicro(), 10) + "." + m.ID
}

func (c globalHistoryCursor) query(owner string) (string, []any) {
	if c.id == "" {
		return globalHistoryBase + globalPreciseOrder, []any{owner}
	}
	args := []any{owner, c.at, c.id}
	if c.legacy {
		return globalHistoryBase + globalLegacyBefore + globalLegacyOrder, args
	}
	return globalHistoryBase + globalPreciseBefore + globalPreciseOrder, args
}

func (s *server) globalRead(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	owner, err := s.actor(r)
	if err != nil {
		return err
	}
	query := r.URL.Query()
	if len(query["before"]) > 1 {
		return fail(400, "Invalid cursor.")
	}
	before := query.Get("before")
	known := query.Get("snapshot")
	if query.Has("snapshot") {
		if len(query["snapshot"]) != 1 || len(known) != 64 {
			return fail(400, "Invalid Global Chat snapshot.")
		}
		if _, err := hex.DecodeString(known); err != nil {
			return fail(400, "Invalid Global Chat snapshot.")
		}
	}
	cursor, err := parseGlobalHistoryCursor(before, time.Now())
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
	joined, suspended, err := globalState(ctx, tx, owner)
	if err != nil {
		return err
	}
	membership, err := s.readGlobalMembership(ctx, tx, owner, joined, suspended)
	if err != nil {
		return err
	}
	items := []globalMessage{}
	var next *string
	if joined && !suspended {
		query, args := cursor.query(owner)
		rows, err := tx.QueryContext(ctx, query, args...)
		if err != nil {
			return err
		}
		defer rows.Close()
		for rows.Next() {
			message, err := scanGlobal(rows)
			if err != nil {
				return err
			}
			items = append(items, message)
		}
		if err := rows.Err(); err != nil {
			return err
		}
		if err := rows.Close(); err != nil {
			return err
		}
		if len(items) > globalPageSize {
			items = items[:globalPageSize]
			nextValue := cursor.next(items[globalPageSize-1])
			next = &nextValue
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	// Fingerprint only the newly authorized, filtered projection, not hidden
	// rows or global counters. Changing membership, blocks, a visible row or
	// its name/handle, pagination or rules invalidates this viewer's proof.
	projection, err := json.Marshal(struct {
		Joined, Suspended, CanRemove bool
		Next                        *string
		Messages                    []globalMessage
		MembershipRevision          string
	}{joined, suspended, true, next, items, membership.Revision})
	if err != nil {
		return err
	}
	token := s.digest("native-global-feed-snapshot-v1", owner, before, globalRules, string(projection))
	unchanged := known != "" && hmac.Equal([]byte(token), []byte(known))
	if unchanged {
		items = []globalMessage{}
	}
	respond(w, http.StatusOK, map[string]any{
		"viewerId": owner, "joined": joined, "suspended": suspended, "rulesVersion": globalRules,
		"messages": items, "nextCursor": next, "canRemoveOwnMessages": true,
		"feedSnapshotVersion": 1, "requestedBefore": before, "snapshotToken": token, "unchanged": unchanged,
		"membership": membership,
	})
	return nil
}

package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "net/url"
 "slices"
 "strconv"
 "strings"
 "time"
)

type nativeHistoryPosition struct {
 ID string `json:"id"`
 CreatedAt time.Time `json:"createdAt"`
}

func nativeHistoryID(id string) bool {
 return len(id) > 0 && len(id) <= 256 && strings.TrimSpace(id) == id &&
  !strings.HasPrefix(id, "local_") && !strings.ContainsRune(id, 0)
}

func nativeReadPosition(q url.Values, name string) (*nativeHistoryPosition, error) {
 if !q.Has(name) && !q.Has(name+"Id") {
  return nil, nil
 }
 id := q.Get(name+"Id")
 at, err := time.Parse(time.RFC3339Nano, q.Get(name))
 if err != nil || !nativeHistoryID(id) {
  return nil, fail(http.StatusBadRequest, "Invalid history position.")
 }
 return &nativeHistoryPosition{ID: id, CreatedAt: at.UTC()}, nil
}

func nativeHistoryPositionOf(m message) *nativeHistoryPosition {
 return &nativeHistoryPosition{ID: m.ID, CreatedAt: m.CreatedAt.UTC()}
}

// Keep visible tombstones in navigation pages, but do not select expired
// messages. The canonical projector strips all content and media from tombstones.
const nativeHistoryFilter = "m.room_id=$1 AND (m.expires_at IS NULL OR m.expires_at>now())"
const nativeHistoryTuple = `(m.created_at,m.id COLLATE "C")`
const nativeHistoryBoundary = `($3::timestamptz,$4::text COLLATE "C")`
const nativeHistoryThread = " AND m.native_parent_id IS NOT DISTINCT FROM NULLIF($2::text,'')"

func nativeHistorySide(ctx context.Context, tx *sql.Tx, room, thread string, pos *nativeHistoryPosition, older, inclusive bool, limit int) ([]message, error) {
 out := make([]message, 0, limit)
 if limit == 0 {
  return out, nil
 }
 direction, comparison := " ASC", ">"
 if older {
  direction, comparison = " DESC", "<"
 } else if inclusive {
  comparison = ">="
 }
 query := "SELECT "+messageColumns+" FROM messages m WHERE "+nativeHistoryFilter+nativeHistoryThread
 args := []any{room,thread}
 if pos != nil {
  query += " AND "+nativeHistoryTuple+comparison+nativeHistoryBoundary
  args = append(args, pos.CreatedAt, pos.ID)
 }
 query += ` ORDER BY m.created_at`+direction+`,m.id COLLATE "C"`+direction+" LIMIT $"+strconv.Itoa(len(args)+1)
 args = append(args, limit)
 rows, err := tx.QueryContext(ctx, query, args...)
 if err != nil { return nil, err }
 defer rows.Close()
 for rows.Next() {
  m, err := scanMessage(rows)
  if err != nil { return nil, err }
  out = append(out, m)
 }
 return out, rows.Err()
}

func nativeHistoryHasSide(ctx context.Context, tx *sql.Tx, room, thread string, pos *nativeHistoryPosition, older bool) (bool, error) {
 if pos == nil { return false, nil }
 comparison := ">"
 if older { comparison = "<" }
 var hasSide bool
 err := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM messages m WHERE "+nativeHistoryFilter+nativeHistoryThread+
  " AND "+nativeHistoryTuple+comparison+nativeHistoryBoundary+")", room, thread, pos.CreatedAt, pos.ID).Scan(&hasSide)
 return hasSide, err
}

// Both native apps call this endpoint for search-result jumps and when they
// reopen a position in a room's history. Read everything at one consistent
// snapshot; a cursor is a tuple, not a requirement that its row still exists.
func (s *server) nativeMessageWindow(w http.ResponseWriter, r *http.Request) error {
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner, err := s.actor(r)
 if err != nil { return err }
 if err := nativeUser(r, owner); err != nil { return err }
 room := r.PathValue("room")
 if !nativeHistoryID(room) { return fail(http.StatusBadRequest, "Invalid conversation identity.") }
 q := r.URL.Query()
 thread := q.Get("threadId")
 if q.Has("threadId") && !nativeCursorID.MatchString(thread) { return fail(400,"Invalid thread identity.") }
 limit := 60
 if q.Has("limit") {
  limit, err = strconv.Atoi(q.Get("limit"))
  if err != nil || limit < 2 || limit > 200 {
   return fail(http.StatusBadRequest, "Choose a message window between 2 and 200.")
  }
 }
 anchorID := q.Get("messageId")
 count := 0
 if q.Has("messageId") {
  if !nativeHistoryID(anchorID) { return fail(http.StatusBadRequest, "Invalid message identity.") }
  count++
 }
 before, err := nativeReadPosition(q, "before")
 if err != nil { return err }
 after, err := nativeReadPosition(q, "after")
 if err != nil { return err }
 center, err := nativeReadPosition(q, "center")
 if err != nil { return err }
 for _, pos := range []*nativeHistoryPosition{before, after, center} {
  if pos != nil { count++ }
 }
 if count > 1 { return fail(http.StatusBadRequest, "Choose only one history position.") }

 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly: true, Isolation: sql.LevelRepeatableRead})
 if err != nil { return err }
 defer tx.Rollback()
 if err = validSession(ctx, tx, r, owner); err != nil { return err }
 var allowed bool
 if err = tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM rooms r WHERE r.id=$1 AND "+nativeRoomVisible("$2")+")", room, owner).Scan(&allowed); err != nil {
  return err
 }
 if !allowed {
  if thread != "" { return threadAccess() }
  return fail(http.StatusNotFound, "Conversation unavailable.")
 }

 var parent nativeThreadReadRoot
 var rootWire, wireThread any
 if anchorID != "" && thread == "" {
  var scope *string
  err = tx.QueryRowContext(ctx,"SELECT native_parent_id FROM messages WHERE room_id=$1 AND id=$2",room,anchorID).Scan(&scope)
  if err != nil && !errors.Is(err,sql.ErrNoRows) { return err }
  if scope != nil { thread = *scope }
 }
 if thread != "" {
  parent,err = readNativeThreadRoot(ctx,tx,room,thread,wantsRetainedThread(r))
  if err != nil { return err }
  rootWire,err = projectNativeThreadReadRoot(ctx,tx,room,owner,parent)
  if err != nil { return err }
  wireThread = thread
 }

 var items []message
 var anchor message
 var wireAnchor any
 switch {
 case anchorID != "" || center != nil:
  pos := center
  split := limit/2
  if anchorID != "" {
   anchor, err = scanMessage(tx.QueryRowContext(ctx, "SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2 AND native_parent_id IS NOT DISTINCT FROM NULLIF($3::text,'')", room, anchorID, thread))
   if errors.Is(err, sql.ErrNoRows) { return fail(http.StatusNotFound, "Message not found in this conversation.") }
   if err != nil { return err }
   if anchor.DeletedAt != nil || (anchor.ExpiresAt != nil && !anchor.ExpiresAt.After(time.Now())) {
    return fail(http.StatusGone, "Message is no longer available.")
   }
   pos = nativeHistoryPositionOf(anchor)
   wireAnchor = anchor.ID
   split = (limit-1)/2
  }
  left, err := nativeHistorySide(ctx, tx, room, thread, pos, true, false, split)
  if err != nil { return err }
  slices.Reverse(left)
  items = left
  if anchorID != "" { items = append(items, anchor) }
  right, err := nativeHistorySide(ctx, tx, room, thread, pos, false, anchorID == "", limit-len(items))
  if err != nil { return err }
  items = append(items, right...)
 case after != nil:
  items, err = nativeHistorySide(ctx, tx, room, thread, after, false, false, limit)
  if err != nil { return err }
 default:
  items, err = nativeHistorySide(ctx, tx, room, thread, before, true, false, limit)
  if err != nil { return err }
  slices.Reverse(items)
 }
 var olderCursor, newerCursor *nativeHistoryPosition
 if len(items) > 0 {
  olderCursor, newerCursor = nativeHistoryPositionOf(items[0]), nativeHistoryPositionOf(items[len(items)-1])
 } else {
  pivot := before
  if pivot == nil { pivot = after }
  if pivot == nil { pivot = center }
  olderCursor, newerCursor = pivot, pivot
 }
 hasOlder, err := nativeHistoryHasSide(ctx, tx, room, thread, olderCursor, true)
 if err != nil { return err }
 hasNewer, err := nativeHistoryHasSide(ctx, tx, room, thread, newerCursor, false)
 if err != nil { return err }
 out := make([]map[string]any, 0, len(items))
 for _, m := range items {
  row, err := nativeMessage(ctx, tx, room, owner, m)
  if err != nil { return err }
  out = append(out, row)
 }
 if anchorID != "" && anchor.ExpiresAt != nil && !anchor.ExpiresAt.After(time.Now()) {
  return fail(http.StatusGone, "Message is no longer available.")
 }
 if thread != "" && !parent.readable(time.Now()) { return threadGone() }
 if err = tx.Commit(); err != nil { return err }
 respond(w, http.StatusOK, map[string]any{
  "messageWindowVersion":1,"historyScopeVersion":1,"ownerId":owner,"conversationId":room,"anchorId":wireAnchor,"threadId":wireThread,"parent":rootWire,
  "messages":out,"hasOlder":hasOlder,"hasNewer":hasNewer,"olderCursor":olderCursor,"newerCursor":newerCursor,
 })
 return nil
}

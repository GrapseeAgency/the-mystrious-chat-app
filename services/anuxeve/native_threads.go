package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strconv"
 "time"
)

type nativeThreadError struct {
 status int
 code string
 message string
}

func (e nativeThreadError) Error() string { return e.message }

func threadMissing() error {
 return nativeThreadError{http.StatusNotFound, "thread_missing", "Thread not found."}
}
func threadAccess() error {
 return nativeThreadError{http.StatusForbidden, "thread_access", "Thread access is unavailable."}
}
func threadGone() error {
 return nativeThreadError{http.StatusGone, "thread_gone", "This thread is no longer available."}
}

func availableThreadRoot(ctx context.Context, tx *sql.Tx, room, root string) (message, error) {
 m, err := scanMessage(tx.QueryRowContext(ctx, "SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2 AND native_parent_id IS NULL", room, root))
 if errors.Is(err, sql.ErrNoRows) { return m, threadMissing() }
 if err != nil { return m, err }
 if !nativeThreadRootAlive(m, time.Now()) { return m, threadGone() }
 return m, nil
}

func nativeThreadRootAlive(m message, now time.Time) bool {
 return m.DeletedAt == nil && (m.ExpiresAt == nil || m.ExpiresAt.After(now))
}

// An erased root is a read-only marker, never a valid root for sending,
// forwarding, polling, opening view-once media, or restoring drafts.
type nativeThreadReadRoot struct {
 message
 retained bool
}

func (root nativeThreadReadRoot) readable(now time.Time) bool {
 if !root.retained { return nativeThreadRootAlive(root.message, now) }
 return root.DeletedAt != nil && (root.ExpiresAt == nil || root.ExpiresAt.After(now))
}

const nativeRetainedThreadPredicate = `p.deleted_at IS NOT NULL AND p.native_account_erased_at IS NOT NULL
  AND p.native_retained_thread_operation IS NOT NULL
  AND EXISTS (SELECT 1 FROM messages child
   WHERE child.room_id=p.room_id AND child.native_parent_id=p.id
   AND child.sender_id<>p.sender_id
   AND child.deleted_at IS NULL AND (child.expires_at IS NULL OR child.expires_at>clock_timestamp()))
  AND NOT EXISTS (SELECT 1 FROM messages owned
   WHERE owned.room_id=p.room_id AND owned.native_parent_id=p.id AND owned.sender_id=p.sender_id
   AND owned.native_account_erased_at IS NULL
   AND owned.deleted_at IS NULL AND (owned.expires_at IS NULL OR owned.expires_at>clock_timestamp()))`

// Only a client opting into retained-thread semantics may receive one.
// Ordinary deletion cannot use this path. The writer still defers any
// root with live replies until clients support the entire read contract.
func readNativeThreadRoot(ctx context.Context, tx *sql.Tx, room, root string, optIn bool) (nativeThreadReadRoot, error) {
 var out nativeThreadReadRoot
 if !optIn {
  m, err := availableThreadRoot(ctx, tx, room, root)
  out.message = m
  return out, err
 }
 m, err := scanMessage(tx.QueryRowContext(ctx, "SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2 AND native_parent_id IS NULL", room, root))
 if errors.Is(err, sql.ErrNoRows) { return out, threadMissing() }
 if err != nil { return out, err }
 out.message = m
 if nativeThreadRootAlive(m,time.Now()) { return out,nil }
 if m.DeletedAt == nil || (m.ExpiresAt != nil && !m.ExpiresAt.After(time.Now())) { return out,threadGone() }
 err = tx.QueryRowContext(ctx, `SELECT EXISTS (
  SELECT 1 FROM messages p
  WHERE p.id=$2 AND p.room_id=$1 AND p.native_parent_id IS NULL
  AND `+nativeRetainedThreadPredicate+`
 )`,room,root).Scan(&out.retained)
 if err != nil { return out,err }
 if !out.readable(time.Now()) { return out,threadGone() }
 return out,nil
}

func projectNativeThreadReadRoot(ctx context.Context, tx *sql.Tx, room, owner string, root nativeThreadReadRoot) (map[string]any, error) {
 wire, err := nativeMessage(ctx,tx,room,owner,root.message)
 if err != nil { return nil,err }
 if root.retained {
  // The canonical tombstone projector already removes the body, media,
  // replies, reactions and pins. Do not grant any original-root actions.
  wire["retainedThread"] = true
  wire["sendClientId"] = nil
 }
 return wire,nil
}

func wantsRetainedThread(r *http.Request) bool {
 values := r.URL.Query()["retainedThread"]
 return len(values) == 1 && values[0] == "1"
}

// Authorize before returning root or child content. A bounded continuation
// belongs to one viewer, room and root, and cannot chase new arrivals.
func (s *server) nativeThreadPage(w http.ResponseWriter, r *http.Request) error {
 privateNativeMessageResponse(w)
 owner, err := s.actor(r)
 if err != nil { return err }
 if err := nativeUser(r, owner); err != nil { return err }
 root := r.PathValue("message")
 if !nativeCursorID.MatchString(root) { return fail(400, "Invalid thread identity.") }
 q := r.URL.Query()
 limit := 100
 if q.Has("limit") {
  limit, err = strconv.Atoi(q.Get("limit"))
  if err != nil || limit < 1 || limit > 200 { return fail(400, "Choose a thread page size between 1 and 200.") }
 }
 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, &sql.TxOptions{ReadOnly:true, Isolation:sql.LevelRepeatableRead})
 if err != nil { return err }
 defer tx.Rollback()
 if err := validSession(ctx, tx, r, owner); err != nil { return err }
 var room string
 var allowed bool
 err = tx.QueryRowContext(ctx, "SELECT r.id,"+nativeRoomVisible("$2")+" FROM messages m JOIN rooms r ON r.id=m.room_id WHERE m.id=$1", root, owner).Scan(&room,&allowed)
 if errors.Is(err,sql.ErrNoRows) { return threadMissing() }
 if err != nil { return err }
 if !allowed { return threadAccess() }
 parent, err := readNativeThreadRoot(ctx, tx, room, root, wantsRetainedThread(r))
 if err != nil { return err }

 // This token uses the existing signed tuple encoding with an isolated scope.
 scope := "thread:"+root
 if parent.retained { scope = "retained-thread:"+root }
 cursor := nativeSyncCursor{Room:room,Owner:owner,Topic:scope}
 if q.Has("cursor") {
  cursor, err = s.decodeNativeSync(q.Get("cursor"))
  if err != nil { return err }
  if cursor.Room != room || cursor.Owner != owner || cursor.Topic != scope ||
     !nativeCursorID.MatchString(cursor.AfterID) || !nativeCursorID.MatchString(cursor.UpperID) { return fail(400, "Invalid thread cursor.") }
 } else {
  err = tx.QueryRowContext(ctx, "SELECT m.created_at,m.id FROM messages m WHERE "+nativeHistoryFilter+
   ` AND m.native_parent_id=$2 ORDER BY m.created_at DESC,m.id COLLATE "C" DESC LIMIT 1`,room,root).Scan(&cursor.UpperAt,&cursor.UpperID)
  if err != nil && !errors.Is(err,sql.ErrNoRows) { return err }
 }
 batch := make([]message,0,limit+1)
 if cursor.UpperID != "" {
  rows, err := tx.QueryContext(ctx,"SELECT "+messageColumns+" FROM messages m WHERE "+nativeHistoryFilter+
   ` AND m.native_parent_id=$2 AND `+nativeHistoryTuple+`<=($3::timestamptz,$4::text COLLATE "C")
   AND ($5='' OR `+nativeHistoryTuple+`>($6::timestamptz,$5::text COLLATE "C")) ORDER BY m.created_at,m.id COLLATE "C" LIMIT $7`,
   room,root,cursor.UpperAt,cursor.UpperID,cursor.AfterID,cursor.AfterAt,limit+1)
  if err != nil { return err }
  for rows.Next() {
   row, err := scanMessage(rows)
   if err != nil { rows.Close(); return err }
   batch = append(batch,row)
  }
  err = rows.Err()
  rows.Close()
  if err != nil { return err }
 }
 more := len(batch)>limit
 var next any
 if more {
  batch = batch[:limit]
  tail := batch[len(batch)-1]
  cursor.AfterAt,cursor.AfterID = tail.CreatedAt,tail.ID
  next = s.encodeNativeSync(cursor)
 }
 rootWire, err := projectNativeThreadReadRoot(ctx,tx,room,owner,parent)
 if err != nil { return err }
 replies := make([]map[string]any,0,len(batch))
 for _, row := range batch {
  if row.ExpiresAt != nil && !row.ExpiresAt.After(time.Now()) { continue }
  wire, err := nativeMessage(ctx,tx,room,owner,row)
  if err != nil { return err }
  replies = append(replies,wire)
 }
 if !parent.readable(time.Now()) { return threadGone() }
 if err := tx.Commit(); err != nil { return err }
 respond(w,200,map[string]any{"parent":rootWire,"replies":replies,"threadPageVersion":1,"hasMore":more,"nextCursor":next})
 return nil
}

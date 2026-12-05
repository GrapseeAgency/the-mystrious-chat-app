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
 parent, err := availableThreadRoot(ctx, tx, room, root)
 if err != nil { return err }

 // This token uses the existing signed tuple encoding with an isolated scope.
 scope := "thread:"+root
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
 rootWire, err := nativeMessage(ctx,tx,room,owner,parent)
 if err != nil { return err }
 replies := make([]map[string]any,0,len(batch))
 for _, row := range batch {
  if row.ExpiresAt != nil && !row.ExpiresAt.After(time.Now()) { continue }
  wire, err := nativeMessage(ctx,tx,room,owner,row)
  if err != nil { return err }
  replies = append(replies,wire)
 }
 if !nativeThreadRootAlive(parent,time.Now()) { return threadGone() }
 if err := tx.Commit(); err != nil { return err }
 respond(w,200,map[string]any{"parent":rootWire,"replies":replies,"threadPageVersion":1,"hasMore":more,"nextCursor":next})
 return nil
}

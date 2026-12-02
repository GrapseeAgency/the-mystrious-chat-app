package main

import(
 "context"
 "encoding/json"
 "errors"
 "fmt"
 "net/http"
 "time"
)

// A bounded, authenticated SSE stream carries only a refresh hint. Each
// heartbeat revalidates the bearer; REST remains the authority for content.
// Each stream ends before the server's ordinary write deadline, and clients
// reconnect with a fresh snapshot. A rolling window avoids relying on commit
// order of PostgreSQL identity values.
func (s *server) events(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 select{case s.streams<-struct{}{}:defer func(){<-s.streams}();default:return fail(429,"Live connection capacity reached.")}
 flusher,ok:=w.(http.Flusher);if !ok{return fail(503,"Live connection unavailable.")}
 ctx,cancel:=context.WithTimeout(r.Context(),20*time.Second);defer cancel()
 w.Header().Set("Content-Type","text/event-stream")
 w.Header().Set("Cache-Control","private, no-store, no-transform")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Accel-Buffering","no")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.WriteHeader(200)
 emit:=func(kind string)bool{
  data,_:=json.Marshal(map[string]string{"ownerId":owner,"kind":kind})
  if _,e:=fmt.Fprintf(w,"event: %s\ndata: %s\n\n",kind,data);e!=nil{return false}
  flusher.Flush();return true
 }
 if !emit("refresh"){return nil}
 ticker:=time.NewTicker(1200*time.Millisecond);defer ticker.Stop()
 // A short overlap handles transactions that allocate a sequence before
 // committing. A full refresh on reconnection covers any longer overlap.
 seen:=map[int64]bool{}
 for{
  select{
  case <-ctx.Done():return nil
  case <-ticker.C:
   id,e:=s.actor(r.WithContext(ctx));if e!=nil{var denied apiError;if errors.As(e,&denied)&&denied.Status==401{emit("closed")};return nil};if id!=owner{emit("closed");return nil}
   rows,e:=s.db.QueryContext(ctx,"SELECT seq FROM account_events WHERE account_id=$1 AND created_at>now()-interval '30 seconds' ORDER BY seq DESC LIMIT 256",owner)
   if e!=nil{return nil}
   next:=map[int64]bool{};changed:=false
   for rows.Next(){var seq int64;if e=rows.Scan(&seq);e!=nil{rows.Close();return nil};next[seq]=true;if !seen[seq]{changed=true}}
   e=rows.Err();rows.Close();if e!=nil{return nil};seen=next
   if changed{if !emit("refresh"){return nil}}else{if _,e=fmt.Fprint(w,": heartbeat\n\n");e!=nil{return nil};flusher.Flush()}
  }
 }
}

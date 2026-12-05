package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
)

type trophyShelfInput struct {
 Revision int64 `json:"revision"`
 Visibility string `json:"visibility"`
 Featured string `json:"featured"`
 saved bool
}

func readTrophyShelf(ctx context.Context,tx *sql.Tx,subject string)(trophyShelfInput,error){
 state:=trophyShelfInput{Visibility:"private"}
 err:=tx.QueryRowContext(ctx,"SELECT revision,visibility,featured FROM native_trophy_shelves WHERE account_id=$1",subject).
  Scan(&state.Revision,&state.Visibility,&state.Featured)
 if errors.Is(err,sql.ErrNoRows){return state,nil}
 state.saved=err==nil
 return state,err
}

func nativeOwnedTrophies(ctx context.Context,tx *sql.Tx,subject string)([]string,error){
 rows,err:=tx.QueryContext(ctx,`SELECT kind FROM collectibles WHERE account_id=$1
  AND kind IN ('connections-100','loyalty-6-months') ORDER BY kind`,subject)
 if err!=nil{return nil,err};defer rows.Close()
 earned:=[]string{}
 for rows.Next(){var key string;if err=rows.Scan(&key);err!=nil{return nil,err};earned=append(earned,key)}
 return earned,rows.Err()
}

func(s *server) nativeTrophyShelf(w http.ResponseWriter,r *http.Request)error{
 viewer,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context();subject:=r.PathValue("subject")
 hide:=r.Method==http.MethodPatch
 write:=r.Method==http.MethodPost||hide
 if write&&subject!=viewer{return fail(403,"Only the owner can arrange this shelf.")}
 opts:=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}
 if write{opts=nil}
 tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
 if write{if err=lockAccounts(ctx,tx,viewer);err!=nil{return err}}
 if err=validSession(ctx,tx,r,viewer);err!=nil{return err}
 if err=expressionAudience(ctx,tx,viewer,subject);err!=nil{return err}
 var supported bool
 if err=tx.QueryRowContext(ctx,"SELECT to_regclass('native_trophy_shelves') IS NOT NULL").Scan(&supported);err!=nil{return err}
 if !supported{return fail(404,"Trophy shelf unavailable.")}
 membership,err:=membershipAt(ctx,tx,subject);if err!=nil{return err}
 eligible:=oneOf(membership.Tier,"elite","legacy")
 if !eligible&&(viewer!=subject||write&&!hide){return fail(404,"Trophy shelf unavailable.")}
 state,err:=readTrophyShelf(ctx,tx,subject);if err!=nil{return err}
 if (!eligible||hide)&&!state.saved{return fail(404,"Trophy shelf unavailable.")}
 if viewer!=subject&&state.Visibility!="connections"{return fail(404,"Trophy shelf unavailable.")}
 if hide{
  var b struct{ Expected *int64 `json:"expectedRevision"` }
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Expected==nil||*b.Expected<0||*b.Expected>=1<<62{return fail(400,"Review the current shelf before making it private.")}
  if *b.Expected!=state.Revision{return fail(409,"The shelf changed. Refresh it before updating privacy.")}
  if state.Visibility!="private"{
   state.Revision++;state.Visibility="private"
   if _,err=tx.ExecContext(ctx,"UPDATE native_trophy_shelves SET visibility='private',revision=$2 WHERE account_id=$1",subject,state.Revision);err!=nil{return err}
  }
 }
 earned:=[]string{}
 if eligible{
  earned,err=nativeOwnedTrophies(ctx,tx,subject);if err!=nil{return err}
 }
 if write&&!hide{
  var b trophyShelfInput
  if err=decode(w,r,&b);err!=nil{return err}
  if b.Revision<0||b.Revision>=1<<62||!oneOf(b.Visibility,"connections","private")||
     (b.Featured!=""&&!oneOf(b.Featured,earned...)){return fail(400,"Choose an earned trophy.")}
  if b.Revision!=state.Revision{return fail(409,"The shelf changed. Refresh it before saving.")}
  next:=state.Revision+1
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_trophy_shelves (account_id,revision,visibility,featured) VALUES ($1,$2,$3,$4)
   ON CONFLICT(account_id) DO UPDATE SET revision=excluded.revision,visibility=excluded.visibility,featured=excluded.featured`,
   subject,next,b.Visibility,b.Featured);err!=nil{return err}
  state=trophyShelfInput{Revision:next,Visibility:b.Visibility,Featured:b.Featured}
 }
 if state.Featured!=""&&!oneOf(state.Featured,earned...){state.Featured=""}
 if err=tx.Commit();err!=nil{return err}
 w.Header().Set("Cache-Control","private, no-store");w.Header().Set("Vary","Authorization")
 respond(w,200,map[string]any{"version":1,"viewerId":viewer,"subjectId":subject,"canEdit":viewer==subject&&eligible,
  "dormant":!eligible,"revision":state.Revision,"visibility":state.Visibility,"featured":state.Featured,"earned":earned})
 return nil
}

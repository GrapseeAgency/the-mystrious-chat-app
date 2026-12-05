package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
)

var nativeNotebookTag=regexp.MustCompile(`^s_[0-9a-f]{32}$`)
func nativeNotebookID(id string)bool{return nativeNotebookTag.MatchString(id)}

func nativeNotebookOwner(ctx context.Context,tx *sql.Tx,owner,room string)error{
 var allowed bool
 err:=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_notebooks b WHERE b.owner_id=$1 AND b.room_id=$2)`,owner,room).Scan(&allowed)
 if err!=nil{return err}
 if !allowed{return fail(404,"Notebook unavailable.")}
 return nil
}

func(s *server) openNativeNotebook(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r)
 if err!=nil{return err}
 var b struct{Owner string `json:"userId"`}
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"The notebook belongs to the signed-in account.")}
 ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 var ready bool
 if err=tx.QueryRowContext(ctx,`SELECT to_regclass('native_notebooks') IS NOT NULL AND
  to_regprocedure('anuxeve_guard_native_notebook_member()') IS NOT NULL`).Scan(&ready);err!=nil{return err}
 if !ready{return fail(503,"Note to Self is not available yet.")}
 var room string
 err=tx.QueryRowContext(ctx,`SELECT room_id FROM native_notebooks WHERE owner_id=$1`,owner).Scan(&room)
 created:=errors.Is(err,sql.ErrNoRows)
 if created{
  key,err:=randomHex(16);if err!=nil{return err};room="s_"+key
  if _,err=tx.ExecContext(ctx,`INSERT INTO rooms(id,group_name) VALUES($1,'Note to Self')`,room);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_notebooks(owner_id,room_id) VALUES($1,$2)`,owner,room);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_group_members(room_id,account_id,role) VALUES($1,$2,'admin')`,room,owner);err!=nil{return err}
 }else if err!=nil{return err}
 summary,err:=nativeSummary(ctx,tx,room,owner)
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 status:=200;if created{status=201}
 respond(w,status,map[string]any{"notebookReceiptVersion":1,"userId":owner,"conversation":summary})
 return nil
}

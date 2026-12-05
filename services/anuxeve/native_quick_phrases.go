package main

import (
 "context"
 "crypto/sha256"
 "database/sql"
 "encoding/json"
 "errors"
 "fmt"
 "net/http"
 "regexp"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

var nativePhraseID = regexp.MustCompile(`^qp_[0-9a-f]{32}$`)

type nativePhrase struct {
 ID string `json:"id"`
 Text string `json:"text"`
 Position int64 `json:"position"`
 Revision int64 `json:"phraseRevision"`
}
type nativePhraseInput struct {
 ID string `json:"phraseId"`
 Text string `json:"text"`
 ClientID string `json:"clientId"`
 Expected int64 `json:"expectedRevision"`
}

func nativePhrasesReady(ctx context.Context,tx *sql.Tx)error{
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_phrase_lists') IS NOT NULL
 AND to_regclass('native_quick_phrases') IS NOT NULL AND to_regclass('native_phrase_operations') IS NOT NULL`).Scan(&ready)
 if err!=nil{return err};if !ready{return fail(503,"Quick phrases are not available yet.")};return nil
}
func nativePhraseListRevision(ctx context.Context,tx *sql.Tx,owner string,changed bool)(int64,error){
 query:=`SELECT coalesce((SELECT revision FROM native_phrase_lists WHERE account_id=$1),0)`
 if changed {query=`UPDATE native_phrase_lists SET revision=revision+1 WHERE account_id=$1 RETURNING revision`}
 var rev int64;err:=tx.QueryRowContext(ctx,query,owner).Scan(&rev);return rev,err
}

func (s *server) nativeQuickPhrases(w http.ResponseWriter,r *http.Request)error{
 w.Header().Set("Cache-Control","private, no-store");w.Header().Add("Vary","Authorization")
 owner,err:=s.actor(r);if err!=nil{return err}
 if r.PathValue("owner")!=owner{return fail(403,"Quick phrases belong to the signed-in account.")}
 ctx:=r.Context()
 if r.Method==http.MethodGet{
  tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
  if err=validSession(ctx,tx,r,owner);err!=nil{return err}
  if err=nativePhrasesReady(ctx,tx);err!=nil{return err}
  rev,err:=nativePhraseListRevision(ctx,tx,owner,false);if err!=nil{return err}
  rows,err:=tx.QueryContext(ctx,`SELECT id,phrase,position,revision FROM native_quick_phrases WHERE account_id=$1 ORDER BY position,id LIMIT 13`,owner)
  if err!=nil{return err};defer rows.Close()
  phrases:=[]nativePhrase{}
  for rows.Next(){var phrase nativePhrase;if err=rows.Scan(&phrase.ID,&phrase.Text,&phrase.Position,&phrase.Revision);err!=nil{return err};phrases=append(phrases,phrase)}
  if err=rows.Err();err!=nil{return err};rows.Close()
  if len(phrases)>12{return fail(409,"This phrase list requires repair. No partial list was loaded.")}
  if err=tx.Commit();err!=nil{return err}
  respond(w,200,map[string]any{"phrasesVersion":1,"userId":owner,"listRev":rev,"phrases":phrases});return nil
 }
 var b nativePhraseInput
 action:="create"
 switch r.Method {
 case http.MethodPost,http.MethodPatch:
  if err=decode(w,r,&b);err!=nil{return err}
  if r.Method==http.MethodPatch{action="edit"}
 case http.MethodDelete:
  action="delete"
  q:=r.URL.Query();b.ID,b.ClientID=q.Get("phraseId"),q.Get("clientId")
  b.Expected,_=strconv.ParseInt(q.Get("expectedRevision"),10,64)
 default:return fail(405,"Quick-phrase action unavailable.")
 }
 b.Text=strings.TrimSpace(b.Text)
 if !clientIDRE.MatchString(b.ClientID) ||
  (action!="delete" && (b.Text=="" || utf8.RuneCountInString(b.Text)>120 || strings.ContainsRune(b.Text,0))) ||
  (action=="create" && (b.ID!="" || b.Expected!=0)) ||
  (action!="create" && (!nativePhraseID.MatchString(b.ID) || b.Expected<1)){
   return fail(400,"Review the phrase or use a phrase of 1 to 120 characters.")
  }
 if err=s.throttle(ctx,"native-quick-phrase-change",owner,40,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativePhrasesReady(ctx,tx);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,`INSERT INTO native_phrase_lists(account_id) VALUES($1) ON CONFLICT DO NOTHING`,owner);err!=nil{return err}
 payload,_:=json.Marshal([]any{action,b.ID,b.Expected,b.Text});digest:=fmt.Sprintf("%x",sha256.Sum256(payload))
 var priorAction,id,priorDigest string
 err=tx.QueryRowContext(ctx,`SELECT action,phrase_id,digest FROM native_phrase_operations WHERE account_id=$1 AND client_id=$2`,
  owner,b.ClientID).Scan(&priorAction,&id,&priorDigest)
 replay:=err==nil
 if replay {
  if priorAction!=action || action!="create" && id!=b.ID{return fail(409,"This phrase operation already has different details.")}
  if priorDigest=="" && action!="delete" {
   if err=tx.Commit();err!=nil{return err}
   respond(w,410,map[string]any{"error":"This phrase was deleted.","code":"phrase_operation_gone","phrasesVersion":1,"userId":owner,"clientId":b.ClientID})
   return nil
  }
  if priorDigest!=digest{return fail(409,"This phrase operation has different details.")}
 }else if !errors.Is(err,sql.ErrNoRows){return err}
 changed:=false
 var oldRevision int64
 if !replay {
  switch action {
  case "create":
   var count,position int64
   if err=tx.QueryRowContext(ctx,`SELECT count(*),coalesce(max(position),-1)+1 FROM native_quick_phrases WHERE account_id=$1`,owner).Scan(&count,&position);err!=nil{return err}
   if count>=12 || position>2147483647{return fail(409,"You can save up to 12 quick phrases.")}
   key,err:=randomHex(16);if err!=nil{return err};id="qp_"+key
   if _,err=tx.ExecContext(ctx,`INSERT INTO native_quick_phrases(id,account_id,phrase,position) VALUES($1,$2,$3,$4)`,id,owner,b.Text,position);err!=nil{return err}
   changed=true
  case "edit","delete":
   id=b.ID
   var existing string
   err=tx.QueryRowContext(ctx,`SELECT revision,phrase FROM native_quick_phrases WHERE id=$1 AND account_id=$2 FOR UPDATE`,id,owner).Scan(&oldRevision,&existing)
   if errors.Is(err,sql.ErrNoRows){return fail(404,"Phrase unavailable.")}
   if err!=nil{return err}
   if oldRevision!=b.Expected{return fail(409,"This phrase changed. Review it again before saving.")}
   if action=="delete"{
    if _,err=tx.ExecContext(ctx,`DELETE FROM native_quick_phrases WHERE account_id=$1 AND id=$2`,owner,id);err!=nil{return err}
    if _,err=tx.ExecContext(ctx,`UPDATE native_phrase_operations SET digest='' WHERE account_id=$1 AND phrase_id=$2 AND action<>'delete'`,owner,id);err!=nil{return err}
    changed=true
   }else if b.Text!=existing{
    if _,err=tx.ExecContext(ctx,`UPDATE native_quick_phrases SET phrase=$3,revision=revision+1 WHERE id=$1 AND account_id=$2`,id,owner,b.Text);err!=nil{return err}
    changed=true
   }
  }
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_phrase_operations(account_id,client_id,action,phrase_id,digest) VALUES($1,$2,$3,$4,$5)`,
   owner,b.ClientID,action,id,digest);err!=nil{return err}
 }
 revision,err:=nativePhraseListRevision(ctx,tx,owner,changed);if err!=nil{return err}
 receipt:=map[string]any{"phrasesVersion":1,"userId":owner,"clientId":b.ClientID,"phraseId":id,"listRev":revision,"replayed":replay}
 if action=="delete"{receipt["ok"],receipt["deleted"],receipt["previousRevision"]=true,true,b.Expected}else{
  var phrase nativePhrase
  if err=tx.QueryRowContext(ctx,`SELECT id,phrase,position,revision FROM native_quick_phrases WHERE id=$1 AND account_id=$2`,id,owner).
   Scan(&phrase.ID,&phrase.Text,&phrase.Position,&phrase.Revision);err!=nil{return err}
  receipt["phrase"]=phrase
  if action=="edit"{receipt["previousRevision"]=b.Expected}
 }
 if err=tx.Commit();err!=nil{return err}
 status:=200;if action=="create"&&!replay{status=201}
 respond(w,status,receipt);return nil
}

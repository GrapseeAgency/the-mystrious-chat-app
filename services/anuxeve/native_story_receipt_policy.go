package main

import (
 "context"
 "crypto/hmac"
 "database/sql"
 "encoding/base64"
 "encoding/json"
 "net/http"
 "strings"
 "time"
)

// This signed input remembers what was allowed at presentation time. It is
// not presentational access: writing still requires the same viewer, author,
// Story and current audience. A missing or changed policy is private-only.
type nativeStoryReceiptPolicy struct{
 Version int `json:"v"`
 Viewer string `json:"viewer"`
 Story string `json:"story"`
 Author string `json:"author"`
 Revision int64 `json:"revision"`
 Shared bool `json:"shared"`
 Expires time.Time `json:"expires"`
}

func nativeStoryReceiptPreference(ctx context.Context,tx *sql.Tx,viewer string)(bool,int64,error){
 var share bool;var revision int64
 err:=tx.QueryRowContext(ctx,`SELECT a.story_receipts,coalesce(s.revision,0)
  FROM accounts a LEFT JOIN native_settings_stamps s ON s.account_id=a.id AND s.field='storyViewReceipts'
  WHERE a.id=$1`,viewer).Scan(&share,&revision)
 return share,revision,err
}

func(s *server) signNativeStoryReceiptPolicy(ctx context.Context,tx *sql.Tx,viewer,story,author string,expires time.Time)(string,error){
 share,revision,err:=nativeStoryReceiptPreference(ctx,tx,viewer)
 if err!=nil{return "",err}
 policy:=nativeStoryReceiptPolicy{Version:1,Viewer:viewer,Story:story,Author:author,
  Revision:revision,Shared:share&&viewer!=author,Expires:expires.UTC()}
 raw,err:=json.Marshal(policy);if err!=nil{return "",err}
 body:=base64.RawURLEncoding.EncodeToString(raw)
 return body+"."+s.digest("native-story-receipt-policy-v1",body),nil
}

func(s *server) nativeStoryMayShare(ctx context.Context,tx *sql.Tx,raw,viewer,story,author string)(bool,error){
 if raw==""||len(raw)>2048||viewer==author{return false,nil}
 body,sig,ok:=strings.Cut(raw,".")
 if !ok||!hmac.Equal([]byte(sig),[]byte(s.digest("native-story-receipt-policy-v1",body))){return false,nil}
 b,err:=base64.RawURLEncoding.DecodeString(body);if err!=nil{return false,nil}
 var policy nativeStoryReceiptPolicy
 if json.Unmarshal(b,&policy)!=nil||policy.Version!=1||policy.Viewer!=viewer||
  policy.Story!=story||policy.Author!=author||!policy.Shared||!policy.Expires.After(time.Now()){
  return false,nil
 }
 share,revision,err:=nativeStoryReceiptPreference(ctx,tx,viewer)
 return share&&revision==policy.Revision,err
}

func nativeStoryPersonalSeenReady(ctx context.Context,tx *sql.Tx)(bool,error){
 var ready bool
 err:=tx.QueryRowContext(ctx,"SELECT to_regclass('native_story_personal_seen') IS NOT NULL").Scan(&ready)
 return ready,err
}

func recordNativeStoryPersonalSeen(ctx context.Context,tx *sql.Tx,viewer,story,author string)error{
 if viewer==author{return nil}
 ready,err:=nativeStoryPersonalSeenReady(ctx,tx)
 if err!=nil{return err}
 if !ready{return fail(http.StatusServiceUnavailable,"Story view storage is unavailable.")}
 _,err=tx.ExecContext(ctx,`INSERT INTO native_story_personal_seen(story_id,viewer_id)
  VALUES($1,$2) ON CONFLICT(story_id,viewer_id) DO NOTHING`,story,viewer)
 return err
}

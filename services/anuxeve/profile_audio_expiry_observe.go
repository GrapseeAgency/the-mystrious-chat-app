package main

import (
	"database/sql"
	"net/http"
	"regexp"
	"strings"
)

var profileAudioStageAsset = regexp.MustCompile(`^[a-f0-9]{32}$`)
var profileAudioStageDigest = regexp.MustCompile(`^[a-f0-9]{64}$`)

// Observation only. A missing row, historical NULL or a consumed recording
// can never become "expired unused" merely because the client asked.
func (s *server) observeProfileAudioExpiry(w http.ResponseWriter,r *http.Request) error {
	privateNativeMessageResponse(w)
	owner,err:=s.actor(r)
	if err!=nil{return err}
	var input struct {
		Path string `json:"path"`
		Key string `json:"uploadKey"`
		Digest string `json:"sha256"`
	}
	if err=decode(w,r,&input);err!=nil{return err}
	raw:=strings.TrimPrefix(input.Path,"/api/uploads/")
	asset:=strings.TrimSuffix(raw,".wav")
	if raw!=asset+".wav"||!profileAudioStageAsset.MatchString(asset)||!clientIDRE.MatchString(input.Key)||
		!profileAudioStageDigest.MatchString(input.Digest){return fail(400,"Invalid profile audio recovery reference.")}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
	if err!=nil{return err};defer tx.Rollback()
	if err=validSession(ctx,tx,r,owner);err!=nil{return err}
	var expired bool
	err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM native_story_uploads u
	  WHERE u.owner_id=$1 AND u.id=$2 AND u.client_key=$3 AND u.digest=$4
	  AND u.media_type='audio/wav' AND u.payload IS NULL AND u.expires_at<=clock_timestamp()
	  AND u.story_id IS NULL AND u.message_id IS NULL AND to_jsonb(u)->>'wav_expired_unused'='true')`,
		owner,asset,input.Key,input.Digest).Scan(&expired)
	if err!=nil{return err}
	if err=tx.Commit();err!=nil{return err}
	resp:=map[string]any{"version":1,"ownerId":owner,"state":"notObserved"}
	if expired{
		resp["state"]="expiredUnused"
		resp["path"]=input.Path
		resp["uploadKey"]=input.Key
		resp["sha256"]=input.Digest
	}
	respond(w,http.StatusOK,resp)
	return nil
}

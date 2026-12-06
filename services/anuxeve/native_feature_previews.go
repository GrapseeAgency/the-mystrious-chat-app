package main

import (
	"context"
	"database/sql"
	"errors"
	"net/http"
	"time"
)

const nativeMentionsFeature = "community-mentions"

type nativePreviewStage struct {
	mode string
	revision int64
}

func nativeMentionStage(ctx context.Context, tx *sql.Tx, write bool) (nativePreviewStage,error) {
	// Old schemas and rooms already using the feature keep the stable path.
	var ready bool
	err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_release_stages') IS NOT NULL
	 AND to_regclass('native_preview_enrollments') IS NOT NULL`).Scan(&ready)
	if err!=nil{return nativePreviewStage{},err}
	if !ready||inStoreReviewContext(ctx){return nativePreviewStage{mode:"stable"},nil}
	q:="SELECT stage,revision FROM native_release_stages WHERE feature=$1"
	if write{q+=" FOR SHARE"}
	var current nativePreviewStage
	err=tx.QueryRowContext(ctx,q,nativeMentionsFeature).Scan(&current.mode,&current.revision)
	if errors.Is(err,sql.ErrNoRows){return nativePreviewStage{mode:"stable"},nil}
	return current,err
}

func (p nativePreviewStage) preview() bool { return oneOf(p.mode,"early","alpha") }

func previewTierAllows(m membershipView,p nativePreviewStage) bool {
	if p.mode=="alpha"{return oneOf(m.Tier,"elite","legacy")}
	return p.mode=="early"&&m.Premium
}

type nativePreviewReceipt struct{
	Version int `json:"version"`
	OwnerID string `json:"ownerId"`
	Feature string `json:"feature,omitempty"`
	Stage string `json:"stage,omitempty"`
	StageRevision int64 `json:"stageRevision,omitempty"`
	Eligible bool `json:"eligible"`
	Enabled bool `json:"enabled"`
	Revision int64 `json:"revision"`
	DisplayForMillis int64 `json:"displayForMillis,omitempty"`
}

func nativePreviewEnrollment(ctx context.Context,tx *sql.Tx,actor string,stage nativePreviewStage)(bool,int64,error){
	var enabled bool;var revision int64
	err:=tx.QueryRowContext(ctx,`SELECT enabled,revision FROM native_preview_enrollments
		WHERE account_id=$1 AND feature=$2 AND stage=$3 AND stage_revision=$4`,
		actor,nativeMentionsFeature,stage.mode,stage.revision).Scan(&enabled,&revision)
	if errors.Is(err,sql.ErrNoRows){return false,0,nil}
	return enabled,revision,err
}

func nativeMentionsEntitlement(ctx context.Context,tx *sql.Tx,actor string,stage nativePreviewStage)(time.Time,error){
	if stage.mode=="stable"{return time.Now().Add(25*time.Second),nil}
	if !stage.preview(){return time.Time{},nil}
	enabled,_,err:=nativePreviewEnrollment(ctx,tx,actor,stage)
	if err!=nil||!enabled{return time.Time{},err}
	return nativePaidBenefitUntil(ctx,tx,actor,stage.mode=="alpha")
}

func (s *server) nativeCommunityPreview(w http.ResponseWriter,r *http.Request) error {
	privateNativeMessageResponse(w)
	actor,err:=s.actor(r);if err!=nil{return err}
	write:=r.Method==http.MethodPatch
	var b struct{
		Feature string `json:"feature"`
		Stage string `json:"stage"`
		StageRevision *int64 `json:"stageRevision"`
		Revision *int64 `json:"revision"`
		Enabled *bool `json:"enabled"`
	}
	opts:=&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead}
	if write{
		if err=decode(w,r,&b);err!=nil{return err}
		if b.Feature!=nativeMentionsFeature||!oneOf(b.Stage,"early","alpha")||b.StageRevision==nil||*b.StageRevision<1||
		 b.Revision==nil||*b.Revision<0||*b.Revision>=1<<63-1||b.Enabled==nil{return fail(400,"Review the current preview before saving.")}
		opts=nil
	}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,opts);if err!=nil{return err};defer tx.Rollback()
	if write{if err=lockAccounts(ctx,tx,actor);err!=nil{return err}}
	if err=validSession(ctx,tx,r,actor);err!=nil{return err}
	p,err:=nativeMentionStage(ctx,tx,write);if err!=nil{return err}
	if write&&(!p.preview()||b.Stage!=p.mode||*b.StageRevision!=p.revision){return fail(409,"The preview changed. Refresh and review again.")}
	out:=nativePreviewReceipt{Version:1,OwnerID:actor}
	if p.preview(){
		ready,e:=nativeCommunityMentionAvailable(ctx,tx)
		if e!=nil{return e}
		if ready{
			m,e:=membershipAt(ctx,tx,actor);if e!=nil{return e}
			enabled,revision,e:=nativePreviewEnrollment(ctx,tx,actor,p);if e!=nil{return e}
			eligible:=previewTierAllows(m,p)
			if write{
				if *b.Revision!=revision{return fail(409,"Preview preference changed. Refresh and review again.")}
				if *b.Enabled&&!eligible{return fail(403,"Your membership does not include this preview.")}
				if enabled!=*b.Enabled{
					if _,e=tx.ExecContext(ctx,`INSERT INTO native_preview_enrollments(account_id,feature,stage,stage_revision,enabled,revision)
					 VALUES($1,$2,$3,$4,$5,$6) ON CONFLICT(account_id,feature,stage,stage_revision) DO UPDATE
					 SET enabled=excluded.enabled,revision=excluded.revision`,
					 actor,nativeMentionsFeature,p.mode,p.revision,*b.Enabled,revision+1);e!=nil{return e}
					enabled=*b.Enabled;revision++
				}
			}
			if eligible||enabled||write{
				out.Feature=nativeMentionsFeature;out.Stage=p.mode;out.StageRevision=p.revision
				out.Eligible=eligible;out.Enabled=enabled;out.Revision=revision
				out.DisplayForMillis=25_000
			}
		} else if write{return fail(409,"This preview is not available.")}
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,out);return nil
}

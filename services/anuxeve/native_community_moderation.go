package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/http"
)

func nativeCommunityReviewReady(ctx context.Context, tx *sql.Tx) (bool, error) {
	var ready bool
	err := tx.QueryRowContext(ctx, `SELECT to_regclass('native_community_moderation_cases') IS NOT NULL
	 AND to_regclass('native_community_report_signals') IS NOT NULL
	 AND to_regclass('native_community_review_assignments') IS NOT NULL
	 AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('community_messages')
	  AND attname='moderated_at' AND NOT attisdropped)`).Scan(&ready)
	return ready, err
}

func nativeCommunityReviewRole(ctx context.Context, tx *sql.Tx, actor string, c community) (string, error) {
	if c.State != "joined" {
		return "", nil
	}
	if c.Role == "owner" && c.CreatorID == actor {
		return "owner", nil
	}
	m, err := membershipAt(ctx, tx, actor)
	if err != nil || m.Tier != "legacy" || inStoreReviewContext(ctx) {
		return "", err
	}
	var assigned bool
	err = tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM native_community_review_assignments a
	 JOIN community_members cm ON cm.community_id=a.community_id AND cm.account_id=a.reviewer_id
	 WHERE a.community_id=$1 AND a.reviewer_id=$2 AND a.enabled AND cm.state='joined'
	  AND a.member_joined_at=cm.joined_at)`, c.ID, actor).Scan(&assigned)
	if err != nil || !assigned {
		return "", err
	}
	return "reviewer", nil
}

type nativeCommunityModerationItem struct {
	MessageID string `json:"messageId"`
	Body string `json:"body"`
	Name string `json:"name"`
	Revision int64 `json:"revision"`
	Recommendation string `json:"recommendation"`
	CanRecommend bool `json:"canRecommend"`
	Reports int `json:"reports"`
	Reasons []string `json:"reasons"`
}

const visibleCommunityMessage = "to_jsonb(m)->>'moderated_at' IS NULL"
const moderationNoBlock = `NOT EXISTS(SELECT 1 FROM blocks b WHERE
	(b.blocker=$2 AND b.blocked=m.sender_id) OR (b.blocked=$2 AND b.blocker=m.sender_id))`

func (s *server) reportNativeCommunityMessage(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	actor,err:=s.actor(r);if err!=nil{return err}
	room:=r.PathValue("community")
	var b struct{MessageID string `json:"messageId"`; Reason string `json:"reason"`}
	if err=decode(w,r,&b);err!=nil{return err}
	if !validCommunityID(room)||!validCommunityID(b.MessageID)||!oneOf(b.Reason,"spam","harassment","unsafe","other"){
		return fail(400,"Invalid community report.")
	}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
	entry,err:=lockCommunity(ctx,tx,r,actor,room);if err!=nil{return err}
	if err=communityAccess(ctx,tx,actor,entry);err!=nil{return err}
	ready,err:=nativeCommunityReviewReady(ctx,tx);if err!=nil{return err};if !ready{return fail(404,"Community reports unavailable.")}
	var old string
	err=tx.QueryRowContext(ctx,`SELECT r.reason FROM native_community_report_signals r JOIN native_community_moderation_cases c
	 ON c.message_id=r.message_id WHERE c.community_id=$1 AND r.reporter_id=$2 AND c.message_id=$3`,room,actor,b.MessageID).Scan(&old)
	newReport:=errors.Is(err,sql.ErrNoRows);if err!=nil&&!newReport{return err}
	if !newReport&&old!=b.Reason{return fail(409,"This message already has your report.")}
	if newReport {
		var allowed bool
		err=tx.QueryRowContext(ctx,`SELECT EXISTS(SELECT 1 FROM community_messages m WHERE m.community_id=$1 AND m.id=$3
		 AND m.sender_id<>$2 AND m.moderated_at IS NULL AND m.created_at>now()-interval '30 days' AND `+moderationNoBlock+`)`,
		 room,actor,b.MessageID).Scan(&allowed)
		if err!=nil{return err};if !allowed{return fail(404,"Message unavailable.")}
		var recent int
		if err=tx.QueryRowContext(ctx,"SELECT count(*) FROM native_community_report_signals WHERE reporter_id=$1 AND created_at>now()-interval '1 hour'",actor).Scan(&recent);err!=nil{return err}
		if recent>=12{return fail(429,"Please wait before sending another report.")}
		if _,err=tx.ExecContext(ctx,"INSERT INTO native_community_moderation_cases(message_id,community_id) VALUES($1,$2) ON CONFLICT DO NOTHING",b.MessageID,room);err!=nil{return err}
		var state string
		if err=tx.QueryRowContext(ctx,"SELECT state FROM native_community_moderation_cases WHERE message_id=$1 AND community_id=$2 FOR UPDATE",b.MessageID,room).Scan(&state);err!=nil{return err}
		if state!="open"{return fail(409,"This message has already been reviewed.")}
		if _,err=tx.ExecContext(ctx,"INSERT INTO native_community_report_signals(message_id,reporter_id,reason) VALUES($1,$2,$3)",b.MessageID,actor,b.Reason);err!=nil{return err}
		if _,err=tx.ExecContext(ctx,"UPDATE native_community_moderation_cases SET revision=revision+1 WHERE message_id=$1",b.MessageID);err!=nil{return err}
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,map[string]any{"version":1,"ownerId":actor,"communityId":room,"messageId":b.MessageID,"reason":b.Reason,"accepted":true})
	return nil
}

func (s *server) nativeCommunityModeration(w http.ResponseWriter, r *http.Request) error {
	privateNativeMessageResponse(w)
	actor,err:=s.actor(r);if err!=nil{return err}
	room:=r.PathValue("community");if !validCommunityID(room){return fail(404,"Community unavailable.")}
	ctx:=r.Context()
	tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
	entry,err:=lockCommunity(ctx,tx,r,actor,room);if err!=nil{return err}
	if err=communityAccess(ctx,tx,actor,entry);err!=nil{return err}
	ready,err:=nativeCommunityReviewReady(ctx,tx);if err!=nil{return err};if !ready{return fail(404,"Community reviews unavailable.")}
	role,err:=nativeCommunityReviewRole(ctx,tx,actor,entry);if err!=nil{return err}
	if role==""{return fail(404,"Community reviews unavailable.")}
	if r.Method==http.MethodGet{
		query:=`SELECT c.message_id,m.body,a.name,c.revision,c.recommendation,
		 (c.recommendation='' AND m.sender_id<>$2 AND NOT EXISTS(SELECT 1 FROM native_community_report_signals own WHERE own.message_id=c.message_id AND own.reporter_id=$2)), (SELECT count(*) FROM native_community_report_signals x WHERE x.message_id=c.message_id),
		 COALESCE((SELECT json_agg(DISTINCT x.reason ORDER BY x.reason) FROM native_community_report_signals x WHERE x.message_id=c.message_id),'[]'::json)
		 FROM native_community_moderation_cases c JOIN community_messages m ON m.id=c.message_id AND m.community_id=$1
		 JOIN accounts a ON a.id=m.sender_id WHERE c.community_id=$1 AND c.state='open' AND m.moderated_at IS NULL
		 AND EXISTS(SELECT 1 FROM native_community_report_signals live WHERE live.message_id=c.message_id)
		 AND `+moderationNoBlock+` ORDER BY CASE WHEN $3 AND c.recommendation='recommend-remove' THEN 0
		  WHEN $3 AND c.recommendation='recommend-keep' THEN 1 ELSE 2 END,
		 c.created_at,c.message_id LIMIT 25`
		rows,err:=tx.QueryContext(ctx,query,room,actor,role=="owner");if err!=nil{return err}
		out:=[]nativeCommunityModerationItem{}
		for rows.Next(){var v nativeCommunityModerationItem;var reasons []byte
		 if err=rows.Scan(&v.MessageID,&v.Body,&v.Name,&v.Revision,&v.Recommendation,&v.CanRecommend,&v.Reports,&reasons);err!=nil{rows.Close();return err}
		 if err=json.Unmarshal(reasons,&v.Reasons);err!=nil{rows.Close();return err}
		 if v.Reports>0{out=append(out,v)}}
		err=rows.Err();rows.Close();if err!=nil{return err}
		if err=tx.Commit();err!=nil{return err}
		respond(w,200,map[string]any{"version":1,"ownerId":actor,"communityId":room,"role":role,"cases":out});return nil
	}
	var b struct{MessageID string `json:"messageId"`; Action string `json:"action"`; Revision *int64 `json:"revision"`}
	if err=decode(w,r,&b);err!=nil{return err}
	if !validCommunityID(b.MessageID)||b.Revision==nil||*b.Revision<1||*b.Revision>=1<<63-1{
		return fail(400,"Review the report again before deciding.")
	}
	if role=="owner"&&!oneOf(b.Action,"keep","remove")||role=="reviewer"&&!oneOf(b.Action,"recommend-keep","recommend-remove"){
		return fail(403,"This review action is unavailable.")
	}
	var state,recommendation,sender string;var revision int64
	err=tx.QueryRowContext(ctx,`SELECT c.state,c.revision,c.recommendation,m.sender_id FROM native_community_moderation_cases c
	 JOIN community_messages m ON m.id=c.message_id AND m.community_id=$1
	 WHERE c.community_id=$1 AND c.message_id=$3 AND m.moderated_at IS NULL AND `+moderationNoBlock+` FOR UPDATE OF c,m`,
	 room,actor,b.MessageID).Scan(&state,&revision,&recommendation,&sender)
	if errors.Is(err,sql.ErrNoRows){return fail(404,"Report unavailable.")};if err!=nil{return err}
	if state!="open"||revision!=*b.Revision{return fail(409,"This report changed. Refresh and review again.")}
	if role=="reviewer" {
		if sender==actor||recommendation!=""{return fail(409,"A recommendation is unavailable for this report.")}
		var ownReport bool
		if err=tx.QueryRowContext(ctx,"SELECT EXISTS(SELECT 1 FROM native_community_report_signals WHERE message_id=$1 AND reporter_id=$2)",b.MessageID,actor).Scan(&ownReport);err!=nil{return err}
		if ownReport{return fail(409,"Another reviewer must handle a report you filed.")}

		if _,err=tx.ExecContext(ctx,"UPDATE native_community_moderation_cases SET recommendation=$2,reviewer_id=$3,revision=revision+1 WHERE message_id=$1",b.MessageID,b.Action,actor);err!=nil{return err}
	} else {
		final:="kept";if b.Action=="remove"{final="removed"}
		if _,err=tx.ExecContext(ctx,"UPDATE native_community_moderation_cases SET state=$2,decider_id=$3,closed_at=now(),revision=revision+1 WHERE message_id=$1",b.MessageID,final,actor);err!=nil{return err}
		if b.Action=="remove"{
			if _,err=tx.ExecContext(ctx,"UPDATE community_messages SET moderated_at=now() WHERE id=$1 AND community_id=$2",b.MessageID,room);err!=nil{return err}
			if _,err=tx.ExecContext(ctx,"INSERT INTO account_events(account_id) SELECT account_id FROM community_members WHERE community_id=$1 AND state='joined'",room);err!=nil{return err}
		}
	}
	if err=tx.Commit();err!=nil{return err}
	respond(w,200,map[string]any{"version":1,"ownerId":actor,"communityId":room,"messageId":b.MessageID,"action":b.Action,"revision":revision+1})
	return nil
}


// Review metadata is not a second copy of chat history. Expiring a case does
// not restore a removed message or change existing community membership.
func (s *server) pruneNativeCommunityReviews(ctx context.Context) {
	var ready bool
	if s.db.QueryRowContext(ctx, "SELECT to_regclass('native_community_moderation_cases') IS NOT NULL").Scan(&ready) != nil || !ready {
		return
	}
	_, _ = s.db.ExecContext(ctx, `WITH gone AS (
	 SELECT message_id FROM native_community_moderation_cases
	 WHERE (closed_at IS NOT NULL AND closed_at<now()-interval '30 days')
	   OR (closed_at IS NULL AND created_at<now()-interval '45 days')
	 ORDER BY created_at LIMIT 2000 FOR UPDATE SKIP LOCKED
	) DELETE FROM native_community_moderation_cases c USING gone WHERE c.message_id=gone.message_id`)
}

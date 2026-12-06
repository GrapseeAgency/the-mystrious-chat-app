package main

import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "strconv"
 "strings"
 "time"
 "unicode/utf8"
)

func normalizeNativePoll(content string,payload map[string]any)([]string,error) {
 question,ok:=payload["question"].(string)
 if !ok || len(payload)!=2 || strings.TrimSpace(question)!=content ||
  content=="" || utf8.RuneCountInString(content)>140 || strings.ContainsRune(content,0) {
  return nil,fail(http.StatusBadRequest,"A poll needs a question of 1 to 140 characters matching its message.")
 }
 raw,ok:=payload["options"].([]any)
 if !ok||len(raw)<2||len(raw)>6 {
  return nil,fail(http.StatusBadRequest,"A poll needs 2 to 6 options.")
 }
 options:=make([]string,0,len(raw))
 for _,value:=range raw {
  text,ok:=value.(string)
  text=strings.TrimSpace(text)
  if !ok||text==""||utf8.RuneCountInString(text)>80||strings.ContainsRune(text,0) {
   return nil,fail(http.StatusBadRequest,"Poll options must contain 1 to 80 characters.")
  }
  options=append(options,text)
 }
 return options,nil
}

func insertNativePoll(ctx context.Context,tx *sql.Tx,id string,options []string)error{
 if _,err:=tx.ExecContext(ctx,"INSERT INTO native_message_polls(message_id) VALUES($1)",id);err!=nil{return err}
 for pos,option:=range options{
  if _,err:=tx.ExecContext(ctx,"INSERT INTO native_poll_options(message_id,id,label,position) VALUES($1,$2,$3,$4)",id,id+"_"+strconv.Itoa(pos),option,pos);err!=nil{return err}
 }
 return nil
}

type nativePollOption struct {
 ID string `json:"id"`
 Text string `json:"text"`
 Position int `json:"position"`
 VoteCount int `json:"voteCount"`
 VotedBy []string `json:"votedBy"`
}
func nativePollProjection(ctx context.Context,tx *sql.Tx,room,viewer,id,question string)(map[string]any,error){
 var closed bool
 if err:=tx.QueryRowContext(ctx,"SELECT closed_at IS NOT NULL FROM native_message_polls WHERE message_id=$1",id).Scan(&closed);err!=nil{return nil,err}
 rows,err:=tx.QueryContext(ctx,`SELECT p.id,p.label,p.position,v.account_id FROM native_poll_options p
  JOIN messages m ON m.id=p.message_id JOIN rooms r ON r.id=m.room_id
  LEFT JOIN native_poll_votes v ON v.message_id=p.message_id AND v.option_id=p.id
   AND ((r.group_name IS NULL AND v.account_id IN(r.low_id,r.high_id))
    OR EXISTS(SELECT 1 FROM native_group_members g WHERE g.room_id=r.id AND g.account_id=v.account_id AND g.left_at IS NULL))
   AND NOT EXISTS(SELECT 1 FROM blocks b WHERE (b.blocker=$2 AND b.blocked=v.account_id)
    OR (b.blocked=$2 AND b.blocker=v.account_id))
  WHERE r.id=$1 AND p.message_id=$3 ORDER BY p.position,v.account_id COLLATE "C"`,room,viewer,id)
 if err!=nil{return nil,err}
 defer rows.Close()
 options:=[]nativePollOption{}
 var optionID any
 total:=0
 for rows.Next(){
  var option nativePollOption
  var voter *string
  if err=rows.Scan(&option.ID,&option.Text,&option.Position,&voter);err!=nil{return nil,err}
  if len(options)==0||options[len(options)-1].ID!=option.ID{
   option.VotedBy=[]string{}
   options=append(options,option)
  }
  if voter!=nil{
   current:=&options[len(options)-1]
   current.VotedBy=append(current.VotedBy,*voter)
   current.VoteCount++
   total++
   if *voter==viewer{optionID=option.ID}
  }
 }
 if err=rows.Err();err!=nil{return nil,err}
 return map[string]any{"id":id,"question":question,"closed":closed,"options":options,"totalVotes":total,"myOptionId":optionID},nil
}

// The dedicated route is used by older clients. Both native production
// composers use the normal send endpoint and supply durable outbox identities.
func(s *server) nativeCreatePoll(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 var input struct{
  Sender string `json:"senderId"`
  ClientID string `json:"clientId,omitempty"`
  Question string `json:"question"`
  Options []any `json:"options"`
 }
 if err=decode(w,r,&input);err!=nil{return err}
 if input.Sender!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 if input.ClientID==""{
  input.ClientID,err=randomHex(16);if err!=nil{return err}
 }
 return s.nativeSendOwned(w,r,owner,nativeSendInput{SenderID:owner,ClientID:input.ClientID,Kind:"poll",Content:input.Question,Payload:map[string]any{"question":input.Question,"options":input.Options}})
}

func(s *server) nativeVotePoll(w http.ResponseWriter,r *http.Request)error{return s.nativePollMutation(w,r,false)}
func(s *server) nativeClosePoll(w http.ResponseWriter,r *http.Request)error{return s.nativePollMutation(w,r,true)}

func(s *server) nativePollMutation(w http.ResponseWriter,r *http.Request,closing bool)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("poll")
 var input struct{
  Owner string `json:"userId"`
  Option *string `json:"optionId,omitempty"`
  Review *struct{
   Room string `json:"roomId"`
   Message string `json:"messageId"`
   Version *int `json:"version,omitempty"`
   Parent *string `json:"parentId,omitempty"`
   Topic *string `json:"topicId,omitempty"`
  } `json:"review,omitempty"`
 }
 if err=decode(w,r,&input);err!=nil{return err}
 if input.Owner!=owner{return fail(http.StatusForbidden,"Account mismatch.")}
 if !nativeHistoryID(id)||(!closing&&(input.Option==nil||!nativeHistoryID(*input.Option)))||(closing&&input.Option!=nil){
  return fail(http.StatusBadRequest,"Invalid poll action.")
 }
 if input.Review!=nil&&(!nativeHistoryID(input.Review.Room)||input.Review.Message!=id||
  (input.Review.Version!=nil&&*input.Review.Version!=1)||
  (input.Review.Parent!=nil&&!nativeHistoryID(*input.Review.Parent))||
  (input.Review.Topic!=nil&&!nativeHistoryID(*input.Review.Topic))){return fail(http.StatusBadRequest,"Invalid reviewed poll.")}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 var room string
 err=tx.QueryRowContext(ctx,"SELECT r.id FROM native_message_polls p JOIN messages m ON m.id=p.message_id JOIN rooms r ON r.id=m.room_id WHERE p.message_id=$1 AND "+nativeRoomVisible("$2"),id,owner).Scan(&room)
 if errors.Is(err,sql.ErrNoRows){return fail(http.StatusNotFound,"Poll unavailable.")}
 if err!=nil{return err}
 if input.Review!=nil&&input.Review.Room!=room{return fail(http.StatusNotFound,"Poll unavailable in this conversation.")}
 if err=lockRoom(ctx,tx,r,owner,room,false);err!=nil{return err}
 if err=requireUnmaskedGroupAction(ctx,tx,room,owner);err!=nil{return err}
 msg,err:=scanMessage(tx.QueryRowContext(ctx,"SELECT "+messageColumns+" FROM messages WHERE room_id=$1 AND id=$2 FOR UPDATE",room,id))
 if errors.Is(err,sql.ErrNoRows){return fail(http.StatusNotFound,"Poll unavailable.")}
 if err!=nil{return err}
 if msg.DeletedAt!=nil||(msg.ExpiresAt!=nil&&!msg.ExpiresAt.After(time.Now())){return fail(http.StatusGone,"Poll no longer available.")}
 var parent,topic *string
 if err=tx.QueryRowContext(ctx,`SELECT m.native_parent_id,t.id FROM messages m
  LEFT JOIN native_group_topics t ON t.id=m.native_topic_id AND t.room_id=m.room_id AND t.retired_at IS NULL
  WHERE m.id=$1 AND m.room_id=$2`,id,room).Scan(&parent,&topic);err!=nil{return err}
 exact:=input.Review!=nil&&input.Review.Version!=nil
 if exact&&(!sameNullablePollID(parent,input.Review.Parent)||!sameNullablePollID(topic,input.Review.Topic)){
  return fail(http.StatusNotFound,"Poll unavailable in this thread or topic.")
 }
 var root message
 if parent!=nil{if root,err=availableThreadRoot(ctx,tx,room,*parent);err!=nil{return err}}
 var write sql.Result
 if closing{
  if msg.SenderID!=owner{return fail(http.StatusForbidden,"Only the poll creator can close it.")}
  write,err=tx.ExecContext(ctx,"UPDATE native_message_polls SET closed_at=clock_timestamp() WHERE message_id=$1 AND closed_at IS NULL",id)
 }else{
  var closed,belongs bool
  if err=tx.QueryRowContext(ctx,"SELECT p.closed_at IS NOT NULL,EXISTS(SELECT 1 FROM native_poll_options o WHERE o.message_id=p.message_id AND o.id=$2) FROM native_message_polls p WHERE p.message_id=$1",id,*input.Option).Scan(&closed,&belongs);err!=nil{return err}
  if !belongs{return fail(http.StatusBadRequest,"That option does not belong to this poll.")}
  if input.Review!=nil || closed {
   var voted string
   e:=tx.QueryRowContext(ctx,"SELECT option_id FROM native_poll_votes WHERE message_id=$1 AND account_id=$2",id,owner).Scan(&voted)
   if e!=nil&&!errors.Is(e,sql.ErrNoRows){return e}
   // A delayed retry can confirm the same committed ballot even if the poll
   // closed meanwhile. It can never change the final tally.
   if closed&&(e!=nil||voted!=*input.Option){return fail(http.StatusConflict,"This poll has ended; votes are frozen.")}
   if input.Review!=nil&&e==nil&&voted!=*input.Option{return fail(http.StatusConflict,"You already voted. Refresh this poll.")}
  }
  if !closed{
   write,err=tx.ExecContext(ctx,`INSERT INTO native_poll_votes(message_id,account_id,option_id)
    VALUES($1,$2,$3) ON CONFLICT(message_id,account_id) DO UPDATE SET option_id=EXCLUDED.option_id
    WHERE native_poll_votes.option_id IS DISTINCT FROM EXCLUDED.option_id`,id,owner,*input.Option)
  }
 }
 if err!=nil{return err}
 if write!=nil{
  changed,e:=write.RowsAffected();if e!=nil{return e}
  if changed!=0{
   if err=tx.QueryRowContext(ctx,"UPDATE messages SET revision=revision+1 WHERE id=$1 RETURNING revision",id).Scan(&msg.Revision);err!=nil{return err}
  }
 }
 wire,err:=nativeMessage(ctx,tx,room,owner,msg);if err!=nil{return err}
 if msg.ExpiresAt!=nil&&!msg.ExpiresAt.After(time.Now()){return fail(http.StatusGone,"Poll no longer available.")}
 if parent!=nil&&!nativeThreadRootAlive(root,time.Now()){return threadGone()}
 if err=tx.Commit();err!=nil{return err}
 out:=map[string]any{"message":wire}
 if exact{
  action:="vote";if closing{action="close"}
  out["pollScope"]=map[string]any{"version":1,"ownerId":owner,"roomId":room,"messageId":id,
   "parentId":parent,"topicId":topic,"action":action,"optionId":input.Option,"messageRevision":msg.Revision}
 }
 respond(w,http.StatusOK,out)
 return nil
}

func sameNullablePollID(a,b *string)bool{
 if a==nil||b==nil{return a==b}
 return *a==*b
}

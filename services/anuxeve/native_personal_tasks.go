package main
import (
 "context"
 "database/sql"
 "errors"
 "net/http"
 "regexp"
 "strconv"
 "strings"
 "time"
 "unicode/utf16"
)

var nativePersonalTaskID=regexp.MustCompile(`^ptk_[0-9a-f]{32}$`)

type nativePersonalTask struct{
 ID string `json:"id"`
 Owner string `json:"ownerId"`
 Title string `json:"title"`
 Status string `json:"status"`
 Revision int64 `json:"revision"`
 Created time.Time `json:"createdAt"`
 Updated time.Time `json:"updatedAt"`
}
const nativePersonalTaskCols="id,owner_id,title,status,revision,created_at,updated_at"

func readPersonalTask(r interface{Scan(...any)error})(nativePersonalTask,error){
 var task nativePersonalTask
 err:=r.Scan(&task.ID,&task.Owner,&task.Title,&task.Status,&task.Revision,&task.Created,&task.Updated)
 return task,err
}
func nativePersonalTasksReady(ctx context.Context,tx *sql.Tx)error{
 var ready bool
 err:=tx.QueryRowContext(ctx,`SELECT to_regclass('native_personal_tasks') IS NOT NULL
 AND to_regclass('native_personal_task_create_ops') IS NOT NULL`).Scan(&ready)
 if err!=nil{return err}
 if !ready{return fail(503,"Personal tasks are not available yet.")}
 return nil
}
func nativeTaskTitle(s string)bool{return s!=""&&!strings.ContainsRune(s,0)&&len(utf16.Encode([]rune(s)))<=120}
func nativeTaskStatus(s string)bool{return oneOf(s,"todo","doing","done")}

func(s *server) nativePersonalTaskList(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 q:=r.URL.Query()
 if q.Get("userId")!=owner{return fail(403,"Tasks belong to the signed-in account.")}
 limit:=250; history:=q.Has("limit")
 if history{
  limit,err=strconv.Atoi(q.Get("limit"))
  if err!=nil||limit<1||limit>100{return fail(400,"Choose a task page size from 1 to 100.")}
 }else if q.Has("cursor"){return fail(400,"Use a history page size to continue.")}
 scope:=s.digest("personal-task-v1",owner,hashToken(bearer(r)),strconv.Itoa(limit))
 cursor:=nativeSearchCursor{Version:1,Scope:scope,Expires:time.Now().UTC().Add(20*time.Minute)}
 if q.Has("cursor"){
  cursor,err=s.readNativeSearchCursor(q.Get("cursor"),scope)
  if err!=nil{return fail(400,"Invalid task history cursor. Start from the newest page.")}
 }
 ctx,cancel:=context.WithTimeout(r.Context(),8*time.Second);defer cancel()
 tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead})
 if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativePersonalTasksReady(ctx,tx);err!=nil{return err}
 var rows *sql.Rows
 if history{
  rows,err=tx.QueryContext(ctx,"SELECT "+nativePersonalTaskCols+` FROM native_personal_tasks WHERE owner_id=$1
   AND ($2='' OR (created_at,id COLLATE "C")<($3::timestamptz,$2::text COLLATE "C"))
   ORDER BY created_at DESC,id COLLATE "C" DESC LIMIT $4`,owner,cursor.Before.ID,cursor.Before.CreatedAt,limit+1)
 }else{
  rows,err=tx.QueryContext(ctx,"SELECT "+nativePersonalTaskCols+` FROM native_personal_tasks WHERE owner_id=$1
   ORDER BY CASE status WHEN 'doing' THEN 0 WHEN 'todo' THEN 1 ELSE 2 END,updated_at DESC,id COLLATE "C" DESC
   LIMIT $2`,owner,limit+1)
 }
 if err!=nil{return err};defer rows.Close()
 tasks:=make([]nativePersonalTask,0,limit+1)
 for rows.Next(){task,err:=readPersonalTask(rows);if err!=nil{return err};tasks=append(tasks,task)}
 if err=rows.Err();err!=nil{return err}
 if err=rows.Close();err!=nil{return err}
 more:=len(tasks)>limit
 var next any
 if more{
  if !history{return fail(409,"The task board exceeds its current storage limit. No partial board was loaded.")}
  tasks=tasks[:limit]
  last:=tasks[len(tasks)-1]
  cursor.Before=nativeHistoryPosition{ID:last.ID,CreatedAt:last.Created.UTC()}
  next,err=s.nativeSearchToken(cursor);if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,map[string]any{"taskVersion":1,"userId":owner,"tasks":tasks,"hasMore":more,"nextCursor":next})
 return nil
}

type nativePersonalTaskInput struct{
 Owner string `json:"userId"`
 ClientID string `json:"clientId,omitempty"`
 Title *string `json:"title"`
 Status *string `json:"status"`
 Expected *int64 `json:"expectedRevision"`
}

func(s *server) createNativePersonalTask(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 var b nativePersonalTaskInput
 if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Task owner mismatch.")}
 if b.Title==nil||!clientIDRE.MatchString(b.ClientID)||b.Expected!=nil{return fail(400,"Use a title and the original task request identity.")}
 title,status:=strings.TrimSpace(*b.Title),"todo"
 if b.Status!=nil{status=*b.Status}
 if !nativeTaskTitle(title)||!nativeTaskStatus(status){return fail(400,"Use a title up to 120 characters and a valid task status.")}
 digest:=s.digest("native-personal-task-v1",owner,title,status)
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-personal-task-create",owner,20,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativePersonalTasksReady(ctx,tx);err!=nil{return err}
 var id,previous string
 err=tx.QueryRowContext(ctx,`SELECT task_id,digest FROM native_personal_task_create_ops WHERE owner_id=$1 AND client_id=$2`,owner,b.ClientID).Scan(&id,&previous)
 replay:=err==nil
 if replay{
  if previous==""{
   if err=tx.Commit();err!=nil{return err}
   respond(w,410,map[string]any{"error":"The original task was deleted.","code":"task_creation_gone","taskVersion":1,"userId":owner,"clientId":b.ClientID})
   return nil
  }
  if previous!=digest{return fail(409,"This task request already has different details.")}
 }else{
  if !errors.Is(err,sql.ErrNoRows){return err}
  var count int
  if err=tx.QueryRowContext(ctx,`SELECT count(*) FROM native_personal_tasks WHERE owner_id=$1`,owner).Scan(&count);err!=nil{return err}
  if count>=250{return fail(409,"You can save up to 250 personal tasks.")}
  key,err:=randomHex(16);if err!=nil{return err};id="ptk_"+key
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_personal_tasks(id,owner_id,title,status) VALUES($1,$2,$3,$4)`,id,owner,title,status);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`INSERT INTO native_personal_task_create_ops(owner_id,client_id,task_id,digest) VALUES($1,$2,$3,$4)`,owner,b.ClientID,id,digest);err!=nil{return err}
 }
 task,err:=readPersonalTask(tx.QueryRowContext(ctx,"SELECT "+nativePersonalTaskCols+" FROM native_personal_tasks WHERE id=$1 AND owner_id=$2",id,owner))
 if err!=nil{return err}
 if err=tx.Commit();err!=nil{return err}
 httpStatus:=201;if replay{httpStatus=200}
 respond(w,httpStatus,map[string]any{"taskVersion":1,"userId":owner,"task":task,"clientId":b.ClientID,"replayed":replay})
 return nil
}

func(s *server) changeNativePersonalTask(w http.ResponseWriter,r *http.Request)error{
 privateNativeMessageResponse(w)
 owner,err:=s.actor(r);if err!=nil{return err}
 id:=r.PathValue("task")
 if !nativePersonalTaskID.MatchString(id){return fail(404,"Task unavailable.")}
 deleting:=r.Method==http.MethodDelete
 var b nativePersonalTaskInput
 if deleting{
  q:=r.URL.Query();b.Owner=q.Get("userId")
  rev,e:=strconv.ParseInt(q.Get("expectedRevision"),10,64);if e==nil{b.Expected=&rev}
 }else if err=decode(w,r,&b);err!=nil{return err}
 if b.Owner!=owner{return fail(403,"Task owner mismatch.")}
 if b.Expected==nil||*b.Expected<1||b.ClientID!=""{return fail(400,"Review the latest task before changing it.")}
 if !deleting&&b.Title==nil&&b.Status==nil{return fail(400,"Choose a task change.")}
 if b.Title!=nil{
  title:=strings.TrimSpace(*b.Title)
  if !nativeTaskTitle(title){return fail(400,"Use a title up to 120 characters.")};b.Title=&title
 }
 if b.Status!=nil&&!nativeTaskStatus(*b.Status){return fail(400,"Invalid task status.")}
 ctx:=r.Context()
 if err=s.throttle(ctx,"native-personal-task-change",owner,75,time.Minute);err!=nil{return err}
 tx,err:=s.db.BeginTx(ctx,nil)
 if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err}
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 if err=nativePersonalTasksReady(ctx,tx);err!=nil{return err}
 task,err:=readPersonalTask(tx.QueryRowContext(ctx,"SELECT "+nativePersonalTaskCols+" FROM native_personal_tasks WHERE id=$1 AND owner_id=$2 FOR UPDATE",id,owner))
 if errors.Is(err,sql.ErrNoRows){return fail(404,"Task unavailable.")}
 if err!=nil{return err}
 previous:=task.Revision
 if previous!=*b.Expected{return fail(409,"The task changed. Review it before saving again.")}
 reply:=map[string]any{"taskVersion":1,"userId":owner,"taskId":id,"previousRevision":previous}
 if deleting{
  if _,err=tx.ExecContext(ctx,`DELETE FROM native_personal_tasks WHERE id=$1 AND owner_id=$2`,id,owner);err!=nil{return err}
  if _,err=tx.ExecContext(ctx,`UPDATE native_personal_task_create_ops SET digest='' WHERE task_id=$1 AND owner_id=$2`,id,owner);err!=nil{return err}
  reply["ok"]=true
 }else{
  title,status:=task.Title,task.Status
  if b.Title!=nil{title=*b.Title};if b.Status!=nil{status=*b.Status}
  if title!=task.Title||status!=task.Status{
   task,err=readPersonalTask(tx.QueryRowContext(ctx,`UPDATE native_personal_tasks
    SET title=$3,status=$4,revision=revision+1,updated_at=clock_timestamp() WHERE id=$1 AND owner_id=$2
    RETURNING `+nativePersonalTaskCols,id,owner,title,status))
   if err!=nil{return err}
  }
  reply["task"]=task
 }
 if err=tx.Commit();err!=nil{return err}
 respond(w,200,reply)
 return nil
}

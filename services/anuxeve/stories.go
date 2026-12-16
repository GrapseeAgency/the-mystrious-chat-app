package main
import (
 "database/sql"
 "errors"
 "net/http"
 "strings"
 "time"
 "unicode/utf8"
)
type story struct{ID string `json:"id"`;AuthorID string `json:"authorId"`;Name string `json:"name"`;Caption string `json:"caption"`;Background string `json:"background"`;Music string `json:"music"`;Visibility string `json:"visibility"`;CreatedAt time.Time `json:"createdAt"`;ExpiresAt time.Time `json:"expiresAt"`;MediaType *string `json:"mediaType,omitempty"`;MediaSize *int64 `json:"mediaSize,omitempty"`;Filter string `json:"filter"`;StickerAnchor *string `json:"-"`;Sticker string `json:"sticker"`}
func scanStory(row scanner)(story,error){var v story;err:=row.Scan(&v.ID,&v.AuthorID,&v.Name,&v.Caption,&v.Background,&v.Music,&v.Visibility,&v.CreatedAt,&v.ExpiresAt,&v.MediaType,&v.MediaSize,&v.Filter,&v.Sticker,&v.StickerAnchor);v.Caption=strings.TrimSpace(v.Caption);return v,err}
const storyColumns="s.id,s.author_id,a.name,s.caption,s.background,s.music,s.visibility,s.created_at,s.expires_at,s.media_type,s.media_size,s.visual_filter,s.sticker,to_jsonb(s)->>'video_sticker_anchor'"
func (s *server) stories(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err}
 ctx:=r.Context();tx,err:=s.db.BeginTx(ctx,&sql.TxOptions{ReadOnly:true,Isolation:sql.LevelRepeatableRead});if err!=nil{return err};defer tx.Rollback()
 if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 rows,err:=tx.QueryContext(ctx,"SELECT "+storyColumns+" FROM stories s JOIN accounts a ON a.id=s.author_id WHERE "+storyAllowed+" ORDER BY s.created_at DESC,s.id DESC LIMIT 100",owner)
 if err!=nil{return err};defer rows.Close();items:=[]story{}
 for rows.Next(){v,e:=scanStory(rows);if e!=nil{return e};items=append(items,v)}
 if err=rows.Err();err!=nil{return err};if err=rows.Close();err!=nil{return err};if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"stories":items});return nil
}
func (s *server) publishStory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 var b struct{Caption string `json:"caption"`;Background string `json:"background"`;Music string `json:"music"`;Visibility string `json:"visibility"`;ClientID string `json:"clientId"`}
 if err=decode(w,r,&b);err!=nil{return err};b.Caption=strings.TrimSpace(b.Caption);if b.Music==""{b.Music="none"}
 if utf8.RuneCountInString(b.Caption)<1||utf8.RuneCountInString(b.Caption)>280||!oneOf(b.Background,"dawn","forest","ocean","night")||!oneOf(b.Music,"none","dawn","tide","starlight")||!oneOf(b.Visibility,"private","connections","close")||!clientIDRE.MatchString(b.ClientID){return fail(400,"Invalid story.")}
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 selectStory:="SELECT "+storyColumns+" FROM stories s JOIN accounts a ON a.id=s.author_id WHERE s.author_id=$1 AND s.client_id=$2"
 v,err:=scanStory(tx.QueryRowContext(ctx,selectStory,owner,b.ClientID))
 if err==nil{if v.MediaType!=nil||v.Caption!=b.Caption||v.Background!=b.Background||v.Music!=b.Music||v.Visibility!=b.Visibility{return fail(409,"Publication identity already used.")};if !v.ExpiresAt.After(time.Now()){return fail(410,"Story expired.")}}else{
  if !errors.Is(err,sql.ErrNoRows){return err};id,e:=randomHex(16);if e!=nil{return e}
  if _,err=tx.ExecContext(ctx,"INSERT INTO stories(id,author_id,client_id,caption,background,music,visibility) VALUES($1,$2,$3,$4,$5,$6,$7)",id,owner,b.ClientID,b.Caption,b.Background,b.Music,b.Visibility);err!=nil{return err}
  v,err=scanStory(tx.QueryRowContext(ctx,selectStory,owner,b.ClientID));if err!=nil{return err}
 }
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"story":v});return nil
}
func (s *server) deleteStory(w http.ResponseWriter,r *http.Request)error{
 owner,err:=s.actor(r);if err!=nil{return err};ctx:=r.Context()
 tx,err:=s.db.BeginTx(ctx,nil);if err!=nil{return err};defer tx.Rollback()
 if err=lockAccounts(ctx,tx,owner);err!=nil{return err};if err=validSession(ctx,tx,r,owner);err!=nil{return err}
 // Expire rather than erase the idempotency identity, so a retry cannot resurrect it.
 changed,err:=tx.ExecContext(ctx,"UPDATE stories SET expires_at=least(expires_at,now()) WHERE id=$1 AND author_id=$2",r.PathValue("story"),owner);if err!=nil{return err};n,err:=changed.RowsAffected();if err!=nil{return err};if n==0{return fail(404,"Story unavailable.")}
 if _,err=tx.ExecContext(ctx,"DELETE FROM story_media m USING stories s WHERE m.story_id=s.id AND s.id=$1 AND s.author_id=$2",r.PathValue("story"),owner);err!=nil{return err}
 if _,err=tx.ExecContext(ctx,"DELETE FROM story_views v USING stories s WHERE v.story_id=s.id AND s.id=$1 AND s.author_id=$2",r.PathValue("story"),owner);err!=nil{return err}
 if err=tx.Commit();err!=nil{return err};respond(w,200,map[string]any{"ownerId":owner,"storyId":r.PathValue("story"),"deleted":true});return nil
}

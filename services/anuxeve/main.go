package main

import (
 "context"
 "database/sql"
 "embed"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "log"
 "net/http"
 "net/url"
 "os"
 "os/signal"
 "strconv"
 "strings"
 "syscall"
 "time"
 "unicode/utf8"

 _ "github.com/jackc/pgx/v5/stdlib"
)

//go:embed schema.sql
var migrations embed.FS

type server struct {
 updatesEnabled bool
 updatesAppealsEnabled bool
 updatesActivitySchema, updatesActivityEnabled bool
 updatesTextSchema, updatesTextEnabled bool
 updatesPhotoSimilarity bool
 updatesRankSlots chan struct{}
 updatesRankOwners updatesRankOwners
 updatesDiscoveryLane updatesDiscoveryLane
 updatesReuseSlots chan struct{}
 updatesTelemetry *updatesServiceTelemetry
 updatesGraphEnabled bool
 updatesANNEnabled bool
 updatesEmbedder *updatesEmbedder
 updatesRankModel *updatesLinearRankModel
 updatesModelRollout updatesRankRollout
 updatesRankShadow *updatesRankShadow
 updatesCueShadow *updatesRankShadow
 updatesCueShadowVariant string
 updatesCombinedDB *sql.DB
 updatesRankPermit *updatesRankPermit
 updatesVideoSlots chan struct{}
 accountDeletionIntake bool
 accountDeletionOrigin string
 profileTreeEnabled bool // opt-in organ-frame API; no legacy profile changes
 privateScenePackEnabled bool // private owner save capability; cleanup is independent
 maskTransportEnabled bool // default off; set only after the Mask schema contract is verified
 db *sql.DB
 secret []byte
 mailURL, mailKey string
 mail *http.Client
 push *nativePushProviders
 billing *nativeStoreBilling
 legal *nativeLegalRelease
 kdf chan struct{}
 uploads chan struct{}
 streams chan struct{}
 accountEventHub accountEventHub
 roomRelay nativeRoomRelay
}

type apiError struct { Status int; Message string }
func (e apiError) Error() string { return e.Message }
func fail(status int, message string) error { return apiError{status,message} }
func respond(w http.ResponseWriter,status int,data any){
 w.Header().Set("Content-Type","application/json; charset=utf-8")
 w.Header().Set("Cache-Control","private, no-store")
 w.Header().Set("Vary","Authorization")
 w.Header().Set("X-Content-Type-Options","nosniff")
 w.WriteHeader(status)
 _ = json.NewEncoder(w).Encode(data)
}
// nativeUpdateGroupMetadata serves the metadata route already used by both native clients.
func (s *server) nativeUpdateGroupMetadata(w http.ResponseWriter, r *http.Request) error {
 owner, err := s.actor(r)
 if err != nil {
  return err
 }
 room := r.PathValue("room")
 if !nativeGroupID(room) {
  return fail(http.StatusNotFound, "Group unavailable.")
 }
 var input struct {
  RequesterID string          `json:"requesterId"`
  Name        *string         `json:"name"`
  Broadcast   *bool           `json:"broadcast"`
  Photo       json.RawMessage `json:"photo"`
  ExpectedPhoto *string       `json:"expectedPhoto"`
  ExpectedName *string        `json:"expectedName"`
  ExpectedBroadcast *bool     `json:"expectedBroadcast"`
  Screen      *bool           `json:"screenPrivacy"`
 }
 if err := decode(w, r, &input); err != nil {
  return err
 }
 if input.RequesterID != owner {
  return fail(http.StatusForbidden, "Account mismatch.")
 }
 var photo *string
 if len(input.Photo) != 0 {
  if err := json.Unmarshal(input.Photo, &photo); err != nil || photo == nil {
   return fail(http.StatusBadRequest, "Photo must be an upload path or an empty string.")
  }
 }
 if input.ExpectedName != nil && (input.Name == nil || input.ExpectedBroadcast != nil || input.Broadcast != nil || photo != nil || input.ExpectedPhoto != nil || input.Screen != nil) {
  return fail(http.StatusBadRequest,"Review the name separately from other room settings.")
 }
 if input.ExpectedBroadcast != nil && (input.Broadcast == nil || input.Name != nil || photo != nil || input.ExpectedPhoto != nil || input.Screen != nil) {
  return fail(http.StatusBadRequest,"Review announcement mode separately from other room settings.")
 }
 if input.ExpectedPhoto != nil && (photo == nil || input.Name != nil || input.Broadcast != nil || input.Screen != nil) {
  return fail(http.StatusBadRequest, "Review the photo separately from other settings.")
 }
 if input.Name == nil && input.Broadcast == nil && input.Screen == nil && photo == nil {
  return fail(http.StatusBadRequest, "No group settings were supplied.")
 }
 if input.Name != nil {
  name := strings.TrimSpace(*input.Name)
  if name == "" || utf8.RuneCountInString(name) > 60 || strings.ContainsRune(name, '\x00') {
   return fail(http.StatusBadRequest, "Group names must contain 1 to 60 characters.")
  }
  input.Name = &name
 }

 ctx := r.Context()
 tx, err := s.db.BeginTx(ctx, nil)
 if err != nil {
  return err
 }
 defer tx.Rollback()

 if err := lockNativeGroup(ctx, tx, r, owner, room, false); err != nil {
  return err
 }
 var role string
 if err := tx.QueryRowContext(ctx, "SELECT role FROM native_group_members WHERE room_id=$1 AND account_id=$2 AND left_at IS NULL", room, owner).Scan(&role); err != nil {
  return err
 }
 if (input.Name != nil || input.Broadcast != nil || photo != nil) && role != "admin" {
  return fail(http.StatusForbidden, "Group admin required.")
 }
 var metadataReceipt map[string]any
 if input.ExpectedName != nil || input.ExpectedBroadcast != nil {
  var previousName string
  var previousBroadcast bool
  if err=tx.QueryRowContext(ctx,"SELECT group_name,group_broadcast FROM rooms WHERE id=$1",room).Scan(&previousName,&previousBroadcast);err!=nil{return err}
  var field string;var previous,current any
  if input.ExpectedName!=nil {
   if previousName!=*input.ExpectedName{return fail(http.StatusConflict,"The group name changed. Review the current name before saving.")}
   field,previous,current="name",previousName,*input.Name
  }else{
   if previousBroadcast!=*input.ExpectedBroadcast{return fail(http.StatusConflict,"Announcement mode changed. Review the current setting before saving.")}
   field,previous,current="broadcast",previousBroadcast,*input.Broadcast
  }
  metadataReceipt=map[string]any{"version":1,"ownerId":owner,"roomId":room,"field":field,"previous":previous,"current":current}
 }
 var photoReceipt map[string]any
 if input.ExpectedPhoto != nil {
  previous, err := currentNativeGroupPhoto(ctx, tx, room)
  if err != nil { return err }
  if previous != *input.ExpectedPhoto {
   return fail(http.StatusConflict, "The group photo changed. Review the latest photo before choosing again.")
  }
  photoReceipt = map[string]any{"version":1,"ownerId":owner,"roomId":room,"previous":previous,"current":*photo}
 }
 photoChanged := false
 if photo != nil {
  photoChanged, err = setNativeGroupPhoto(ctx, tx, room, owner, *photo)
  if err != nil {
   return err
  }
 }
 result, err := tx.ExecContext(ctx, `UPDATE rooms
  SET group_name=COALESCE($2::text, group_name),
      group_broadcast=COALESCE($3::boolean, group_broadcast),
      group_screen_privacy=COALESCE($4::boolean, group_screen_privacy),
      changed_at=now()
  WHERE id=$1 AND (group_name IS DISTINCT FROM COALESCE($2::text, group_name)
   OR group_broadcast IS DISTINCT FROM COALESCE($3::boolean, group_broadcast)
   OR group_screen_privacy IS DISTINCT FROM COALESCE($4::boolean, group_screen_privacy)
   OR $5::boolean)`, room, input.Name, input.Broadcast, input.Screen, photoChanged)
 if err != nil {
  return err
 }
 changed, err := result.RowsAffected()
 if err != nil {
  return err
 }
 if changed != 0 {
  // Committed hints prompt both native clients to refresh the authoritative summary.
  if _, err := tx.ExecContext(ctx, "INSERT INTO account_events(account_id) SELECT recipient.account_id FROM native_group_members recipient JOIN rooms r ON r.id=recipient.room_id WHERE recipient.room_id=$1 AND recipient.left_at IS NULL AND "+nativeRoomVisible("recipient.account_id"), room); err != nil {
   return err
  }
 }
 conversation, err := nativeSummary(ctx, tx, room, owner)
 if err != nil {
  return err
 }
 if err := tx.Commit(); err != nil {
  return err
 }
 resultBody := map[string]any{"conversation": conversation}
 if photoReceipt != nil { resultBody["groupPhotoReceipt"] = photoReceipt }
 if metadataReceipt != nil { resultBody["groupMetadataReceipt"] = metadataReceipt }
 respond(w, http.StatusOK, resultBody)
 return nil
}

func errorResponse(w http.ResponseWriter,err error){
 var refusedDelete nativeDeleteItemRefusal
 if errors.As(err,&refusedDelete){
  w.Header().Set("Cache-Control","private, no-store")
  status:=http.StatusForbidden;if refusedDelete.reason=="expired"{status=http.StatusGone}
  respond(w,status,map[string]any{"error":refusedDelete.Error(),"code":"message_delete_item_refused","deletionRefusal":map[string]any{
   "version":1,"ownerId":refusedDelete.owner,"roomId":refusedDelete.room,"messageId":refusedDelete.id,"reason":refusedDelete.reason,
  }})
  return
 }
 var protectedForward nativeForwardPrivacyRefusal
 if errors.As(err,&protectedForward){
  privateNativeMessageResponse(w)
  respond(w,http.StatusGone,map[string]any{"error":protectedForward.Error(),
   "code":"forward_source_disappearing","clientId":protectedForward.clientID})
  return
 }
 var audioExpiry nativeProfileAudioExpired
 if errors.As(err,&audioExpiry){
  w.Header().Set("Cache-Control","private, no-store")
  w.Header().Set("Vary","Authorization")
  respond(w,http.StatusGone,map[string]any{"error":audioExpiry.Error(),"code":"profile_audio_expired","profileAudioExpiry":map[string]any{
   "version":1,"ownerId":audioExpiry.owner,"path":audioExpiry.asset+".wav","mediaType":"audio/wav",
   "uploadKey":audioExpiry.key,"digest":audioExpiry.digest,
  }})
  return
 }
 var storyExpiry nativeStoryUploadExpired
 if errors.As(err,&storyExpiry){
  w.Header().Set("Cache-Control","private, no-store")
  proof:=map[string]any{"version":1,"ownerId":storyExpiry.owner,"path":storyExpiry.path,"mediaType":storyExpiry.mediaType}
  if storyExpiry.publicationID!=""{proof["publicationId"]=storyExpiry.publicationID}else{
   proof["uploadKey"]=storyExpiry.uploadKey;proof["digest"]=storyExpiry.digest
  }
  respond(w,http.StatusGone,map[string]any{"error":storyExpiry.Error(),"code":"story_upload_expired","storyUploadExpiry":proof})
  return
 }
 var schedule nativeScheduleError
 if errors.As(err,&schedule){
  respond(w,schedule.status,map[string]string{"error":schedule.message,"code":schedule.code,"clientId":schedule.client})
  return
 }
 if errors.Is(err,errNativeMaskStartConflict){respond(w,http.StatusConflict,map[string]string{"error":errNativeMaskStartConflict.Error(),"code":"mask_start_conflict"});return}
 var maskAudience nativeMaskAudienceError
 if errors.As(err,&maskAudience){respond(w,maskAudience.status,map[string]string{"error":maskAudience.message,"code":"mask_audience"});return}
 var thread nativeThreadError
 if errors.As(err,&thread){respond(w,thread.status,map[string]string{"error":thread.message,"code":thread.code});return}
 var slow nativeSlowModeError
 if errors.As(err, &slow) {
  w.Header().Set("Retry-After", strconv.Itoa(slow.seconds))
  respond(w, http.StatusTooManyRequests, map[string]any{"error":slow.Error(),"retryAfter":slow.seconds})
  return
 }
 var pgError interface{ SQLState() string }
 if errors.As(err, &pgError) && pgError.SQLState() == "PTG01" {
  respond(w,410,map[string]string{"error":"This thread is no longer available.","code":"thread_gone"})
  return
 }
 if errors.As(err, &pgError) && pgError.SQLState() == "PAB01" {
  respond(w, http.StatusForbidden, map[string]string{"error": "Only admins can post in this group."})
  return
 }
 var e apiError
 if errors.As(err,&e){respond(w,e.Status,map[string]string{"error":e.Message});return}
 // Do not log SQL details or request bodies containing credentials.
 log.Print("request failed")
 respond(w,503,map[string]string{"error":"Service unavailable. Retry shortly."})
}
func decode(w http.ResponseWriter,r *http.Request,dst any) error{
 r.Body=http.MaxBytesReader(w,r.Body,32<<10)
 d:=json.NewDecoder(r.Body);d.DisallowUnknownFields()
 if err:=d.Decode(dst);err!=nil{return fail(400,"Invalid request.")}
 if err:=d.Decode(new(any));err!=io.EOF{return fail(400,"Invalid request.")}
 return nil
}
type endpoint func(http.ResponseWriter,*http.Request) error
func route(m *http.ServeMux,pattern string,h endpoint){
 m.HandleFunc(pattern,func(w http.ResponseWriter,r *http.Request){
  if err:=h(w,r);err!=nil{errorResponse(w,err)}
 })
}
func (s *server) routes() http.Handler{
 m:=http.NewServeMux()
 if s.updatesEnabled{s.registerUpdates(m)}
 route(m,"GET /legal",s.nativeLegalPage)
 route(m,"GET /legal/account-deletion",s.publicAccountDeletion)
 route(m,"POST /legal/account-deletion",s.publicAccountDeletion)
 route(m,"GET /legal/{document}",s.nativeLegalPage)
 route(m,"GET /api/health",s.health)
 route(m,"GET /api/v2/events",s.events)
 route(m,"GET /api/v2/native-live",s.nativeLive)
 route(m,"GET /api/v2/calls/config",s.callConfig)
 route(m,"GET /api/anuxeve/call-video-quality",s.nativeCallVideoQuality)
 route(m,"GET /api/anuxeve/call-voice-quality",s.nativeCallVoiceQuality)
 route(m,"GET /api/anuxeve/legacy-invitation",s.nativeLegacyInvitation)
 route(m,"PATCH /api/anuxeve/legacy-invitation",s.nativeLegacyInvitation)
 route(m,"GET /api/anuxeve/feature-previews/community-mentions",s.nativeCommunityPreview)
 route(m,"PATCH /api/anuxeve/feature-previews/community-mentions",s.nativeCommunityPreview)
 route(m,"POST /api/v2/native-calls/signals",s.nativeCallSend)
 route(m,"GET /api/v2/native-calls/feed",s.nativeCallFeed)
 route(m,"GET /api/v2/native-call-alerts/{call}",s.nativeCallAlert)
 route(m,"GET /api/v2/native-group-calls/{room}/state",s.nativeGroupCallProbe)
 route(m,"POST /api/v2/native-group-calls/{room}/signals",s.nativeGroupCallSignal)
 route(m,"GET /api/v2/native-group-calls/{room}/feed",s.nativeGroupCallFeed)
 route(m,"POST /api/v2/native-group-calls/{room}/ring",s.nativeGroupCallRing)
 route(m,"GET /api/v2/native-group-calls/rings",s.nativeGroupCallRings)
 route(m,"POST /api/v2/native-rooms/{room}/intent",s.nativeRoomRelayIntent)
 route(m,"GET /api/v2/native-rooms/{room}/feed",s.nativeRoomRelayFeed)
 route(m,"GET /api/calls",s.nativeCallHistory)
 route(m,"GET /api/v2/calls/groups",s.nativeGroupCallHistory)
 route(m,"GET /api/conversations/{room}/events",s.nativeGroupCalendar)
 route(m,"POST /api/conversations/{room}/events",s.createNativeGroupCalendarEvent)
 route(m,"DELETE /api/events/{event}",s.deleteNativeGroupCalendarEvent)
 route(m,"POST /api/events/{event}/rsvp",s.rsvpNativeGroupCalendarEvent)
 route(m,"POST /api/events/{event}/checkin",s.checkinNativeGroupCalendarEvent)
 route(m,"GET /api/reminders",s.nativeReminders)
 route(m,"POST /api/reminders",s.createNativeReminder)
 route(m,"PATCH /api/reminders/{reminder}",s.resolveNativeReminder)
 route(m,"DELETE /api/reminders/{reminder}",s.cancelNativeReminder)
 route(m,"GET /api/conversations/{room}/whiteboard",s.nativeWhiteboard)
 route(m,"POST /api/conversations/{room}/whiteboard",s.writeNativeWhiteboard)
 route(m,"DELETE /api/conversations/{room}/whiteboard",s.clearNativeWhiteboard)
 route(m,"GET /api/conversations/{room}/kanban",s.nativeKanbanBoard)
 route(m,"POST /api/conversations/{room}/kanban",s.createNativeKanbanCard)
 route(m,"PATCH /api/kanban/{card}",s.updateNativeKanbanCard)
 route(m,"DELETE /api/kanban/{card}",s.deleteNativeKanbanCard)
 route(m,"GET /api/users/{owner}/phrases",s.nativeQuickPhrases)
 route(m,"POST /api/users/{owner}/phrases",s.nativeQuickPhrases)
 route(m,"PATCH /api/users/{owner}/phrases",s.nativeQuickPhrases)
 route(m,"DELETE /api/users/{owner}/phrases",s.nativeQuickPhrases)
 route(m,"GET /api/folders",s.nativeFolders)
 route(m,"POST /api/folders",s.createNativeFolder)
 route(m,"PATCH /api/folders/{folder}",s.updateNativeFolder)
 route(m,"DELETE /api/folders/{folder}",s.deleteNativeFolder)
 route(m,"GET /api/folders/{folder}/conversations",s.nativeFolderMembership)
 route(m,"PUT /api/folders/{folder}/conversations",s.saveNativeFolderMembership)
 route(m,"GET /api/v2/calls",s.callList)
 route(m,"POST /api/v2/rooms/{room}/calls",s.startCall)
 route(m,"GET /api/v2/calls/{call}",s.getCall)
 route(m,"POST /api/v2/calls/{call}",s.changeCall)
 route(m,"POST /api/anuxeve/auth/signup-start",s.signupStart)
 route(m,"POST /api/anuxeve/auth/signup-verify",s.signupVerify)
 route(m,"POST /api/anuxeve/auth/login",s.login)
 route(m,"POST /api/anuxeve/auth/reset-start",s.resetStart)
 route(m,"POST /api/anuxeve/auth/reset-verify",s.resetVerify)
 route(m,"GET /api/anuxeve/auth/status",s.authStatus)
 route(m,"GET /api/anuxeve/auth/session",s.session)
 route(m,"DELETE /api/anuxeve/auth/session",s.logout)
 route(m,"GET /api/anuxeve/auth/security",s.security)
 route(m,"POST /api/anuxeve/auth/security",s.revokeOthers)
 route(m,"GET /api/anuxeve/auth/account-deletion",s.nativeObserveAccountDeletion)
 route(m,"POST /api/anuxeve/auth/account-deletion",s.nativeRequestAccountDeletion)
 route(m,"GET /api/anuxeve/auth/security/password",s.nativeObservePasswordChange)
 route(m,"POST /api/anuxeve/auth/security/password",s.nativeChangePassword)
 route(m,"GET /api/anuxeve/auth/security/sessions",s.nativeAccountSessions)
 route(m,"POST /api/anuxeve/auth/security/sessions/revoke",s.nativeAccountRevokeSession)
 route(m,"POST /api/anuxeve/auth/security/sessions/observe",s.nativeAccountObserveSession)
 route(m,"GET /api/users",s.nativeDirectory)
 route(m,"GET /api/users/check-username",s.checkUsername)
 route(m,"GET /api/users/{peer}",s.nativeProfileRead)
 route(m,"GET /api/users/{peer}/stats",s.nativeAccountFootprint)
 route(m,"GET /api/anuxeve/profile-cover/{subject}/{file}",s.nativeProfileCover)
 route(m,"GET /api/anuxeve/profile-avatar/{file}",s.nativeProfileAvatar)
 route(m,"PATCH /api/users/{peer}",s.nativeProfilePatch)
 route(m,"GET /api/v2/profile",s.profile)
 route(m,"POST /api/v2/presence",s.presenceHeartbeat)
 route(m,"GET /api/anuxeve/activity/{subject}",s.nativeActivityPresence)
 route(m,"PATCH /api/anuxeve/activity/{subject}",s.nativeActivityPresence)
 route(m,"PATCH /api/v2/profile",s.updateProfile)
 route(m,"GET /api/anuxeve/discovery",s.discoveryRead)
 route(m,"POST /api/anuxeve/discovery",s.discoverySave)
 route(m,"GET /api/anuxeve/discovery/nearby-live",s.nativeNearbyRead)
 route(m,"POST /api/anuxeve/discovery/nearby-live",s.nativeNearbyChange)
 route(m,"GET /api/anuxeve/discovery/boost",s.nativeDiscoveryBoost)
 route(m,"PATCH /api/anuxeve/discovery/boost",s.nativeDiscoveryBoost)
 route(m,"GET /api/anuxeve/global-chat",s.globalRead)
 route(m,"POST /api/anuxeve/global-chat",s.globalAction)
 route(m,"GET /api/anuxeve/global-chat/membership",s.nativeGlobalMembership)
 route(m,"POST /api/anuxeve/global-chat/membership",s.nativeGlobalMembership)
 route(m,"POST /api/anuxeve/global-chat/action-receipt",s.globalModerationReceipt)
 route(m,"POST /api/anuxeve/global-chat/receipt",s.globalSendReceipt)
 route(m,"POST /api/anuxeve/global-chat/cancel-send",s.globalCancelSend)
 route(m,"GET /api/anuxeve/connections",s.connections)
 route(m,"GET /api/anuxeve/connections/incoming-count",s.incomingConnectionCount)
 route(m,"GET /api/anuxeve/connection-preferences",s.getConnectionPreferences)
 route(m,"POST /api/anuxeve/connection-preferences",s.setConnectionPreferences)
 route(m,"GET /api/anuxeve/connections/{peer}",s.connection)
 route(m,"POST /api/anuxeve/connections/{peer}",s.changeConnection)
 route(m,"POST /api/anuxeve/connections/{peer}/auto-accept",s.setConnectionRule)
 route(m,"GET /api/anuxeve/connection-auto-accept",s.connectionRules)
 route(m,"GET /api/users/{peer}/block",s.nativeBlock)
 route(m,"POST /api/users/{peer}/block",s.nativeBlock)
 route(m,"DELETE /api/users/{peer}/block",s.nativeBlock)
 route(m,"POST /api/users/{peer}/block-review",s.nativeReviewedUnblock)
 route(m,"GET /api/users/{peer}/blocks",s.nativeBlocks)
 route(m,"GET /api/users/{peer}/report",s.nativeAccountReport)
 route(m,"POST /api/users/{peer}/report",s.nativeAccountReport)
 route(m,"GET /api/users/{peer}/report-receipt",s.nativeAccountReportReceipt)
 route(m,"GET /api/users/{peer}/safety",s.nativeAccountComparison)
 route(m,"POST /api/users/{peer}/safety",s.nativeAccountComparison)
 route(m,"DELETE /api/users/{peer}/safety",s.nativeAccountComparison)
 route(m,"POST /api/v2/blocks/{peer}",s.block)
 route(m,"DELETE /api/v2/blocks/{peer}",s.unblock)
 route(m,"GET /api/v2/communities",s.communities)
 route(m,"POST /api/v2/communities",s.createCommunity)
 route(m,"GET /api/v2/communities/{community}/review",s.nativeCommunityReview)
 route(m,"GET /api/v2/communities/{community}/invite-candidates",s.nativeCommunityInviteCandidates)
 route(m,"POST /api/v2/communities/{community}/membership",s.communityMembership)
 route(m,"POST /api/v2/communities/legacy-lounge/{community}/join",s.joinNativeLegacyLounge)
 route(m,"GET /api/v2/communities/{community}/members",s.communityMembers)
 route(m,"GET /api/v2/communities/{community}/messages",s.communityMessages)
 route(m,"GET /api/v2/communities/{community}/mentions",s.nativeCommunityMentions)
 route(m,"POST /api/v2/communities/{community}/reports",s.reportNativeCommunityMessage)
 route(m,"GET /api/v2/communities/{community}/reports/review",s.nativeCommunityModeration)
 route(m,"POST /api/v2/communities/{community}/reports/review",s.nativeCommunityModeration)
 route(m,"POST /api/v2/communities/{community}/messages",s.communitySend)
 route(m,"GET /api/conversations",s.nativeInbox)
 route(m,"GET /api/composer-state",s.nativeComposerState)
 route(m,"PATCH /api/composer-state",s.nativeComposerState)
 route(m,"GET /api/conversations/{room}/scheduled",s.nativeScheduleList)
 route(m,"POST /api/conversations/{room}/scheduled/create-v2",s.nativeScheduleCreate)
 route(m,"DELETE /api/scheduled/{schedule}",s.nativeScheduleCancel)
 route(m,"GET /api/leaderboard",s.nativeRoomLeaderboard)
 route(m,"GET /api/tournaments",s.nativeTournaments)
 route(m,"POST /api/tournaments",s.createNativeTournament)
 route(m,"POST /api/tournaments/create",s.createNativeTournament)
 route(m,"GET /api/tournaments/{tournament}",s.nativeTournamentDetail)
 route(m,"POST /api/tournaments/{tournament}/join",s.nativeTournamentJoin)
 route(m,"PATCH /api/tournaments/{tournament}",s.nativeTournamentFinish)
 route(m,"GET /api/games",s.nativeRoomGameList)
 route(m,"POST /api/games",s.createNativeRoomGame)
 route(m,"POST /api/games/create",s.createNativeRoomGame)
 route(m,"GET /api/games/{game}",s.nativeRoomGameRead)
 route(m,"POST /api/games/{game}/join",s.nativeRoomGameJoin)
 route(m,"POST /api/games/{game}/move",s.nativeRoomGameMove)
 route(m,"GET /api/hub/tasks",s.nativePersonalTaskList)
 route(m,"POST /api/hub/tasks",s.createNativePersonalTask)
 route(m,"PATCH /api/hub/tasks/{task}",s.changeNativePersonalTask)
 route(m,"DELETE /api/hub/tasks/{task}",s.changeNativePersonalTask)
 route(m,"GET /api/channels",s.nativeChannels)
 route(m,"POST /api/channels",s.createNativeChannel)
 route(m,"POST /api/channels/create-v2",s.createNativeChannel)
 route(m,"POST /api/channels/{channel}/subscribe",s.nativeChannelSubscription)
 route(m,"DELETE /api/channels/{channel}/subscribe",s.nativeChannelSubscription)
 route(m,"GET /api/mentions",s.nativeMentions)
 route(m,"GET /api/mentions/{message}",s.verifyNativeMention)
 route(m,"GET /api/search",s.nativeSearch)
 route(m,"POST /api/conversations",s.nativeCreateRoom)
 route(m,"POST /api/conversations/self",s.openNativeNotebook)
 route(m,"POST /api/conversations/create-v2",s.nativeCreateRoom)
 // The owner recovery controls remain available to the current protocol
 // so disabling transport cannot strand an already active mask.
 route(m,"GET /api/conversations/{room}/mask-sessions",s.nativeMaskSessionControl)
 route(m,"POST /api/conversations/{room}/mask-sessions",s.nativeMaskSessionControl)
 // Reporting an existing message remains possible if new masked sends are disabled.
 route(m,"POST /api/v2/rooms/{room}/mask-reports",s.nativeMaskReport)
 if s.maskTransportEnabled{
  route(m,"POST /api/v2/rooms/{room}/masked-messages",s.nativeMaskedSend)
  route(m,"POST /api/v2/rooms/{room}/mask-reveal-proofs",s.nativeMaskRevealProofs)
 }
 route(m,"POST /api/conversations/{room}/members",s.nativeGroupMembers)
 route(m,"PATCH /api/conversations/{room}/members",s.nativeGroupMembers)
 route(m,"DELETE /api/conversations/{room}/members",s.nativeGroupMembers)
 route(m,"PATCH /api/conversations/{room}/members/{peer}",s.nativeGroupMembers)
 route(m,"DELETE /api/conversations/{room}/members/{peer}",s.nativeGroupMembers)
 route(m,"GET /api/conversations/{room}",s.nativeRoom)
 route(m,"GET /api/conversations/{room}/theme",s.nativeRoomTheme)
 route(m,"PATCH /api/conversations/{room}/theme",s.nativeRoomTheme)
 route(m,"POST /api/conversations/{room}/invite",s.nativeGroupInviteManage)
 route(m,"DELETE /api/conversations/{room}/invite",s.nativeGroupInviteManage)
 route(m,"GET /api/invite/{code}",s.nativeGroupInviteOpen)
 route(m,"POST /api/invite/{code}/join",s.nativeGroupInviteOpen)
 route(m,"PATCH /api/conversations/{room}",s.nativeUpdateGroupMetadata)
 route(m,"PATCH /api/conversations/{room}/screen-privacy",s.nativeSetScreenPrivacy)
 route(m,"GET /api/conversations/{room}/screen-privacy/reviewed",s.nativeReadPersonalScreenPrivacy)
 route(m,"PATCH /api/conversations/{room}/screen-privacy/reviewed",s.nativeWritePersonalScreenPrivacy)
 route(m,"PATCH /api/conversations/{room}/screen-privacy/room",s.nativeReviewedRoomScreenPrivacy)
 route(m,"PATCH /api/conversations/{room}/disappearing",s.nativeSetDisappearing)
 route(m,"PATCH /api/conversations/{room}/slow-mode",s.nativeSetSlowMode)
 route(m,"PATCH /api/conversations/{room}/mute",s.nativeRoomMute)
 route(m,"PATCH /api/conversations/{room}/archive",s.nativeRoomArchive)
 route(m,"PATCH /api/messages/{message}",s.nativeEdit)
 route(m,"POST /api/messages/{message}/react-state",s.nativeReactState)
 route(m,"POST /api/messages/{message}/viewed",s.nativeViewOnce)
 route(m,"GET /api/uploads/once/{message}/{grant}",s.nativeViewOnceRead)
 route(m,"GET /api/v2/one-time-photos/{message}",s.nativeReviewedViewOnceRead)
 route(m,"POST /api/messages/{message}/save-state",s.nativeMutateSaved)
 route(m,"POST /api/users/{peer}/saved-state",s.nativeSavedStates)
 route(m,"GET /api/users/{peer}/saved",s.nativeSavedLibrary)
 route(m,"DELETE /api/messages/{message}",s.nativeDelete)
 route(m,"GET /api/anuxeve/dm-deletion/{room}",s.nativeRetirementRead)
 route(m,"POST /api/anuxeve/dm-deletion/{room}",s.nativeRetirementWrite)
 route(m,"GET /api/anuxeve/dm-deletion/receipts",s.nativeRetirementReceipts)
 route(m,"GET /api/conversations/{room}/messages",s.nativeMessages)
 route(m,"GET /api/conversations/{room}/topics",s.nativeTopics)
 route(m,"POST /api/conversations/{room}/topics",s.nativeCreateTopic)
 route(m,"DELETE /api/topics/{topic}",s.nativeRetireTopic)
 route(m,"GET /api/messages/{message}/thread-page",s.nativeThreadPage)
 route(m,"GET /api/conversations/{room}/message-window",s.nativeMessageWindow)
 route(m,"POST /api/v2/rooms/{room}/thread-counts",s.nativeThreadCounts)
 route(m,"GET /api/conversations/{room}/export-page",s.nativeExportPage)
 route(m,"POST /api/conversations/{room}/messages",s.nativeSend)
 route(m,"POST /api/conversations/{room}/reviewed-forward",s.nativeReviewedForward)
 route(m,"POST /api/conversations/{room}/poll",s.nativeCreatePoll)
 route(m,"POST /api/polls/{poll}/vote",s.nativeVotePoll)
 route(m,"POST /api/polls/{poll}/close",s.nativeClosePoll)
 route(m,"GET /api/conversations/{room}/read-intent",s.nativeReadIntent)
 route(m,"GET /api/conversations/{room}/read-state",s.nativeReadState)
 route(m,"POST /api/v2/notifications/message-state",s.nativeNotificationMessageState)
 route(m,"GET /api/messages/{message}/read-state",s.nativeMessageReadState)
 route(m,"POST /api/conversations/{room}/read-state",s.nativeMarkRead)
 route(m,"POST /api/conversations/{room}/read-state/private",s.nativeMarkReadPrivately)
 route(m,"PATCH /api/conversations/{room}/mark-unread",s.nativeMarkUnread)
 route(m,"PATCH /api/conversations/{room}/pin",s.pinConversation)
 route(m,"GET /api/conversations/{room}/pinned",s.pinnedMessages)
 route(m,"POST /api/messages/{message}/pin-state",s.pinMessageState)
 route(m,"DELETE /api/messages/{message}/pin",s.pinMessageState)
 route(m,"POST /api/messages/{message}/reviewed-unpin",s.reviewedUnpinMessage)
 route(m,"GET /api/v2/analytics",s.analytics)
 route(m,"GET /api/anuxeve/membership/analytics",s.analytics)
 route(m,"GET /api/anuxeve/support",s.supportRead)
 route(m,"POST /api/anuxeve/support",s.supportWrite)
 route(m,"POST /api/anuxeve/support/receipt",s.supportOperationReceipt)
 route(m,"GET /api/v2/rooms",s.rooms)
 route(m,"POST /api/v2/rooms",s.openRoom)
 route(m,"DELETE /api/v2/rooms/{room}",s.retireRoom)
 route(m,"GET /api/v2/rooms/{room}/messages",s.messages)
 route(m,"POST /api/v2/rooms/{room}/messages",s.send)
 route(m,"POST /api/v2/rooms/{room}/attachments",s.sendAttachment)
 route(m,"GET /api/v2/rooms/{room}/attachments/{message}",s.readAttachment)
 route(m,"GET /api/v2/rooms/{room}/attachments/{message}/proof",s.nativeAttachmentUseProof)
 route(m,"GET /api/v2/rooms/{room}/attachments/{message}/photo-proof",s.nativeRoomPhotoProof)
 route(m,"GET /api/v2/rooms/{room}/group-photo/{file}",s.nativeGroupPhotoRead)
 route(m,"GET /api/v2/upload-quota",s.uploadQuota)
 route(m,"POST /api/v2/rooms/{room}/read",s.readRoom)
 route(m,"GET /api/v2/rooms/{room}/activity",s.roomActivity)
 route(m,"GET /api/v2/rooms/{room}/presence",s.nativeRoomPresence)
 route(m,"POST /api/v2/rooms/{room}/typing",s.typing)
 route(m,"PATCH /api/v2/rooms/{room}/messages/{message}",s.editMessage)
 route(m,"DELETE /api/v2/rooms/{room}/messages/{message}",s.deleteMessage)
 route(m,"POST /api/push/register",s.nativePushRegistration)
 route(m,"DELETE /api/push/register",s.nativePushRegistration)
 route(m,"GET /api/settings",s.nativeSettings)
 route(m,"PATCH /api/settings",s.nativePatchSettings)
 route(m,"GET /api/anuxeve/chat-appearance",s.nativePaidChatTheme)
 route(m,"PATCH /api/anuxeve/chat-appearance",s.nativePaidChatTheme)
 route(m,"GET /api/v2/chat-preferences",s.chatPreferences)
 route(m,"PATCH /api/v2/chat-preferences",s.saveChatPreferences)
 route(m,"GET /api/stories",s.nativeStories)
 route(m,"POST /api/stories",s.nativePublishStory)
 route(m,"GET /api/stories/publication-audience",s.nativeStoryPublicationAudience)
 route(m,"POST /api/stories/video-upload",s.nativeStoryVideoUpload)
 route(m,"DELETE /api/stories/{story}",s.nativeDeleteStory)
 route(m,"GET /api/v2/stories/{story}/retirement",s.nativeStoryRetirement)
 route(m,"POST /api/stories/{story}/view",s.nativeStoryViewed)
 route(m,"GET /api/stories/{story}/view",s.nativeStoryViewers)
 route(m,"GET /api/stories/{story}/starlink/{target}",s.nativeLinkedStoryOpen)
 route(m,"GET /api/v2/stories/{story}/presentation",s.nativeStoryPresentation)
 route(m,"POST /api/uploads",s.nativeStoryUpload)
 route(m,"GET /api/uploads/{file}",s.nativeStoryUploadRead)
 route(m,"GET /api/v2/stories",s.stories)
 route(m,"POST /api/v2/stories",s.publishStory)
 route(m,"POST /api/v2/stories/media",s.publishStoryMedia)
 route(m,"GET /api/v2/stories/{story}/media",s.readStoryMedia)
 route(m,"POST /api/v2/stories/{story}/view",s.viewStory)
 route(m,"GET /api/v2/stories/{story}/viewers",s.storyViewers)
 route(m,"GET /api/anuxeve/story-circles",s.nativeCircles)
 route(m,"POST /api/anuxeve/story-circles",s.nativeSaveCircles)
 route(m,"GET /api/anuxeve/starlink/{story}",s.nativeStoryLinks)
 route(m,"POST /api/anuxeve/starlink/{story}",s.nativeChangeStoryLink)
 route(m,"GET /api/v2/stories/{story}/starlink-cross",s.nativeCrossStarlinkList)
 route(m,"POST /api/v2/stories/{story}/starlink-cross",s.nativeCrossStarlinkChange)
 route(m,"GET /api/v2/stories/{story}/starlink-cross/{target}",s.nativeCrossStarlinkOpen)
 route(m,"GET /api/v2/circles",s.circles)
 route(m,"PATCH /api/v2/circles",s.saveCircles)
 route(m,"DELETE /api/v2/stories/{story}",s.deleteStory)
 route(m,"GET /api/v2/tree",s.tree)
 route(m,"GET /api/v2/membership",s.membership)
 route(m,"GET /api/anuxeve/billing/catalog",s.nativeStoreCatalog)
 route(m,"POST /api/anuxeve/billing/claim",s.nativeStoreClaim)
 route(m,"POST /api/anuxeve/billing/notifications/apple",s.nativeAppleBillingNotice)
 route(m,"POST /api/anuxeve/billing/notifications/play",s.nativePlayBillingNotice)
 route(m,"GET /api/anuxeve/membership/{subject}",s.nativeMembership)
 route(m,"GET /api/anuxeve/profile-verification/{subject}",s.nativeProfileVerification)
 route(m,"GET /api/anuxeve/profile-trophies/{subject}",s.nativeTrophyShelf)
 route(m,"POST /api/anuxeve/profile-trophies/{subject}",s.nativeTrophyShelf)
 route(m,"PATCH /api/anuxeve/profile-trophies/{subject}/privacy",s.nativeTrophyShelf)
 route(m,"GET /api/anuxeve/membership/upload-quota",s.uploadQuota)
 route(m,"GET /api/anuxeve/tree",s.tree)
 route(m,"GET /api/anuxeve/profile-style/{subject}",s.nativeStyle)
 route(m,"POST /api/anuxeve/profile-style/{subject}",s.nativeSaveStyle)
 s.profileTreeRoutes(m)
 route(m,"GET /api/anuxeve/profile-world/{subject}",s.nativeWorld)
 route(m,"GET /api/anuxeve/me/profile-scene-pack",s.nativePrivateScenePack)
 route(m,"PATCH /api/anuxeve/me/profile-scene-pack",s.nativePrivateScenePack)
 route(m,"GET /api/anuxeve/priority-contacts",s.nativePriorityContacts)
 route(m,"GET /api/anuxeve/priority-contacts/{peer}",s.nativePriorityContact)
 route(m,"PATCH /api/anuxeve/priority-contacts/{peer}",s.nativePriorityContact)
 route(m,"GET /api/anuxeve/voice-bio/{subject}",s.nativeVoiceBio)
 route(m,"PATCH /api/anuxeve/voice-bio/{subject}",s.nativeVoiceBio)
 route(m,"GET /api/uploads/voice-bio/{subject}/{asset}",s.nativeVoiceBioRead)
 route(m,"GET /api/anuxeve/profile-track/{subject}",s.nativeProfileTrack)
 route(m,"PATCH /api/anuxeve/profile-track/{subject}",s.nativeProfileTrack)
 route(m,"GET /api/anuxeve/profile-soundtrack/{subject}",s.nativeProfileSoundtrack)
 route(m,"POST /api/anuxeve/profile-audio/observe-expiry",s.observeProfileAudioExpiry)
 route(m,"PATCH /api/anuxeve/profile-soundtrack/{subject}",s.nativeProfileSoundtrack)
 route(m,"PATCH /api/anuxeve/profile-soundtrack/{subject}/visibility",s.nativeProfileSoundtrackVisibility)
 route(m,"GET /api/uploads/profile-soundtrack/{subject}/{asset}",s.nativeProfileSoundtrackRead)
 route(m,"POST /api/anuxeve/profile-world/{subject}",s.nativeSaveWorld)
 route(m,"GET /api/v2/expression",s.expression)
 route(m,"PATCH /api/v2/expression",s.saveExpression)
 route(m,"GET /api/v2/stories/{story}/links",s.storyLinks)
 route(m,"POST /api/v2/stories/{story}/links",s.changeStoryLink)
 if s.billing!=nil&&s.billing.review{return storeReviewRouter(m)}
 return m
}
func (s *server) health(w http.ResponseWriter,r *http.Request)error{
 ctx,cancel:=context.WithTimeout(r.Context(),2*time.Second);defer cancel()
 if err:=s.db.PingContext(ctx);err!=nil{return err}
 respond(w,200,map[string]any{"ok":true,"service":"anuxeve-go","database":"up","nativeVideoStoriesVersion":1});return nil
}
func main(){
 if len(os.Args)>1&&os.Args[1]=="updates-photo-review"{
  if len(os.Args)!=3||os.Getenv("ANUXEVE_UPDATES_EVAL")!="isolated"{log.Fatal("updates-photo-review requires an isolated local study asset directory")}
  if err:=reviewUpdatesPhotos(os.Args[2],os.Stdin,os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="policy-readiness"{
  if !writeNativePolicyReadiness(os.Stdout,time.Now()){os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="history-group-archive-rehearsal"{
  if !writeNativeGroupArchiveRehearsal(os.Stdout){os.Exit(1)}
  return
 }
 if len(os.Args)>=2&&os.Args[1]=="history-group-message-preflight"{
  if len(os.Args)!=3{log.Fatal("history-group-message-preflight requires a reviewed private group roster path")}
  if status:=writeNativeHistoryGroupMessagePreflight(os.Stdin,os.Stdout,os.Args[2]);status!=0{os.Exit(status)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="history-group-preflight"{
  if status:=writeNativeHistoryGroupPreflight(os.Stdin,os.Stdout);status!=0{os.Exit(status)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="history-message-preflight"{
  if status:=writeNativeHistoryMessagePreflight(os.Stdin,os.Stdout);status!=0{os.Exit(status)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="history-pair-preflight"{
  if status:=writeNativeHistoryPairPreflight(os.Stdin,os.Stdout);status!=0{os.Exit(status)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="history-target-preflight"{
  if status:=writeNativeHistoryTargetPreflight(os.Stdin,os.Stdout);status!=0{os.Exit(status)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="account-erasure-inventory"{
  if !writeNativeErasureInventory(os.Stdin,os.Stdout){os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="call-readiness"{
  if !writeNativeCallReadiness(os.Stdout){os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="push-readiness"{
  if !writeNativePushReadiness(os.Stdout){os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="membership-readiness"{
  if !writeNativeMembershipReadiness(os.Stdout){os.Exit(1)}
  return
 }
 dsn:=os.Getenv("DATABASE_URL")
 if dsn==""{log.Fatal("DATABASE_URL required")}
 if len(os.Args)>1&&os.Args[1]=="updates-rank-capture"&&!permittedUpdatesEvalDSN(dsn){log.Fatal("Use a designated isolated rank evaluation database")}
 db,err:=sql.Open("pgx",dsn);if err!=nil{log.Fatal("database configuration invalid")};defer db.Close()
 db.SetMaxOpenConns(16);db.SetMaxIdleConns(4);db.SetConnMaxLifetime(15*time.Minute)
 ctx,cancel:=context.WithTimeout(context.Background(),30*time.Second)
 if err=db.PingContext(ctx);err!=nil{cancel();log.Fatal("database unavailable")}
 if len(os.Args)>1&&os.Args[1]=="updates-rank-capture"{
  cancel()
  ops,stop:=context.WithTimeout(context.Background(),10*time.Second)
  defer stop()
  if err:=captureUpdatesRank(ops,db,dsn,os.Args[2:],os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="updates-index-status"{
  cancel()
  ops,stop:=context.WithTimeout(context.Background(),3*time.Second);defer stop()
  if err:=reportUpdatesEmbeddingStatus(ops,db,os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="updates-schema-status"{
  cancel()
  ops,stop:=context.WithTimeout(context.Background(),6*time.Second);defer stop()
  if err:=reportUpdatesSchemaStatus(ops,db,os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)>1&&os.Args[1]=="profile-tree-maintain"{
  cancel()
  ops,stop:=context.WithTimeout(context.Background(),10*time.Second);defer stop()
  if err:=runProfileTreeMaintenance(ops,db,os.Args[2:],os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)>1&&os.Args[1]=="updates-moderation"{
  cancel()
  ops,stop:=context.WithTimeout(context.Background(),10*time.Second)
  defer stop()
  if err:=runUpdatesModeration(ops,db,os.Args[2:],os.Stdout);err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
  return
 }
 if len(os.Args)==2&&os.Args[1]=="migrate"{
  schema,err:=migrations.ReadFile("schema.sql");if err!=nil{cancel();log.Fatal("migration unavailable")}
  // pgx's simple protocol supports the explicit transactional SQL batch.
  if _,err=db.ExecContext(ctx,string(schema));err!=nil{cancel();log.Fatal("migration failed")}
  cancel();return
 }
 cancel()
 var ready bool
 if err=db.QueryRow("SELECT to_regclass('accounts') IS NOT NULL AND to_regclass('sessions') IS NOT NULL AND to_regclass('profile_expression') IS NOT NULL AND to_regclass('global_messages') IS NOT NULL AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('global_members') AND attname='rules_version' AND NOT attisdropped) AND to_regclass('account_events') IS NOT NULL AND to_regclass('direct_calls') IS NOT NULL AND to_regclass('story_media') IS NOT NULL AND to_regclass('message_observations') IS NOT NULL AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('message_observations') AND attname='receipt_shared' AND NOT attisdropped) AND to_regclass('native_settings_operations') IS NOT NULL AND to_regclass('block_operations') IS NOT NULL AND to_regclass('native_profile_operations') IS NOT NULL AND to_regclass('room_pins') IS NOT NULL AND to_regclass('support_messages') IS NOT NULL AND to_regclass('native_group_members') IS NOT NULL AND to_regclass('native_call_signals') IS NOT NULL AND to_regclass('native_group_calls') IS NOT NULL AND to_regclass('native_group_call_members') IS NOT NULL AND to_regclass('native_group_call_attempts') IS NOT NULL AND to_regclass('native_group_call_signals') IS NOT NULL AND to_regclass('native_group_call_ring_idx') IS NOT NULL AND to_regclass('native_group_ring_push_outbox') IS NOT NULL AND to_regclass('native_direct_ring_push_outbox') IS NOT NULL AND to_regclass('connection_accept_rules') IS NOT NULL AND to_regprocedure('anuxeve_retire_pair_circles()') IS NOT NULL AND to_regprocedure('anuxeve_group_broadcast_guard()') IS NOT NULL AND to_regclass('native_room_screen_privacy') IS NOT NULL AND to_regclass('native_group_photos') IS NOT NULL AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('rooms') AND attname='native_expiry_revision' AND NOT attisdropped) AND to_regprocedure('anuxeve_version_room_expiry()') IS NOT NULL AND to_regprocedure('anuxeve_apply_room_expiry()') IS NOT NULL AND to_regclass('native_group_send_times') IS NOT NULL AND to_regclass('native_message_reactions') IS NOT NULL AND to_regclass('native_message_polls') IS NOT NULL AND to_regclass('native_poll_options') IS NOT NULL AND to_regclass('native_poll_votes') IS NOT NULL AND to_regprocedure('anuxeve_redact_deleted_message_payload()') IS NOT NULL AND to_regclass('native_mask_sessions') IS NOT NULL AND to_regclass('native_mask_messages') IS NOT NULL AND to_regprocedure('anuxeve_check_mask_binding()') IS NOT NULL AND to_regclass('native_saved_state') IS NOT NULL AND to_regclass('native_saved_operations') IS NOT NULL AND to_regclass('native_group_topics') IS NOT NULL AND to_regprocedure('anuxeve_guard_thread_reply()') IS NOT NULL AND to_regprocedure('anuxeve_retire_thread_replies()') IS NOT NULL AND to_regclass('native_push_devices') IS NOT NULL AND to_regprocedure('anuxeve_unbind_revoked_push()') IS NOT NULL AND to_regclass('native_room_mutes') IS NOT NULL AND to_regclass('native_room_archives') IS NOT NULL AND to_regclass('native_composer_drafts') IS NOT NULL AND to_regclass('native_composer_operations') IS NOT NULL AND to_regprocedure('native_clear_retired_composers()') IS NOT NULL AND to_regclass('native_scheduled_messages') IS NOT NULL AND to_regprocedure('native_cancel_departed_schedules()') IS NOT NULL AND to_regclass('native_one_time_photo_grants_idx') IS NOT NULL AND to_regclass('native_voice_bios') IS NOT NULL AND to_regclass('native_priority_contacts') IS NOT NULL AND to_regclass('native_push_outbox') IS NOT NULL AND to_regclass('native_push_read_outbox') IS NOT NULL AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('native_push_devices') AND attname='quiet_timezone' AND NOT attisdropped) AND EXISTS(SELECT 1 FROM pg_attribute WHERE attrelid=to_regclass('connections') AND attname='signal_kind' AND NOT attisdropped) AND (SELECT count(*) FROM pg_attribute WHERE attrelid=to_regclass('accounts') AND attname IN ('preferred_connection_signal','connection_signal_revision','accepts_spark_requests','accepts_flare_requests','connection_limit') AND NOT attisdropped)=5").Scan(&ready);err!=nil||!ready{log.Fatal("Run explicit migration before starting the service")}
 secret,key:=os.Getenv("ANUXEVE_OTP_SECRET"),os.Getenv("ANUXEVE_OTP_DELIVERY_KEY")
 mailURL:=os.Getenv("ANUXEVE_OTP_DELIVERY_URL")
 parsed,err:=url.Parse(mailURL)
 if len(secret)<32||len(key)<32||err!=nil||parsed.Scheme!="https"||parsed.Host==""||parsed.User!=nil||parsed.Fragment!=""{log.Fatal("OTP delivery configuration required")}
 s:=&server{db:db,secret:[]byte(secret),mailURL:mailURL,mailKey:key,kdf:make(chan struct{},2),uploads:make(chan struct{},4),streams:make(chan struct{},64),mail:&http.Client{Timeout:8*time.Second,CheckRedirect:func(*http.Request,[]*http.Request)error{return http.ErrUseLastResponse}}}
 s.configureProfileTree()
 // Both native apps negotiate v2 and require an explicit mask selection.
 // Recovery stays available even on older schemas or during operator rollback.
 if os.Getenv("ANUXEVE_DISABLE_MASK_TRANSPORT")!="1"{
  ctx,cancel:=context.WithTimeout(context.Background(),3*time.Second)
  ready,err:=nativeMaskSchemaReady(ctx,db)
  cancel()
  if err!=nil||!ready{log.Print("Mask transport unavailable until its schema contract is ready")}else{s.maskTransportEnabled=true}
 }
 billingContext,billingCancel:=context.WithTimeout(context.Background(),3*time.Second)
 billing,billingErr:=loadNativeStoreBilling(billingContext,db)
 billingCancel()
 if billingErr!=nil{log.Print("Native store billing unavailable until its operator configuration and schema are ready")}
 s.billing=billing
 legal,legalErr:=loadConfiguredNativeLegalRelease(time.Now())
 if legalErr!=nil{log.Print("Approved Terms & Policies are unavailable")}
 s.legal=legal
 if os.Getenv("ANUXEVE_UPDATES_ENABLED")=="true"{
  c,cancel:=context.WithTimeout(context.Background(),3*time.Second)
  ready,err:=updatesSchemaReady(c,db)
  s.updatesEnabled=err==nil&&ready
  cancel()
  if s.updatesEnabled{
   if os.Getenv("ANUXEVE_UPDATES_APPEALS_ENABLED")=="true"{
    check,done:=context.WithTimeout(context.Background(),time.Second)
    s.updatesAppealsEnabled=updatesAppealsReady(check,db);done()
    if !s.updatesAppealsEnabled{log.Print("Updates appeals unavailable until the additive schema is ready")}
   }
   checkActivity,finishActivityCheck:=context.WithTimeout(context.Background(),time.Second)
   s.updatesActivitySchema=updatesActivityReady(checkActivity,db);finishActivityCheck()
   s.updatesActivityEnabled=s.updatesActivitySchema&&os.Getenv("ANUXEVE_UPDATES_ACTIVITY_ENABLED")=="true"
   checkText,finishTextCheck:=context.WithTimeout(context.Background(),time.Second)
   s.updatesTextSchema=updatesTextReady(checkText,db);finishTextCheck()
   s.updatesTextEnabled=s.updatesTextSchema&&os.Getenv("ANUXEVE_UPDATES_EDITING_ENABLED")=="true"
   s.updatesVideoSlots=make(chan struct{},1)
   s.updatesRankSlots=make(chan struct{},3)
   s.updatesReuseSlots=make(chan struct{},4)
   if os.Getenv("ANUXEVE_UPDATES_SERVING_METRICS")=="true"{s.updatesTelemetry=&updatesServiceTelemetry{}}
   s.updatesGraphEnabled=os.Getenv("ANUXEVE_UPDATES_GRAPH_ENABLED")=="true"
   if os.Getenv("ANUXEVE_UPDATES_PHOTO_SIMILARITY")=="true"{
    check,done:=context.WithTimeout(context.Background(),time.Second)
    s.updatesPhotoSimilarity=updatesPhotoReady(check,db);done()
    if !s.updatesPhotoSimilarity{log.Print("Updates photo similarity unavailable; exact reupload handling remains enabled")}
   }
   s.updatesRankModel=loadUpdatesLinearRankModel(os.Getenv("ANUXEVE_UPDATES_RANK_MODEL"),os.Getenv("ANUXEVE_UPDATES_RANK_SHA256"),updatesRichVersion(s.updatesPhotoSimilarity))
   s.updatesModelRollout=parseUpdatesRankRollout(os.Getenv("ANUXEVE_UPDATES_MODEL_ROLLOUT_ID"),os.Getenv("ANUXEVE_UPDATES_MODEL_BASIS_POINTS"))
   s.updatesRankPermit=newUpdatesRankPermit(os.Getenv("ANUXEVE_UPDATES_RANK_LIVE_PERMIT_FILE"),s.updatesModelRollout.id,s.updatesRankModel)
   if s.updatesTelemetry!=nil&&s.updatesRankModel!=nil&&s.updatesModelRollout.basis==0&&!s.updatesPhotoSimilarity{s.updatesRankShadow=newUpdatesRankShadow(os.Getenv("ANUXEVE_UPDATES_RANK_SHADOW_BASIS_POINTS"))}
   if s.updatesTelemetry!=nil&&s.updatesRankShadow==nil&&s.updatesModelRollout.basis==0&&!s.updatesPhotoSimilarity{s.configureUpdatesCueShadow(os.Getenv("ANUXEVE_UPDATES_CUE_SHADOW_BASIS_POINTS"),os.Getenv("ANUXEVE_UPDATES_CUE_SHADOW_VARIANT"))}
   if s.cueShadowVariant()==updatesCombinedV1{
    pool,poolErr:=newUpdatesCombinedPool(dsn)
    if poolErr!=nil{
     s.configureUpdatesCueShadow("","")
     log.Print("Updates combined shadow disabled: database pool configuration invalid")
    }else{
     s.updatesCombinedDB=pool
     defer pool.Close()
    }
   }
   s.updatesEmbedder=newUpdatesEmbedder(os.Getenv("ANUXEVE_UPDATES_EMBED_URL"),os.Getenv("ANUXEVE_UPDATES_EMBED_MODEL"))
   if s.updatesEmbedder!=nil&&os.Getenv("ANUXEVE_UPDATES_ANN_ENABLED")=="true"{
    check,done:=context.WithTimeout(context.Background(),2*time.Second)
    s.updatesANNEnabled=updatesANNReady(check,db);done()
    if !s.updatesANNEnabled{log.Print("Updates ANN unavailable; bounded semantic fallback remains enabled")}
   }
  }
  if err!=nil||!s.updatesEnabled{log.Print("Updates unavailable until its schema is ready")}
 }
 s.accountDeletionIntake=os.Getenv("ANUXEVE_ACCOUNT_DELETION_INTAKE")=="true"
 s.privateScenePackEnabled=os.Getenv("ANUXEVE_PRIVATE_SCENE_PACK_ENABLED")=="true"
 s.accountDeletionOrigin=deletionPublicOrigin(os.Getenv("ANUXEVE_ACCOUNT_DELETION_PUBLIC_ORIGIN"))
 address:=os.Getenv("ANUXEVE_LISTEN");if strings.TrimSpace(address)==""{address="127.0.0.1:8080"}
 httpServer:=&http.Server{Addr:address,Handler:s.routes(),ReadHeaderTimeout:5*time.Second,ReadTimeout:15*time.Second,WriteTimeout:25*time.Second,IdleTimeout:60*time.Second,MaxHeaderBytes:16<<10}
 stop,done:=signal.NotifyContext(context.Background(),os.Interrupt,syscall.SIGTERM);defer done()
 push,pushErr:=loadNativePushProviders()
 if pushErr!=nil{log.Print(pushErr.Error())}
 s.push=push
 if s.push!=nil{
  for i:=0;i<4;i++{go s.runNativePushWorker(stop)}
  for i:=0;i<2;i++{go s.runNativeReadPushWorker(stop)}
  for i:=0;i<2;i++{
   go s.runNativeRingPushWorker(stop, false)
   go s.runNativeRingPushWorker(stop, true)
  }
 }
 go s.runStoreMembershipVerifier(stop)
 go s.accountEventHub.listen(stop, dsn)
 go s.roomRelay.sweep(stop)
 go s.roomRelay.runLease(stop,db)
 go s.runNativeScheduleWorker(stop)
 go s.runNativeNearbyExpiry(stop)
 for i:=0;i<4;i++{go s.runResetDeliveryWorker(stop)}
 for i:=0;i<4;i++{go s.runSignupDeliveryWorker(stop)}
 go s.runNativeDirectCallExpiry(stop)
 go s.runNativeGroupCallExpiry(stop)
 go s.runNativeRingQueueExpiry(stop)
 if s.profileTreeEnabled{go s.runProfileTreeWorker(stop)}
 go s.maintenance(stop)
 if s.updatesRankPermit!=nil{go s.updatesRankPermit.run(stop)}
 if s.updatesEnabled{go s.runUpdatesIndex(stop);go s.runUpdatesPageJanitor(stop);go s.runUpdatesRetention(stop);if s.updatesTelemetry!=nil{go s.reportUpdatesServiceTelemetry(stop)};if s.updatesEmbedder!=nil{go s.runUpdatesEmbeddings(stop)}}
 go func(){<-stop.Done();ctx,cancel:=context.WithTimeout(context.Background(),10*time.Second);defer cancel();_ = httpServer.Shutdown(ctx)}()
 log.Print("Anuxeve migration target listening")
 if err=httpServer.ListenAndServe();!errors.Is(err,http.ErrServerClosed){log.Fatal("HTTP server failed")}
}

func (s *server) maintenance(ctx context.Context){
 ticker:=time.NewTicker(time.Hour);defer ticker.Stop()
 for{
  select{case <-ctx.Done():return;case <-ticker.C:
   c,cancel:=context.WithTimeout(ctx,10*time.Second)
   // Buckets mix minute/hour widths; keep the newest 48 hours of either.
   _,_ = s.db.ExecContext(c,"DELETE FROM auth_challenges WHERE expires_at<now()-interval '1 hour'")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_room_mutes WHERE muted_until<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_activity_leases WHERE expires_at<=clock_timestamp()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_activity_manual WHERE expires_at<=clock_timestamp()")
   _,_ = s.db.ExecContext(c,"WITH gone AS (UPDATE messages SET native_view_grant_hash=NULL,native_view_session_hash=NULL,native_view_grant_until=NULL WHERE native_view_grant_until<=now() RETURNING id) DELETE FROM message_media p USING gone WHERE p.message_id=gone.id")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_push_outbox WHERE expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_push_read_outbox WHERE expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_push_devices d USING sessions s WHERE s.token_hash=d.session_hash AND (s.expires_at<=now() OR s.revoked_at IS NOT NULL)")
   _,_ = s.db.ExecContext(c,"DELETE FROM sessions WHERE expires_at<now()-interval '1 day' OR revoked_at<now()-interval '1 day'")
   _,_ = s.db.ExecContext(c,"DELETE FROM auth_throttle WHERE (bucket>10000000 AND bucket<extract(epoch from now())/60-2880) OR (bucket<=10000000 AND bucket<extract(epoch from now())/3600-48)")
   _,_ = s.db.ExecContext(c,"WITH expired AS (UPDATE messages SET body=\x27Expired message\x27,deleted_at=now(),file_name=NULL,media_type=NULL,media_size=NULL WHERE expires_at<=now() AND deleted_at IS NULL RETURNING id) DELETE FROM message_media a USING expired e WHERE a.message_id=e.id")
   _,_ = s.db.ExecContext(c,"UPDATE direct_calls SET state=\x27expired\x27,offer=NULL,answer=NULL,ended_at=now(),revision=revision+1 WHERE state IN (\x27ringing\x27,\x27active\x27) AND expires_at<=now()")
   _ = s.expireNativeUploads(c)
   _,_ = s.db.ExecContext(c,"DELETE FROM story_media m USING stories s WHERE m.story_id=s.id AND s.expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM story_views v USING stories s WHERE v.story_id=s.id AND s.expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_story_personal_seen v USING stories s WHERE v.story_id=s.id AND s.expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_call_signals WHERE expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_group_call_signals WHERE expires_at<=now()")
   _,_ = s.db.ExecContext(c,"DELETE FROM native_group_call_attempts WHERE expires_at<=now()")
   _ = s.pruneNativeGroupCallHistory(c)
   s.pruneNativeCommunityMentions(c)
   s.pruneNativeCommunityReviews(c)
   _,_ = s.db.ExecContext(c,"DELETE FROM account_events WHERE created_at<now()-interval '1 day'")
   if s.billing!=nil{
    _,_ = s.db.ExecContext(c,"DELETE FROM native_store_billing_events WHERE received_at<now()-interval '14 days'")
   }
   _,_ = s.db.ExecContext(c,"DELETE FROM room_typing WHERE expires_at<now()-interval '1 minute'")
   cancel()
  }
 }
}

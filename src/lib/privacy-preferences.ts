/** Keep the actual persisted privacy choice separate from its derived
 * disclosure gates. Invisible mode must never overwrite a prior last-seen
 * preference; returning to available respects that original choice. */
type PrivacyKey='readReceipts'|'lastSeenVisible'|'typingVisible'|'notifPreviews'|'storyViewReceipts'
type PresenceMode='available'|'away'|'dnd'|'invisible'
function rawPreference(raw:string|null|undefined,key:PrivacyKey):boolean{
  if(raw===null)return true
  if(typeof raw!=='string')return false
  try{
    const value:unknown=JSON.parse(raw)
    if(!value||typeof value!=='object'||Array.isArray(value))return false
    const row=value as Record<string,unknown>
    return !Object.prototype.hasOwnProperty.call(row,key)||row[key]===true
  }catch{return false}
}
export function presencePreference(raw:string|null|undefined):PresenceMode{
  if(raw===null)return 'available'
  if(typeof raw!=='string')return 'invisible'
  try{
    const value:unknown=JSON.parse(raw)
    if(!value||typeof value!=='object'||Array.isArray(value))return 'invisible'
    const mode=(value as Record<string,unknown>).presenceMode
    if(mode===undefined)return 'available'
    return mode==='available'||mode==='away'||mode==='dnd'||mode==='invisible'?mode:'invisible'
  }catch{return 'invisible'}
}
export function privacyPreferenceEnabled(raw:string|null|undefined,key:PrivacyKey|'messageAlerts'):boolean{
  const mode=presencePreference(raw)
  if(key==='messageAlerts'){
    // DND silences alerts entirely (the availability feature's own gate).
    // Corrupt or non-object settings are NOT consent to reveal TEXT, but
    // the alert itself still flows with the preview withheld: the standing
    // fail-closed contract (message-notification suite, a9126a7b) is on
    // disclosure, not delivery. The silent-drop reading broke that suite
    // (R107) and shipped suite-unverified; delivery here is neutral
    // metadata ("you have a message"), never message content.
    return mode!=='dnd'
  }
  if((key==='lastSeenVisible'||key==='typingVisible')&&mode==='invisible')return false
  return rawPreference(raw,key)
}
export function privacyPreferenceSnapshot(raw:string|null|undefined){
  return {
    notifPreviews:rawPreference(raw,'notifPreviews'),
    readReceipts:rawPreference(raw,'readReceipts'),
    lastSeenVisible:rawPreference(raw,'lastSeenVisible'),
    typingVisible:rawPreference(raw,'typingVisible'),
    storyViewReceipts:rawPreference(raw,'storyViewReceipts'),
    presenceMode:presencePreference(raw),
    privateAccount:privateAccountEnabled(raw),
  }
}


export function privateAccountEnabled(raw:string|null|undefined):boolean{
 if(raw==null)return false
 try{const p=JSON.parse(raw);return !p||typeof p!=='object'||Array.isArray(p)||('privateAccount' in p&&p.privateAccount!==false)}
 catch{return true}
}

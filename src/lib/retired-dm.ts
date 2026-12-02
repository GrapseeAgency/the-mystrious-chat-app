'use client'
// Only a confirmed server retirement receipt may establish this fence.
const retired=new Map<string,Set<string>>()
export function isRetiredDm(owner:string,room:string){return retired.get(owner)?.has(room)===true}
export function markRetiredDm(owner:string,room:string){
 let rooms=retired.get(owner)
 if(!rooms){rooms=new Set();retired.set(owner,rooms)}
 const fresh=!rooms.has(room)
 rooms.add(room)
 return fresh
}

import { randomUUID } from 'node:crypto'
import { db } from '@/lib/db'
import type { Prisma } from '../../../../../prisma/generated-client'
import { membershipOwner,activeMembership } from '@/lib/anuxeve/membership'
import { socialJson } from '@/lib/anuxeve/connections'
export const dynamic='force-dynamic'
type Ticket={id:string;ownerId:string;subject:string;category:string;state:string;priority:number|bigint;updatedAtMs:bigint}
type Message={id:string;role:string;body:string;createdAtMs:bigint}
type Tx=Prisma.TransactionClient
function ticket(t:Ticket){return {id:t.id,ownerId:t.ownerId,subject:t.subject,category:t.category,state:t.state,priority:Number(t.priority),updatedAt:new Date(Number(t.updatedAtMs)).toISOString()}}
async function schema(tx:Tx){const r=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM sqlite_master WHERE type='table' AND name IN ('AnuxeveSupportStaff','AnuxeveSupportTicket','AnuxeveSupportMessage')`;return Number(r[0]?.n)===3}
async function staffAllowed(tx:Tx,actor:string){const r=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveSupportStaff WHERE userId=${actor} AND enabled=1`;return Number(r[0]?.n)===1}
async function snapshot(tx:Tx,actor:string,staff:boolean,id:string){
 const canStaff=await staffAllowed(tx,actor)
 if(staff&&!canStaff)return socialJson({error:'Support staff access required.'},403)
 if(id){
  const r=await tx.$queryRaw<Ticket[]>`SELECT * FROM AnuxeveSupportTicket WHERE id=${id} AND (${staff?1:0}=1 OR ownerId=${actor})`
  if(!r[0])return socialJson({error:'Ticket unavailable.'},404)
  const messages=await tx.$queryRaw<Message[]>`SELECT id,role,body,createdAtMs FROM AnuxeveSupportMessage WHERE ticketId=${id} ORDER BY createdAtMs,id LIMIT 100`
  return socialJson({ownerId:actor,canStaff,staff,tickets:[],ticket:ticket(r[0]),messages:messages.map(m=>({id:m.id,role:m.role,body:m.body,createdAt:new Date(Number(m.createdAtMs)).toISOString()}))})
 }
 const rows=staff?await tx.$queryRaw<Ticket[]>`SELECT * FROM AnuxeveSupportTicket WHERE state='open' ORDER BY priority DESC,updatedAtMs,id LIMIT 30`:await tx.$queryRaw<Ticket[]>`SELECT * FROM AnuxeveSupportTicket WHERE ownerId=${actor} ORDER BY updatedAtMs DESC,id LIMIT 30`
 return socialJson({ownerId:actor,canStaff,staff,tickets:rows.map(ticket),ticket:null,messages:[]})
}
export async function GET(req:Request){
 const actor=await membershipOwner(req);if(actor instanceof Response)return actor
 const q=new URL(req.url).searchParams
 return db.$transaction(async tx=>{if(!await schema(tx))return socialJson({error:'Support migration required.'},503);return snapshot(tx,actor,q.get('staff')==='1',q.get('ticketId')??'')},{isolationLevel:'Serializable'})
}
export async function POST(req:Request){
 const actor=await membershipOwner(req);if(actor instanceof Response)return actor
 const raw=await req.text();if(raw.length>16384)return socialJson({error:'Request too large.'},413)
 let b:Record<string,unknown>;try{const parsed=JSON.parse(raw);if(!parsed||typeof parsed!=='object'||Array.isArray(parsed))throw Error();b=parsed}catch{return socialJson({error:'Invalid support request.'},400)}
 const str=(key:string)=>typeof b[key]==='string'?(b[key] as string).trim():''
 const action=str('action'),clientId=str('clientId'),subject=str('subject'),category=str('category'),body=str('body'),staff=b.staff===true
 let id=str('ticketId')
 if(!['create','reply','close'].includes(action)||(action!=='close'&&(clientId.length<16||clientId.length>128||!body||Array.from(body).length>2000)))return socialJson({error:'Invalid support request.'},400)
 return db.$transaction(async tx=>{
  if(!await schema(tx))return socialJson({error:'Support migration required.'},503)
  if(staff&&!await staffAllowed(tx,actor))return socialJson({error:'Support staff access required.'},403)
  const now=BigInt(Date.now()),role=staff?'staff':'user'
  if(action==='create'){
   if(staff||!subject||Array.from(subject).length>120||!['help','issue','account','billing'].includes(category))return socialJson({error:'Invalid ticket.'},400)
   const old=await tx.$queryRaw<Array<{id:string;subject:string;category:string;body:string}>>`SELECT t.id,t.subject,t.category,m.body FROM AnuxeveSupportTicket t JOIN AnuxeveSupportMessage m ON m.ticketId=t.id AND m.authorId=t.ownerId AND m.clientId=t.clientId WHERE t.ownerId=${actor} AND t.clientId=${clientId}`
   if(old[0]){if(old[0].subject!==subject||old[0].category!==category||old[0].body!==body)return socialJson({error:'Request ID already used.'},409);id=old[0].id}else{
    const counts=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveSupportTicket WHERE ownerId=${actor} AND (state='open' OR createdAtMs>${now-86400000n})`
    if(Number(counts[0]?.n)>=10)return socialJson({error:'Too many recent or open tickets.'},429)
    const m=await activeMembership(tx,actor,Number(now)),priority=m.tier==='legacy'?2:m.tier==='elite'?1:0
    id=randomUUID()
    await tx.$executeRaw`INSERT INTO AnuxeveSupportTicket(id,ownerId,clientId,subject,category,priority,createdAtMs,updatedAtMs) VALUES(${id},${actor},${clientId},${subject},${category},${priority},${now},${now})`
    await tx.$executeRaw`INSERT INTO AnuxeveSupportMessage(id,ticketId,authorId,role,clientId,body,createdAtMs) VALUES(${randomUUID()},${id},${actor},'user',${clientId},${body},${now})`
   }
  }else{
   const t=await tx.$queryRaw<Ticket[]>`SELECT * FROM AnuxeveSupportTicket WHERE id=${id} AND (${staff?1:0}=1 OR ownerId=${actor})`
   if(!t[0])return socialJson({error:'Ticket unavailable.'},404)
   if(action==='close'){await tx.$executeRaw`UPDATE AnuxeveSupportTicket SET state='closed',updatedAtMs=${now} WHERE id=${id} AND state='open'`}else{
    const old=await tx.$queryRaw<Array<{body:string;role:string}>>`SELECT body,role FROM AnuxeveSupportMessage WHERE ticketId=${id} AND authorId=${actor} AND clientId=${clientId}`
    if(old[0]){if(old[0].body!==body||old[0].role!==role)return socialJson({error:'Request ID already used.'},409)}else{
     if(t[0].state!=='open')return socialJson({error:'Ticket closed.'},409)
     const n=await tx.$queryRaw<Array<{n:bigint}>>`SELECT COUNT(*) AS n FROM AnuxeveSupportMessage WHERE ticketId=${id}`
     if(Number(n[0]?.n)>=100)return socialJson({error:'Thread limit reached.'},409)
     await tx.$executeRaw`INSERT INTO AnuxeveSupportMessage(id,ticketId,authorId,role,clientId,body,createdAtMs) VALUES(${randomUUID()},${id},${actor},${role},${clientId},${body},${now})`
     await tx.$executeRaw`UPDATE AnuxeveSupportTicket SET updatedAtMs=${now} WHERE id=${id}`
    }
   }
  }
  return snapshot(tx,actor,staff,id)
 },{isolationLevel:'Serializable'})
}

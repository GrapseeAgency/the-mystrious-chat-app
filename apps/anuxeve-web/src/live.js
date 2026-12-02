// Authenticated fetch-based SSE: no bearer in query string, storage or cookies.
export function connectLive(token,owner,onRefresh,onClosed){
 const controller=new AbortController()
 let active=true
 const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms))
 async function loop(){
  let retry=500
  while(active&&!controller.signal.aborted){
   try{
    const r=await fetch('/api/v2/events',{headers:{Authorization:'Bearer '+token,Accept:'text/event-stream'},cache:'no-store',credentials:'omit',signal:controller.signal})
    if(r.status===401||r.status===403){if(active)onClosed();return}
    if(!r.ok||!r.body||!r.headers.get('content-type')?.includes('text/event-stream'))throw Error('Live stream unavailable.')
    const reader=r.body.getReader(),decoder=new TextDecoder();let buffer=''
    retry=500
    try{
     while(active){
      const part=await reader.read();if(part.done)break
      buffer+=decoder.decode(part.value,{stream:true})
      if(buffer.length>32768)throw Error('Invalid event stream.')
      let i
      while((i=buffer.indexOf('\n\n'))>=0){
       const frame=buffer.slice(0,i);buffer=buffer.slice(i+2)
       const raw=frame.split('\n').find(x=>x.startsWith('data: '))
       if(!raw)continue
       const value=JSON.parse(raw.slice(6))
       if(value.ownerId!==owner)throw Error('Live event owner mismatch.')
       if(value.kind==='closed'){if(active)onClosed();return}
       if(value.kind==='refresh'&&active)onRefresh()
      }
     }
    }finally{await reader.cancel().catch(()=>{});reader.releaseLock()}
   }catch(e){if(controller.signal.aborted)return}
   if(active){await sleep(retry);retry=Math.min(10000,retry*2)}
  }
 }
 void loop()
 return ()=>{active=false;controller.abort()}
}

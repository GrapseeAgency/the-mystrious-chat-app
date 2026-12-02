'use client'
import {useEffect,useRef,useState} from 'react'
import {Music2,VolumeX} from 'lucide-react'
import {synth} from '@/components/profile/anuxeve-world'
export function StoryMusicButton({track}:{track?:string}){
 const active=useRef<{context:AudioContext;source:AudioBufferSourceNode}|null>(null)
 const [playing,setPlaying]=useState(false),[error,setError]=useState(false)
 function stop(){const previous=active.current;active.current=null;if(previous){try{previous.source.stop()}catch{}void previous.context.close().catch(()=>{})}setPlaying(false)}
 useEffect(()=>{const hide=()=>{if(document.hidden)stop()};document.addEventListener('visibilitychange',hide);return()=>{document.removeEventListener('visibilitychange',hide);const previous=active.current;active.current=null;if(previous){try{previous.source.stop()}catch{}void previous.context.close().catch(()=>{})}}},[])
 if(!track||!['dawn','tide','starlight'].includes(track))return null
 return <button type="button" title={error?'Sound unavailable; retry':track} aria-label={playing?'Stop soundtrack':'Play '+track+' soundtrack'} onClick={async e=>{e.stopPropagation();if(active.current){stop();return}setError(false);try{const context=new AudioContext(),source=context.createBufferSource();active.current={context,source};source.buffer=synth(context,track);source.connect(context.destination);source.onended=()=>{if(active.current?.source===source)stop()};await context.resume();if(active.current?.source!==source)return;source.start(0,0,5);setPlaying(true)}catch{stop();setError(true)}}} className="flex size-10 shrink-0 items-center justify-center rounded-full bg-white/10 text-white">{playing?<VolumeX size={18}/>:<Music2 size={18}/>}</button>
}

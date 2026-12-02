import {readCircles,saveCircles} from '@/lib/anuxeve/story-circles'
import {storyJson} from '@/lib/story-access'
export const dynamic='force-dynamic'
export async function GET(req:Request){try{return await readCircles(req)}catch{return storyJson({error:'Story circles unavailable.'},{status:503})}}
export async function POST(req:Request){try{return await saveCircles(req)}catch{return storyJson({error:'Circle save not confirmed.'},{status:503})}}

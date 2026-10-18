import {z} from 'zod';
import {filmShotSchema,narrationSchema,filmRenderRevision,type FilmDraft,type Film} from './film';

const sha256=z.string().regex(/^[a-f0-9]{64}$/);
export const narratedSettingsSchema=z.object({voice:narrationSchema.shape.voice.default('af_heart'),speed:narrationSchema.shape.speed.default(1.05),
  look:z.enum(['captions','bold','spoken']).default('bold'),pace:z.enum(['quick','relaxed']).default('quick'),dissolve:z.number().min(0).max(.25).default(.125)});
export const narratedSourcesSchema=z.object({shots:z.array(filmShotSchema).min(1).max(16)});
export const narratedCutSchema=z.object({
  name:z.string().trim().min(1).max(100),aspect:z.enum(['landscape','portrait','square']),
  look:z.enum(['captions','bold','spoken']).default('captions'),
  dissolve:z.number().min(0).max(.25).default(.125),
  pace:z.enum(['quick','relaxed']).default('quick'),
  beats:z.array(z.object({shot:filmShotSchema,pictureSHA256:sha256,text:z.string().trim().min(1).max(240),
    voice:z.object({assetId:z.string().uuid(),sha256})})).min(1).max(16),
});
export type NarratedCutInput=z.infer<typeof narratedCutSchema>;
export type NarratedCut={identity:string,draft:FilmDraft,manifest:unknown,duration:number,
  ledger:{name:string,start:number,end:number,voiceStart?:number,voiceEnd?:number,spokenText?:string,caption:string,shotNumbers:number[]}[]};

/** Reordering different pictures keeps the written line attached to its media. */
export function narratedRowKeys(shots:FilmDraft['shots']){
  const count=new Map<string,number>();
  return shots.map(shot=>{const media=shot.assetId||shot.renderId!,at=count.get(media)||0;count.set(media,at+1);return `${media}:${at}`;});
}

/** Stable serialization is shared with native export admission. */
export function canonicalJSON(value:unknown):string{
  function sorted(item:any):any{
    if(Array.isArray(item))return item.map(sorted);
    if(item&&typeof item==='object')return Object.fromEntries(Object.keys(item).sort().filter(key=>item[key]!==undefined).map(key=>[key,sorted(item[key])]));
    return item;
  }
  return JSON.stringify(sorted(value));
}
export async function filmExportKey(draft:FilmDraft,revision=filmRenderRevision){
  const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(canonicalJSON(draft)));
  return `film-r${revision}-`+Array.from(new Uint8Array(digest),byte=>byte.toString(16).padStart(2,'0')).join('');
}
export function exportAttemptKey(base:string,films:Pick<Film,'state'|'requestKey'>[]){
  const prior=films.flatMap(film=>{
    if(film.requestKey===base)return [{film,attempt:0}];
    const suffix=film.requestKey?.startsWith(base+'-retry-')?film.requestKey.slice(base.length+7):'';
    return /^\d+$/.test(suffix)?[{film,attempt:Number(suffix)}]:[];
  }).sort((a,b)=>b.attempt-a.attempt)[0];
  const attempt=prior?prior.attempt+(prior.film.state==='failed'?1:0):0;
  return attempt?`${base}-retry-${attempt}`:base;
}

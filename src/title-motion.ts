import type { FilmDraft } from './film';
export type FilmTitle = NonNullable<FilmDraft['titles']>[number];
const clamp = (value:number) => Math.max(0,Math.min(1,value));
export const kineticAnimations = new Set(['build','typewriter','impact','wipe']);
export function titleMotion(title:FilmTitle,time:number) {
  const length=title.end-title.start,elapsed=time-title.start;
  const duration=Math.min(title.motionDuration ?? .8,length*.8),progress=clamp(elapsed/duration);
  const fade=Math.min(.25,length/3),exit=clamp((length-elapsed)/fade);
  const ease=1-(1-progress)**3;
  const back=1+2.70158*(progress-1)**3+1.70158*(progress-1)**2;
  const characters=Array.from(title.text);
  return {duration,progress,ease,exit,
    opacity:title.animation==='none'?1:title.animation==='impact'?exit*clamp(elapsed/Math.min(.12,duration)):kineticAnimations.has(title.animation)?exit:Math.min(clamp(elapsed/fade),exit),
    scale:1+.16*(1-back),visibleCharacters:Math.floor(characters.length*progress),
    caret:progress<1&&Math.floor(Math.max(0,elapsed)*4)%2===0,
  };
}
export function wordMotion(index:number,count:number,elapsed:number,duration:number) {
  const delay=count>1?duration*.65*index/(count-1):0;
  const progress=clamp((elapsed-delay)/(duration*(count>1?.35:1)));
  const ease=1-(1-progress)**3;
  return {opacity:ease,y:(1-ease)*.4};
}

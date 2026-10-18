import {test} from 'node:test';
import assert from 'node:assert/strict';
import {filmTitleSchema} from '../src/film.js';
import {titleMotion,wordMotion} from '../src/title-motion.js';

const title={id:'00000000-0000-4000-8000-000000000001',text:'Make it yours.',start:1,end:4,
  style:'headline' as const,position:'center' as const,color:'#ffffff',animation:'build' as const,motionDuration:1,fontSize:112};
test('kinetic title timing and size survive a portable project round trip',()=>{
  for(const animation of ['build','typewriter','impact','wipe'] as const){
    const layer={...title,animation};assert.deepEqual(filmTitleSchema.parse(JSON.parse(JSON.stringify(layer))),layer);
  }
  assert.equal(filmTitleSchema.safeParse({...title,fontSize:500}).success,false);
  assert.equal(filmTitleSchema.safeParse({...title,motionDuration:0}).success,false);
});
test('word entrances settle before the hold and scrub by film time',()=>{
  const beginning=titleMotion(title,1),middle=titleMotion(title,1.5),hold=titleMotion(title,3);
  assert.equal(beginning.progress,0);assert.equal(middle.progress,.5);assert.equal(hold.progress,1);
  assert.equal(wordMotion(2,3,0,1).opacity,0);assert.equal(wordMotion(2,3,1,1).opacity,1);
  assert.equal(wordMotion(0,3,.2,1).opacity>wordMotion(2,3,.2,1).opacity,true);
  assert.equal(titleMotion({...title,animation:'typewriter'},2).visibleCharacters,Array.from(title.text).length);
  assert.equal(titleMotion({...title,animation:'impact'},1).opacity,0);
  assert.equal(titleMotion({...title,animation:'impact'},2).scale,1);
});

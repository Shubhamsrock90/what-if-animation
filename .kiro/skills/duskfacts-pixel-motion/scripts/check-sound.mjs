import {readFileSync} from 'node:fs';
import {strict as assert} from 'node:assert';
import {actionFrame,contactPhase} from './sound-motion.mjs';
const [plan,timing]=process.argv.slice(2);
const p=JSON.parse(readFileSync(plan)),tl=JSON.parse(readFileSync(timing));
assert.equal(tl.fps,p.fps);assert.equal(tl.frames,p.frames);
const ids=new Set();
for(const e of p.events){
  const shot=tl.shots.find(s=>s.shot===e.shot);
  assert(shot&&shot.start_frame<=e.frame&&e.frame<shot.end_frame_exclusive,e.id);
  assert(!ids.has(e.id));ids.add(e.id);
}
for(const s of p.slow) {
  const sh=tl.shots.find(x=>x.shot===s.shot);
  assert(sh.start_frame<=s.start&&s.end<=sh.end_frame_exclusive);
  assert(p.events.some(x=>x.frame===s.hit&&x.shot===s.shot));
  assert.equal(contactPhase(s.hit,s),.5);
  assert.equal(contactPhase(s.start,s),0);
  assert.equal(contactPhase(s.end,s),1);
  for(let i=s.start-1;i<s.end+1;i++){
    const rate=actionFrame(i+1,s)-actionFrame(i,s);
    assert(rate>=s.rate-1e-8 && rate<=1+1e-8);
    assert(contactPhase(i+1,s)>=contactPhase(i,s));
  }
}
console.log('Verified '+p.events.length+' effects and '+p.slow.length+' speed ramps against the picture timeline.');

// node verify-frames.mjs public/frog 1 1350
import {readFileSync} from 'node:fs';
import {pngName} from './effects.mjs';
const [dir='public/frog',a='1',b='1350']=process.argv.slice(2);
const first=Number(a),last=Number(b);
if(!Number.isInteger(first)||!Number.isInteger(last)||first<1||last<first) throw Error('Use inclusive positive frame numbers');
let bad=0;
for(let i=first;i<=last;i++) {
  const name=pngName(i-1,dir);
  try{
    const f=readFileSync(name);
    if(f.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||f.readUInt32BE(16)!==360||
       f.readUInt32BE(20)!==640||f.subarray(-8).toString('hex')!=='49454e44ae426082')
      throw Error('Expected complete 360x640 PNG');
  }catch(err){if(++bad<=8)console.error(name,err.message);}
}
if(bad)throw Error(bad+' invalid or missing frames');
console.log('Checked '+(last-first+1)+' PNG frames from '+dir);

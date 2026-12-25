// Original deterministic stereo effects. No samples, network, audio packages or music.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
const [input,out]=process.argv.slice(2);
if(!input||!out) throw Error('node synth-sfx.mjs path/to/sound.json output-dir');
const raw=readFileSync(input), p=JSON.parse(raw), R=p.rate, F=p.fps, S=R/F, N=p.frames*S;
if(R!==48000||!Number.isInteger(S)||!Number.isInteger(N)||N<2*R)throw Error('Expected 48 kHz, integral samples/frame, >=2 seconds');
mkdirSync(out,{recursive:true});
const sha=b=>createHash('sha256').update(b).digest('hex');
const tau=Math.PI*2, sin=Math.sin, exp=Math.exp, db=x=>10**(x/20);
const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const gate=(f,w)=>w?smooth((f-w.start)/w.fade)*smooth((w.end-f)/w.fade):0;
function random(seed) {
  let x=seed|0 || 1;
  return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/2147483648-1};
}
function band(lo,hi) {
  let a=0,b=0;
  const x=1-exp(-tau*lo/R),y=1-exp(-tau*hi/R);
  return u=>{a+=x*(u-a);b+=y*(u-b);return b-a};
}
const stereo=()=>[new Float32Array(N),new Float32Array(N)];
const bed=stereo(),fx=stereo();
if(p.bed!=='none') {
  const cross=Math.min(R,Math.floor(N/4));
  // Overlap the tail into the front, preserving a continuous noise pattern on replay.
  const noiseStream=seed=>{
    const rng=random(seed), low=band(100,425),air=band(710,2400),warm=band(36,1100),a=new Float32Array(N+cross);
    for(let i=0;i<a.length;i++){
      const w=rng(),t=tau*i/N;
      a[i]=warm(low(w))*(.85+.14*sin(4*t+.8)+.07*sin(17*t))+
        .055*air(w)*(.8+.14*sin(9*t+1));
    }
    for(let i=0;i<cross;i++){
      const u=smooth(i/cross)*Math.PI/2;
      a[i]=a[i]*sin(u)+a[N+i]*Math.cos(u);
    }
    return a;
  };
  const mid=noiseStream(p.seed),side=noiseStream(p.seed+113);
  let sum=0;
  for(let i=0;i<N;i++){
    const t=i/R, u=tau*i/N;
    // Soft distant insects. Suppressed inside the mouth.
    const insect=p.bed==='pond'?.008*sin(tau*2920*t+3*sin(28*u))*Math.pow(.5+.5*sin(14*u),8)*(.56+.44*sin(811*u)):0;
    const m=mid[i]+insect, s=.42*side[i];
    sum+=m*m+s*s;
    bed[0][i]=m+s;bed[1][i]=m-s;
  }
  const gain=db(p.bedRmsDb)/Math.sqrt(sum/N);
  for(let i=0;i<N;i++){
    const f=i/S;
    let dip=(p.interior?.db??0)*gate(f,p.interior);
    for(const w of p.quiet||[])dip+=w.db*gate(f,w);
    for(const w of p.slow||[])dip-=2.5*gate(f,{...w,fade:w.ramp});
    const g=gain*db(dip);
    bed[0][i]*=g;bed[1][i]*=g;
  }
}
function make(e) {
  const seed=Number.parseInt(sha(e.id).slice(0,8),16)^p.seed;
  const rng=random(seed), low=band(155,640), high=band(680,3250), soft=band(58,1600),n=e.frames*S;
  const a=new Float32Array(n), secs=n/R, k=e.pitch??1;
  let peak=0;
  for(let i=0;i<n;i++){
    const t=i/R,u=i/n,noise=rng(), l=soft(low(noise)),h=high(noise), env=sin(Math.PI*u)**2;
    const tone=f=>sin(tau*f*t*k);
    const sweep=(f,g,c=16)=>tau*k*(g*t+(f-g)*(1-exp(-c*t))/c);
    const bubble=(offset,f,d)=>{
      const z=t-offset;if(z<0)return 0;
      const ph=tau*f*k*(z+.44*z*z/d);
      return smooth(z/.004)*exp(-4*z/d)*(sin(ph)+.13*sin(2.04*ph));
    };
    let v=0;
    switch(e.kind) {
      case 'chirp': {
        const b=(t*16.5)%1, syllable=Math.floor(t*16.5);
        v=env*(.76+.24*sin(40*t))*(syllable%5===4?0:1)*sin(Math.PI*b)**3*
          (sin(tau*2670*t*k+.8*sin(tau*16.5*t))+.06*tone(3870)+.12*h);break;
      }
      case 'tap':v=(tone(495)+.49*tone(756)+.29*tone(1467))*exp(-t*46)+2.6*h*exp(-t*138);break;
      case 'drop':v=bubble(0,615,.18)+.18*bubble(.041,950,.12)+.25*h*exp(-t*66);break;
      case 'ripples':v=bubble(0,480,.23)+.49*bubble(.095,740,.15)+.26*bubble(.251,550,.2)+.26*l*env;break;
      case 'pop':v=exp(-u*10)*(sin(sweep(755,195,16/secs))+.23*sin(sweep(1230,440,23/secs))+.8*l)+.32*bubble(.13*secs,320,.31*secs);break;
      case 'gulp':v=.7*exp(-5*u)*sin(sweep(340,112,16/secs))+.55*bubble(secs*.17,190,.37*secs)+.2*bubble(.43*secs,330,.3*secs)+l*env;break;
      case 'press':v=sin(Math.PI*u)**1.7*(.68*sin(sweep(286,114,3/secs))+.24*sin(sweep(570,227,3/secs))+.93*l);break;
      case 'pulse':v=exp(-u*6)*(sin(sweep(236,108,14/secs))+.31*sin(sweep(420,220,14/secs))+l);break;
      case 'pluck':v=exp(-u*8)*(sin(sweep(612,318,66))+.4*tone(651)+.12*tone(961)+1.6*h*exp(-t*115));break;
      case 'hush':v=env*(1.7*l+.13*(1-u)*h+.067*sin(sweep(275,106,2.9/secs)));break;
      case 'brush':v=env*(l+.19*h)*(.88+.12*sin(37*t));break;
      case 'pull':v=env*(l+.12*h+.15*sin(tau*k*(148*t+62*t*u)+.6*sin(51*t)));break;
      case 'slide':v=env*(l+.09*h+.044*sin(sweep(412,162,3/secs)))+.05*bubble(.64*secs,300,.22);break;
      case 'motor':v=(.86+.14*sin(tau*27*t))*(tone(144)+.32*tone(288)+.1*tone(576)+.76*l);break;
      case 'spark':v=(h+.45*l)*exp(-u*6)*(.3+.7*Math.pow(.5+.5*sin(tau*47*t),6));break;
      default:throw Error('Unknown sound '+e.kind);
    }
    const edge=smooth(t/(e.kind==='tap'?.0018:.004))*smooth((secs-t)/Math.min(.05,.18*secs));
    a[i]=v*edge;peak=Math.max(peak,Math.abs(a[i]));
  }
  if(!(peak>0))throw Error(e.id+' is silent');
  for(let c=0;c<2;c++){
    const g=db(e.db)/peak*Math.sqrt(1+(c?1:-1)*e.pan);
    for(const [delay,wet] of [[0,1],[c?.027:.022,.09],[c?.053:.061,.045],[c?.091:.087,.025]]){
      const start=e.frame*S+Math.round(delay*R);
      for(let i=0;i<n;i++){
        if(!p.loop && start+i>=N)break;
        fx[c][(start+i)%N]+=a[i]*g*wet;
      }
    }
  }
}
const ids=new Set();
for(const e of p.events){
  if(!Number.isInteger(e.frame)||e.frame<0||e.frame>=p.frames||!Number.isInteger(e.frames)||e.frames<1||
    !(Math.abs(e.pan)<=1)||!(e.db<=0)||ids.has(e.id))throw Error('Invalid event '+e.id);
  ids.add(e.id);make(e);
}
function save(name,channels) {
  const b=Buffer.alloc(44+N*4);
  b.write('RIFF');b.writeUInt32LE(b.length-8,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);
  b.writeUInt16LE(1,20);b.writeUInt16LE(2,22);b.writeUInt32LE(R,24);b.writeUInt32LE(R*4,28);
  b.writeUInt16LE(4,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(4*N,40);
  let peak=0;
  for(let i=0;i<N;i++)for(let c=0;c<2;c++){
    const y=channels[c][i];peak=Math.max(peak,Math.abs(y));
    if(!Number.isFinite(y)||Math.abs(y)>=1)throw Error('Bad sample. Reduce cue levels.');
    b.writeInt16LE(Math.round(y*32767),44+4*i+c*2);
  }
  writeFileSync(join(out,name),b);
  return {name,sha256:sha(b),samplePeakDbFS:+(20*Math.log10(peak)).toFixed(2)};
}
const outputs=[save('ambience.wav',bed),save('accents.wav',fx)];
for(let c=0;c<2;c++)for(let i=0;i<N;i++)fx[c][i]+=bed[c][i];
outputs.push(save('sfx.wav',fx));
const ledger={method:'Local procedural synthesis from equations and seeded noise',inputAudio:[],sampleLibraries:[],
  generatedWith:'synth-sfx.mjs',sourceSha256:sha(readFileSync(fileURLToPath(import.meta.url))),
  cueSha256:sha(raw),sampleRateHz:R,channels:2,samplesPerChannel:N,seed:p.seed,cues:ids.size,outputs};
writeFileSync(join(out,'provenance.json'),JSON.stringify(ledger,null,2)+'\n');
console.log(outputs);

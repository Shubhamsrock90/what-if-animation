// Run with a narration-only recording, the production effects WAV and a NEW output file.
import {spawnSync} from 'node:child_process';
import {mkdtempSync,rmSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
const [voice,sfx,dest,trim='4']=process.argv.slice(2);
if (!voice||!sfx||!dest||!dest.toLowerCase().endsWith('.wav')||existsSync(dest))
  throw Error('node mix-voice.mjs voice.wav sfx.wav new-master.wav [sfxGainDb=4] (output must be new)');
const gain=Number(trim);
if(!Number.isFinite(gain)||gain>9||gain< -24)throw Error('SFX gain must be -24 to +9 dB');
function run(bin,args){
  const r=spawnSync(bin,args,{encoding:'utf8',maxBuffer:8000000});
  if (r.error)throw r.error;
  if (r.status!==0)throw Error(r.stderr.slice(-1600));
  return r;
}
const ff=(...args)=>run('ffmpeg',['-hide_banner','-nostats','-nostdin','-n',...args]);
function duration(f){
  return Number(run('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',f]).stdout.trim());
}
const dur=duration(sfx),spoken=duration(voice);
if(!Number.isFinite(dur+spoken)||spoken<=0||dur<=0||spoken>dur+0.001)throw Error('Check durations. Fit the voice to picture first. Never cut a word.');
const tmp=mkdtempSync(join(tmpdir(),'dusk-mix-')),v=join(tmp,'voice.wav'),m=join(tmp,'sum.wav');
const fmt='aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo';
const end='aresample=48000,apad,atrim=end_sample='+Math.round(dur*48000);
const write=['-ar','48000','-ac','2','-c:a','pcm_f32le'];
function measure(f,pre,target,tp) {
  const report=ff('-i',f,'-af',pre+',loudnorm=I='+target+':TP='+tp+':LRA=9:print_format=json','-f','null','-').stderr;
  const a=report.lastIndexOf('{'),b=report.lastIndexOf('}');
  const x=JSON.parse(report.slice(a,b+1));
  if (![x.input_i,x.input_tp,x.input_lra,x.input_thresh,x.target_offset].every(n=>Number.isFinite(Number(n))))throw Error('Empty or unmeasurable audio');
  return x;
}
function normalize(f,pre,to,target,tp,encoding) {
  const x=measure(f,pre,target,tp);
  const filter=pre+',loudnorm=I='+target+':TP='+tp+':LRA=9:linear=true:measured_I='+x.input_i+
    ':measured_TP='+x.input_tp+':measured_LRA='+x.input_lra+':measured_thresh='+x.input_thresh+
    ':offset='+x.target_offset+','+end;
  ff('-i',f,'-af',filter,...encoding,to);
}
try {
  normalize(voice,fmt+',highpass=f=70',v,-16,-3,write);
  const graph='[0:a]asplit=2[main][key];[1:a]'+fmt+',volume='+gain+'dB[bed];'+
   '[bed][key]sidechaincompress=threshold=0.055:ratio=2.2:attack=12:release=230:mix=0.73[ducked];'+
   '[main][ducked]amix=inputs=2:normalize=0:duration=first,'+end+'[out]';
  ff('-i',v,'-i',sfx,'-filter_complex',graph,'-map','[out]',...write,m);
  normalize(m,fmt,dest,-15,-1.5,['-ar','48000','-ac','2','-c:a','pcm_s24le']);
  const x=measure(dest,fmt,-15,-1.5);
  console.log(JSON.stringify({seconds:duration(dest),integratedLUFS:x.input_i,truePeakDBTP:x.input_tp,sfxGainDb:gain}));
  if(Number(x.input_tp)>-1||Math.abs(Number(x.input_i)+15)>1)console.warn('Outside target. Listen and adjust the master before use.');
} finally {rmSync(tmp,{recursive:true,force:true});}

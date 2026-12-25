// Standalone Remotion entry. Technical test only. Do not register this in the main entry.
import {createElement as h, useLayoutEffect, useRef} from 'react';
import {Composition, registerRoot, useCurrentFrame, useVideoConfig} from 'remotion';
import * as T from 'three';
import {interval, blitScene} from './pixel-motion.mjs';
import {drawMeter,drawSparks} from './effects.mjs';

function buildProbe(){
  const renderer=new T.WebGLRenderer({antialias:false,alpha:false,preserveDrawingBuffer:true});
  renderer.setPixelRatio(1);
  renderer.setSize(360,640,false);
  renderer.localClippingEnabled=true;
  const scene=new T.Scene();
  scene.background=new T.Color(0x0a1027);
  const cam=new T.OrthographicCamera(-1.8,1.8,3.2,-3.2,.1,30);
  cam.position.set(0,0,6);cam.lookAt(0,0,0);
  scene.add(new T.HemisphereLight(0xffedcd,0x8463cf,1.45));
  function light(color,strength,x,y,z){
    const l=new T.DirectionalLight(color,strength); l.position.set(x,y,z);scene.add(l);
  }
  light(0xffdb9e,2.75,-3,4,3);light(0x66aaff,4,2,2,-3);
  const cut=new T.Plane(new T.Vector3(-1,0,0),1.6);
  const shell=new T.Mesh(new T.SphereGeometry(1.4,64,48),new T.MeshToonMaterial({
    color:0x74c63b,side:T.DoubleSide,clippingPlanes:[cut]}));
  scene.add(shell);
  const core=new T.Group();scene.add(core);
  const ring=new T.Mesh(new T.TorusGeometry(.75,.13,12,48),new T.MeshToonMaterial({color:0xffad29}));
  core.add(ring);
  const hub=new T.Mesh(new T.OctahedronGeometry(.4),new T.MeshToonMaterial({color:0x57d0f8}));
  core.add(hub);
  for(let j=0;j<3;j++){
    const arm=new T.Mesh(new T.BoxGeometry(.12,1.5,.14),new T.MeshToonMaterial({color:0xda6458}));
    arm.rotation.z=j*Math.PI/3;core.add(arm);
  }
  const plate=document.createElement('canvas');plate.width=360;plate.height=640;
  const ctx=plate.getContext('2d');
  if(!ctx) throw new Error('2D canvas unavailable');
  return {
    draw(frame,fps,out,hud,sparks) {
      const t=frame/fps, opened=interval(t,.2,1.4)-interval(t,2.35,3);
      cut.constant=1.6-2.55*opened;
      core.rotation.set(.26,.38*Math.cos(t*2),t*1.9);
      renderer.render(scene,cam);
      ctx.drawImage(renderer.domElement,0,0);
      if(sparks) drawSparks(ctx,{frame,fps,start:Math.round(fps*1.5),x:255,y:320});
      if(hud) drawMeter(ctx,opened,'CUT');
      blitScene(plate,out);
    },
    release(){
      scene.traverse(m=>{if(m.isMesh){m.geometry.dispose();m.material.dispose();}});
      renderer.dispose();
    }
  };
}
function Probe({hud=false,sparks=false}){
  const frame=useCurrentFrame(),{fps}=useVideoConfig();
  const el=useRef(null), live=useRef(null);
  useLayoutEffect(()=>{
    const probe=buildProbe();live.current=probe;
    return ()=>{probe.release();live.current=null;};
  },[]);
  useLayoutEffect(()=>{
    live.current.draw(frame,fps,el.current.getContext('2d'),hud,sparks);
  },[frame,fps,hud,sparks]);
  return h('canvas',{ref:el,width:1080,height:1920,style:{display:'block'}});
}
const Root=()=>h(Composition,{id:'PixelProbe',component:Probe,width:1080,height:1920,
  fps:30,durationInFrames:90,defaultProps:{hud:false,sparks:false}});
registerRoot(Root);

// Standalone Remotion entry for Blender PNG plates. No three or WebGL required.
import {createElement as h} from 'react';
import {AbsoluteFill, Img, Composition, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import {pngName} from './effects.mjs';
function Plate({dir='frog'}) {
  const frame=useCurrentFrame();
  return h(AbsoluteFill,{style:{backgroundColor:'#070e26'}},
    h(Img,{src:staticFile(pngName(frame,dir)),
      style:{display:'block',width:1080,height:1920,imageRendering:'pixelated'}}));
}
const Root=()=>h(Composition,{id:'PixelPlates',component:Plate,width:1080,height:1920,
  fps:30,durationInFrames:1350,defaultProps:{dir:'frog'}});
registerRoot(Root);

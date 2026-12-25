// Pixel coordinates at 360 x 640. Every frame is a pure function of the inputs.
const hash = n => {
  let x = (n+0x9e3779b9)|0;
  x = Math.imul(x ^ (x >>> 16),0x21f0aaad);
  x = Math.imul(x ^ (x >>> 15),0x735a2d97);
  return ((x ^ (x >>> 15)) >>> 0) / 4294967296;
};
export function sparkPoints({frame, fps=30, start=0, x=180, y=320, seed=101, count=22}) {
  const points=[];
  for (let i=0;i<count;i++) {
    const k=seed+7*i, age=(frame-start-Math.floor(hash(k)*3))/fps;
    const life=.15+.32*hash(k+1);
    if (age<0 || age>=life) continue;
    const angle=-Math.PI*(.07+.86*hash(k+2)), speed=45+155*hash(k+3);
    const vx=Math.cos(angle)*speed, vy=Math.sin(angle)*speed;
    const pos = t => [Math.round(x+vx*t),Math.round(y+vy*t+160*t*t)];
    const u=age/life;
    points.push({head:pos(age),tail:pos(Math.max(0,age-.02)),
      color:u<.23?'#fff8c4':u<.62?'#ffbd36':'#f06435',opacity:1-u*u});
  }
  return points;
}
export function drawSparks(ctx,options) {
  ctx.save();
  for(const p of sparkPoints(options)) {
    const [x,y]=p.head,[x0,y0]=p.tail;
    ctx.globalAlpha=p.opacity;
    ctx.fillStyle=p.color;
    const n=Math.max(1,Math.abs(x-x0),Math.abs(y-y0));
    for(let j=0;j<=n;j++) ctx.fillRect(Math.round(x0+(x-x0)*j/n),Math.round(y0+(y-y0)*j/n),1,1);
    ctx.fillRect(x,y,2,2);
  }
  ctx.restore();
}
// Example informational HUD. Pass an actual normalized quantity in production.
export function drawMeter(ctx,value,label='TEST') {
  ctx.save();
  ctx.fillStyle='#0a1326'; ctx.fillRect(28,86,175,22);
  ctx.fillStyle='#fff1c9'; ctx.font='bold 11px monospace';
  ctx.fillText(label,33,101,60);
  const lit=Math.round(12*Math.max(0,Math.min(1,value)));
  for(let i=0;i<12;i++){
    ctx.fillStyle=i<lit?'#72e1bb':'#364367';ctx.fillRect(99+i*8,93,6,9);
  }
  ctx.restore();
}
export function pngName(frame,dir='frog') {
  if(!Number.isInteger(frame)||frame<0) throw new RangeError('Bad frame');
  return dir+'/frame_'+String(frame+1).padStart(4,'0')+'.png';
}

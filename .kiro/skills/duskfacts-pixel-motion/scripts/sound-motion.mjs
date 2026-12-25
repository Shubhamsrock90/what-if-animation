// Output frames are zero based. The rate applies to action time only.
// Integrate analytically, so frames can be evaluated in any order.
export function actionFrame(f, s) {
  const {start:a,end:b,ramp:r,rate:q}=s, n=b-a, x=f-a;
  if (!(r>0 && n>=2*r && q>0 && q<=1)) throw Error('Invalid speed envelope');
  if(x<=0) return f;
  // Integral of smoothstep over a ramp.
  const area=t=> r*(Math.pow(t/r,3)-0.5*Math.pow(t/r,4));
  const hold=x<r?area(x):x<=n-r?x-r/2:x<n?n-r-area(n-x):n-r;
  return f-(1-q)*hold;
}
// Map a specific motion's start, hit and end poses to [0, .5, 1].
// The hit should be a natural rest or reversal, e.g. deepest eye dip.
export function contactPhase(f, s){
  const ease=t=>t*t*(3-2*t);
  const v=t=>actionFrame(t,s);
  const k=s.hit;
  if (!(s.start<k && k<s.end)) throw Error('Contact must lie inside the ramp window');
  if(f<=s.start)return 0;
  if(f>=s.end)return 1;
  return f<=k?.5*ease((v(f)-v(s.start))/(v(k)-v(s.start))):
    .5+.5*ease((v(f)-v(k))/(v(s.end)-v(k)));
}

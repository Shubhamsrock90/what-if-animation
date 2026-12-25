// No package dependencies. Render a modeled scene at low resolution first.
// Apply captions to the output after blitting the scene.
export function ease01(t) {
  const x = Math.min(1, Math.max(0, t));
  return x*x*x*(x*(x*6-15)+10);
}
export function interval(t,a,b) {
  if (!(b > a)) throw new RangeError("Expected increasing cue times");
  return ease01((t-a)/(b-a));
}
export function frogTestPose(frame, fps=30) {
  const t = frame / fps;
  const dip = interval(t,0.8,1.12) * (1-interval(t,1.33,1.62));
  return {
    eyeScreenLeft: dip, eyeScreenRight: 0,
    lidScreenLeft: interval(t,.76,1.03)*(1-interval(t,1.4,1.68)),
    preyDrawnIn: interval(t,.4,.72),
    throat: interval(t,1.05,1.45)*(1-interval(t,1.45,2.08))
  };
}
export function blitScene(sceneCanvas, outputContext) {
  const {width:w, height:h} = outputContext.canvas;
  const scale = w / sceneCanvas.width;
  if (!Number.isInteger(scale) || scale < 1 || sceneCanvas.height*scale !== h)
    throw new RangeError("Choose matching aspect ratios and an integer scale");
  outputContext.save();
  try {
    outputContext.setTransform(1,0,0,1,0,0);
    outputContext.imageSmoothingEnabled = false;
    outputContext.drawImage(sceneCanvas,0,0,w,h);
  } finally { outputContext.restore(); }
}

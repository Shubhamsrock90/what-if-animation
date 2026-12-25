# Kiro rendering guide for Muse

**Goal** · A 45-second, 1080 × 1920 science short at 30 fps. Render 1,350 unique time samples. Start at 360 × 640 for a medium pixel size. One art pixel becomes a 3 × 3 square in the final video. Keep the spoken words separate and sharp.

## 1. Choose the route

| Condition | Muse VM | Kiro sandbox |
|---|---|---|
| Existing model or a simple mechanism, WebGL works | Supply art direction and narration | Build or load meshes, animate, shade, composite and render in Remotion with Three.js |
| Realistic animal with complex deformations, WebGL works | Model, paint, rig and bake a GLB in Blender | Load GLB, pose or seek it by frame, light, cut away, enlarge and add captions |
| No WebGL, slow software rendering or complex Blender-only materials | Render the complete 3D scene including its cutaway to numbered PNGs | Use Remotion Img, narration and captions. No WebGL needed for this route |

**For the frog** use the second route if no suitable rig exists. For the highest fidelity to Blender shading, use the third. A reference PNG cannot supply the back of the head, the separate tongue, hidden tissue or eye rig. A correct motion test requires those parts. The synthetic shell in PixelProbe tests rendering only.

## 2. Install only what the repo needs

Examples use npm and a POSIX shell from the repo root. Preserve the existing lockfile and use the project's package manager if different. Put the supplied skill in `.kiro/skills/duskfacts-pixel-motion/` and the episode folder at `frog-episode/` in the repository. Keep the production renderer and entry intact. From the extracted kit directory, set REPO to the absolute path of the project first. For an existing installation, compare the folders and merge the changed files.

```sh
# Fresh setup only. REPO must point at the Remotion project.
: "${REPO:?Set REPO to the project root}"
test -f "$REPO/package.json" || exit 1
mkdir -p "$REPO/.kiro/skills"
test ! -e "$REPO/.kiro/skills/duskfacts-pixel-motion" || exit 1
test ! -e "$REPO/frog-episode" || exit 1
cp -R duskfacts-pixel-motion "$REPO/.kiro/skills/"
cp -R frog-episode "$REPO/"
cd "$REPO"
node --version
npm ls --depth=0 remotion @remotion/cli react react-dom three
npx remotion versions
```

Use the repo's existing dependencies. If the lockfile is present and project dependencies have never been installed, run its normal install first, e.g. `npm ci` in a fresh npm checkout. If only the CLI is missing, install `@remotion/cli` at the exact installed Remotion version before running npx, using the exact version printed by `npm ls remotion --depth=0` in place of X.Y.Z in `npm install -D -E @remotion/cli@X.Y.Z`. Never mix Remotion versions or use a forced peer-dependency override.

| Item | Action |
|---|---|
| duskfacts-pixel-motion | Supplied custom skill. It is an instruction folder with helper code, not an npm dependency. |
| remotion-best-practices | Recommended official skill. Run `npx remotion skills add` on supported CLI versions. On older versions use `npx skills add remotion-dev/skills`. Choose the project scope. If Kiro cannot discover it under .agents/skills, use Kiro's Import a skill from a folder on the directory containing its SKILL.md. |
| remotion, @remotion/cli, react, react-dom, three | Baseline for the direct renderer. Already-installed working versions are preferred. No additional runtime packages for the supplied probe. |
| @remotion/three and @react-three/fiber | Optional. Only use the pair if the project uses React Three Fiber or you want declarative ThreeCanvas. The direct renderer does not import them. |
| @types/three | TypeScript only. Match the installed Three.js revision when the project needs declarations. |
| @remotion/captions | Optional for parseSrt(). The supplied timeline JSON can drive captions directly. This package does not perform voice alignment. |
| HUD, sparks, cutaway, glow and pixel finish | Canvas 2D, Three.js materials, geometry, clipping and a nearest-neighbor pass. No dedicated HUD, physics, particle, CSG or pixelation library required. |

For a custom Kiro agent, merge these entries into its existing resources only if the skills are not already covered. Match the actual location of the installed official skill.

```json
{
  "resources": [
    "skill://.kiro/skills/duskfacts-pixel-motion/SKILL.md",
    "skill://.agents/skills/remotion-best-practices/SKILL.md"
  ]
}
```

**Optional installs only** · first check `npm ls react react-dom three @react-three/fiber @remotion/three`. Git changes should be limited to intentional package and lockfile updates. Use the direct renderer if the optional stack conflicts with the repo.

```sh
# React Three Fiber only. Run ONE matching command if missing.
# React 19
npm install -E @react-three/fiber@9
# React 18 alternative
# npm install -E @react-three/fiber@8
npx remotion add @remotion/three
# Optional TypeScript declarations if three uses the normal 0.REVISION.patch version
REV=$(node -p "require('three').REVISION")
npm install -D -E "@types/three@0.$REV"
# Optional SRT support
npx remotion add @remotion/captions
npx remotion versions
```

With Fiber, use ThreeCanvas from @remotion/three, width 360, height 640, dpr 1, antialias false. Enlarge with nearest sampling or a pixelated wrapper and verify the drawing buffer size at export. Let useCurrentFrame() drive poses. Do not mount another loop or combine a direct WebGL renderer with ThreeCanvas on the same canvas.

## 3. Kiro preflight and three-second proof

Run these commands from the project root. Copy the standalone probes to a new folder so they resolve package imports in the repo. If that folder exists, check for local edits before refreshing it. The example commands below assume the supplied original filenames.

```sh
KIT=.kiro/skills/duskfacts-pixel-motion
SRC=src/duskfacts-test
mkdir -p "$SRC" out
cp -n "$KIT"/scripts/*.mjs "$KIT"/scripts/*-entry.js "$SRC"/
node "$SRC/test.mjs"
npx remotion gpu --gl=swangle
npx remotion render "$SRC/probe-entry.js" PixelProbe out/probe.mp4 \
  --frames=0-89 --gl=swangle --concurrency=1 --image-format=png --codec=h264 --crf=16
```

Expect a green shell opening over a moving amber and blue core and closing again. The camera stays fixed. The three-second clip is silent. A failure to start Chrome is a browser provisioning issue. Use the repo's working Chrome setup or have Muse run the repo on the VM. If Chrome works but WebGL fails, check `npx remotion gpu` with the default backend. On GPU-equipped Linux hosts test `--gl=angle-egl` if supported. If the scene stays black or software rendering is impractical, go to section 6. Leave WebGL flags off the PNG route. A sandbox with no usable browser cannot run the Remotion final render itself.

Test the optional overlays only on the technical probe.

```sh
printf '%s\n' '{"hud":true,"sparks":true}' > out/effects.json
npx remotion render src/duskfacts-test/probe-entry.js PixelProbe out/probe-fx.mp4 \
  --props=out/effects.json --gl=swangle --concurrency=1 --image-format=png
```

The meter follows the cut. Sparks start at frame 45. Compare frames 0, 48 and 89. Check that the shell reveals the core without hiding it, the sparks settle, and repeat renders show the same particles. Keep this test entry independent of the production root.

## 4. Build the production scene

1. Create a DuskFrog composition in the real project root using 1080 × 1920, fps 30 and durationInFrames 1350. Reuse the repo's audio and word-caption layers. Start with the camera, lighting and a real modeled subject. Treat the supplied reference as art direction.
2. For direct Three.js, adapt buildProbe() in scripts/probe-entry.js. Create WebGLRenderer once per mount, set pixel ratio 1, disable antialiasing and use a 360 × 640 drawing buffer. Draw in useLayoutEffect on each frame, copy to the low-res canvas, draw optional effects, then call blitScene(). Release resources on unmount. Configure the production camera for a 9:16 aspect. Do not resize the drawing buffer to the display device ratio.
3. Use the project frame as the clock. Compute t = frame / fps. In a Remotion Sequence the frame is local, so pass the parent frame for global cues. Use interval() for eased timing, never a wall clock. Seed all texture and particle variation. Avoid rounding world-space transforms. Round only at the final pixel grid. Test 540 × 960 at 2× if antennae disappear, or 270 × 480 at 4× for a chunkier look. Pick one grid for the whole episode.
4. Follow references/rendering.md for palette and lighting. Use hand-painted color maps with nearest sampling for intentionally pixelated texels. Use a stable toon ramp, selective highlights and object-fixed dithering. Avoid full-frame random noise. If textures shimmer in the distance, simplify tiny patterns or use mipmaps there. Match dusk lighting on the mouth interior and exterior.
5. Animate frame 0 through 89 with frogTestPose(). Drive the viewer-left eye and its lid separately. At 30 fps frame 36 shows full retraction. Keep the other eye up. A separate throat control follows. Bind these values to the actual rig range. Do not drive a joint both by a baked clip and a second procedural animation.
6. For a sectional view, separate the outer skin, eye, retractor muscle, palate, tongue, cricket and throat. In a left-facing profile the eye moves down and toward screen right. Keep a continuous palate surface between the eye and prey. Use the same moving geometry across the exterior and cutaway. Avoid transparency sorting artifacts. Keep the tongue as the main transporter.

**Cutaway technique** · assign the clipping plane once to the exterior material only. A local plane becomes a world plane each frame. The negative side disappears. Build an inner lining or a modeled section edge where thickness must show. Clipping alone leaves an open edge. Use a separate cross-section mesh for a fully closed anatomical illustration.

```js
// One material in this example. Clone every exterior material when using an array.
renderer.localClippingEnabled = true;
const cut = new THREE.Plane();
skin.material = skin.material.clone();
skin.material.clippingPlanes = [cut];
skin.material.side = THREE.DoubleSide;
// Each frame, with the camera on the local +Z side and bounds in head coordinates
head.updateWorldMatrix(true, false);
const open = interval(frame, 375, 415);
cut.normal.set(0, 0, -1);
cut.constant = frontZ + (sectionZ - frontZ) * open;
cut.applyMatrix4(head.matrixWorld);
```

**Optional HUD** · use drawMeter() for a true normalized quantity, or render React/SVG after the enlargement for crisp technical labels. Align any leader points to the camera using worldPosition.clone().project(camera). Map normalized device coordinates to the art grid with x = (ndc.x + 1) × 180, y = (1 − ndc.y) × 320. Hide points outside the frustum. Keep annotations out of the caption band.

**Optional sparks** · use drawSparks() for short, repeatable contact bursts. Pass the contact position at the emission frame, a fixed seed and an integer start frame. Freeze the origin for that burst so already-emitted sparks do not follow the emitter. For depth occlusion or a moving camera, use camera-facing quads or an InstancedMesh of small planes at world-space positions with depth testing. Keep the same ballistic timing. Use an amber core and a few lighter centers. Use ripples and fireflies for the frog.

## 5. Muse VM to Kiro with an editable GLB

1. Muse builds or obtains an authorized frog model. Work at 30 fps. Use a consistent neutral front view. Separate the outside skin from internal geometry and name parts by role. Suggested controls are EyeScreenLeft, EyeScreenRight, LidL, LidR, PalateDip, TongueBack and ThroatPulse. Document each control's axis, range and rest pose. Use the names for the first frontal camera position.
2. Animate bones or shape keys. Bake constraints and drivers to supported channels. Bake procedural colors into texture maps and check the material after export. Blender-specific shaders, clipping setups, simulations and compositor effects may require the PNG route.
3. Export glTF 2.0 as a self-contained GLB with needed objects, skinning, morph targets, textures and animation. For the first test leave Draco, Meshopt and KTX2 compression off. Export a single synchronized action or supply a clip-name manifest. Verify neutral pose and motion by loading the export in a fresh scene. Send frog.glb and the manifest to Kiro. Put the file under public/models/frog.glb.
4. Kiro imports GLTFLoader from Three.js. With modern Three.js the loader ships inside the package. Load only once per scene instance. Use delayRender before asynchronous work, continueRender only after the first fully drawn frame, and cancelRender on a real error. Dispose resources and release any pending handle when unmounting. For example, use this loader inside the scene setup and render callback.

```js
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {staticFile} from 'remotion';

async function loadFrog(scene, clipName) {
  const asset = await new GLTFLoader().loadAsync(staticFile('models/frog.glb'));
  scene.add(asset.scene);
  const clip = THREE.AnimationClip.findByName(asset.animations, clipName);
  if (!clip) throw Error('Missing GLB clip: ' + clipName);
  const mixer = new THREE.AnimationMixer(asset.scene);
  const action = mixer.clipAction(clip);
  action.setLoop(THREE.LoopOnce, 1);
  action.clampWhenFinished = true;
  return (localFrame, fps) => {
    // Reset first so seeking backward after the final pose also works.
    action.reset().play();
    mixer.setTime(Math.min(clip.duration, Math.max(0, localFrame / fps)));
  };
}
```

For an unanimated GLB, omit the mixer, find the nodes or morphTargetDictionary entries once and set their absolute poses each frame. Verify the exported clip has its first key at time zero. Scrub 0 → 36 → 89 → 36. Both renders of 36 must agree. If materials or skinning break on export, preserve the Blender result via section 6.

## 6. Muse VM to Kiro with pre-rendered PNGs

Muse prepares a complete camera-ready scene with a world background, its lighting and scene animation already timed at 30 fps. Set Blender frame 1 to the opening and frame 1350 to the last image. The helper sets size, fps and output format. It does not retime an existing 24 fps animation. Use a new directory per render so old frames cannot mask missing outputs. Use a short test first.

```sh
# On the Muse VM, with the extracted kit and frog.blend in the current directory
SETTINGS="$PWD/duskfacts-pixel-motion/scripts/render-settings.py"
OUT="$PWD/render-frog-v1"
mkdir -p "$OUT"
blender -b frog.blend --python-exit-code 1 -P "$SETTINGS" \
  -o "$OUT/frame_####" -s 1 -e 90 -a
# Render this second test for the palate and retractor muscle
blender -b frog.blend --python-exit-code 1 -P "$SETTINGS" \
  -o "$OUT/frame_####" -s 376 -e 540 -a
# After the look is correct, render the final frame range to a fresh directory
OUT="$PWD/render-frog-final"
mkdir -p "$OUT"
blender -b frog.blend --python-exit-code 1 -P "$SETTINGS" \
  -o "$OUT/frame_####" -s 1 -e 1350 -a
```

The settings script preserves the saved render engine. If EEVEE cannot start on a headless host, test a copy configured for Cycles CPU with a low sample count and denoising where available. Check highlights and texture stability before committing to that engine. Avoid changing an approved shading setup silently.

Transfer the contents of the final output directory through the project's approved file share to Kiro's public/frog/. The first PNG must be public/frog/frame_0001.png. Keep music, speech and subtitles out of the PNGs. If the repo cannot accommodate 1,350 images, run the same Remotion checkout and plates job on the Muse VM.

```sh
# Kiro repo root, after copying the sample or full set
node src/duskfacts-test/verify-frames.mjs public/frog 1 90
npx remotion render src/duskfacts-test/plates-entry.js PixelPlates out/plates-test.mp4 \
  --frames=0-89 --concurrency=1 --image-format=png --codec=h264 --crf=16
# Run once the full sequence has arrived
node src/duskfacts-test/verify-frames.mjs public/frog 1 1350
```

The verifier checks file names, PNG signature, dimensions and end marker. The render verifies decoding. The plates entry is intentionally silent. Copy only its Plate component and imports into the real project, leaving registerRoot in the project's original entry. Place Plate at composition frame zero. It uses staticFile and Img with imageRendering set to pixelated, and maps Remotion frame f to Blender file f + 1. Keep the final render at scale 1.

## 6A. Sound handoff

Follow [sound-design.md](sound-design.md) before the final render. Keep the speed ramp inside the animation clock. Use the production effects plus the recorded voice to create one premixed track. Where section 7 refers to the narration component, supply this master in place of the dry recording and disable any extra effect track. If the voice is missing, the effects track alone is a working preview.

## 7. Captions, audio and final output

Bring frog-episode/timeline.json into the source tree if importing it. Each shot and word uses a start frame and an exclusive end. Keep word timing relative to the entire composition. In the top-level component:

```js
const frame = useCurrentFrame();
const shot = timeline.shots.find(s =>
  s.start_frame <= frame && frame < s.end_frame_exclusive);
const activeWord = shot?.words.find(w =>
  w.start_frame <= frame && frame < w.end_frame_exclusive)?.word ?? '';
```

Use the existing narration component with the recorded voice. Replace guide timings with the recording's word timestamps before the final render. Keep the first question on frame zero, one readable word at a time around y = 1420 in the 1080 × 1920 composition, with dark outline and brief gold emphasis. Shift captions if they cover anatomy. Use the same locally loaded font across machines. Keep the word track independent of the art grid.

Register DuskFrog in the actual root. Substitute its entry path for src/index.ts below. Select the same GL option that passed the test. The PNG route needs no GL option. These commands assume the production scene and audio have been implemented.

```sh
ENTRY=src/index.ts
GL=--gl=swangle
# For PNG plates use GL='' instead
npx remotion compositions "$ENTRY" $GL
npx remotion render "$ENTRY" DuskFrog out/wink.mp4 --frames=0-89 $GL --concurrency=1 --image-format=png
npx remotion render "$ENTRY" DuskFrog out/section.mp4 --frames=375-539 $GL --concurrency=1 --image-format=png
npx remotion render "$ENTRY" DuskFrog out/duskfacts-frog.mp4 $GL \
  --codec=h264 --pixel-format=yuv420p --image-format=png --crf=16 --concurrency=1
# On any host with ffprobe
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration \
  -of json out/duskfacts-frog.mp4
```

Inspect the final output for 1080 × 1920, 30 fps, 1,350 video frames, 45 seconds and audible voice. Start with one concurrent renderer. Increase only after checking memory, temperature and sample speed. Test on a phone for pixel shimmer, clipping, subtitle position, plate indexing, intelligibility, and the replay question. Report which route ran, actual versions, preview path, elapsed time and any missing assets to Muse.

## Verified scope of this package

The JavaScript helpers passed local timing, repeatable particle and frame mapping checks. Native Canvas 2D testing confirmed every 3 × 3 output group matched its source pixel. The Blender configuration rendered two test frames from a default scene on Blender 4.3.2 and the supplied checker validated both. The two Remotion entry files passed syntax checks. They still require an end-to-end test in the target project. No finished frog model, rendered film, recorded voice or external package binaries are included.

## Technical references

- [Kiro agent skills](https://kiro.dev/docs/skills/) and [custom agent resources](https://kiro.dev/docs/custom-agents/configuration-reference/)
- [Remotion skills](https://www.remotion.dev/docs/agents/skills), [version alignment](https://www.remotion.dev/docs/cli/add), [ThreeCanvas](https://www.remotion.dev/docs/three-canvas), [GL backends](https://www.remotion.dev/docs/gl-options), [render flags](https://www.remotion.dev/docs/cli/render), [Img](https://www.remotion.dev/docs/img) and [captions](https://www.remotion.dev/docs/captions/api)
- [Fiber installation and React pairing](https://r3f.docs.pmnd.rs/getting-started/installation)
- [Three.js renderer](https://threejs.org/docs/pages/WebGLRenderer.html), [clipping planes](https://threejs.org/docs/pages/Material.html), [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) and [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html)
- [Blender glTF export](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) and [command line](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html)

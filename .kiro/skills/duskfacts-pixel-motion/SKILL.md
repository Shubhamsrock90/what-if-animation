---
name: duskfacts-pixel-motion
description: Create or revise vertical science shorts for @theduskfacts. Use for lifelike pixel-art animation, smooth animal or machine motion, anatomical cutaways, dusk lighting, spoken hooks and synchronized word captions in Muse and Kiro video projects.
---

# DuskFacts pixel motion

Use this for every shot, including the hook, transitions, interior views and ending. Read the supplied episode brief and inspect assets/frog-dusk.png. This original concept image establishes the finish. For another subject, carry over the surface detail, lighting and motion principles. The frog belongs only in the frog episode.

## Kiro and Muse

For this Remotion workspace, read references/kiro-render.md before changing packages or rendering. Kiro owns the Remotion composition, camera, grading, effects and timing. Muse owns any Blender work on its VM. Default to the installed Three.js and the supplied scripts. The HUD and spark examples are opt-in for relevant mechanical episodes. Keep them disabled for the frog.

## Plan

- Follow the supplied script and scientific caveats. For new drafts, keep one question at time zero, one clearly visible mechanism, a revealing detail and a closing comment question. Aim for 110–130 English words over 45 seconds. Preserve the requested language.
- Write each shot as physical action plus camera position, visible consequence and handoff to the next shot. Match consequential motion to the words describing it. Let the viewer see an action before explaining it.
- Check the current project first. Prefer an existing capable renderer. For a new build, use Blender or Three.js for modeled depth and rigged movement. A layered sprite approach works for small effects and backgrounds. In a Remotion project, use the composition frame as the clock and keep subtitles on a separate layer.

## Sound in every episode

Read references/sound-design.md. Pair the narration with a timecoded sound plan for every shot, a small number of eased slow-motion reveals and an intentional loop. Design original effects from local synthesis. Leave space under speech, especially before the answer. Never reuse audio from a reference reel. Use scripts/check-sound.mjs, scripts/synth-sfx.mjs and scripts/sound-motion.mjs. After voice lock, run scripts/mix-voice.mjs or use equivalent ducking and meter the final output. For future topics, author fresh cues and keep the same standard of tactile sound and speech clarity.

## Render

1. Read references/rendering.md. Build a reusable subject with independent moving parts and stable materials. Animate the mechanism in space. Give the subject enough screen area to reveal the motion at phone size.
2. Match the reference's crisp pixel clusters, realistic proportions, warm key light, blue-violet edges, dark silhouettes and small bright highlights. Keep the entire environment in the same pixel treatment. Use a single coherent scene across viewpoint changes.
3. Work at 30 distinct animation samples per second. Render to a 360 × 640 grid initially. Enlarge exactly 3 times with nearest-neighbor sampling. Keep transforms continuous. Use scripts/pixel-motion.mjs for timing and browser canvas output when appropriate. Equivalent renderers are fine.
4. Keep only narration captions by default. No speed meters, game interfaces, progress bars, chapter cards, signs, labels, rings, arrows or logo overlays. No generic intro. Never use an animated crop or a mesh distortion of the reference still as the performance.
5. Produce a short motion test, review the boundaries of foreground objects and internal anatomy, then render the episode. Keep high-detail close-ups free of shimmer and follow through on impacts, breathing and settling motions.
6. Align captions to the final voice recording. Treat guide timings as estimates. Watch the result both with and without audio, then check the last-to-first frame transition. Return requested files and disclose any missing footage or unverified claims.

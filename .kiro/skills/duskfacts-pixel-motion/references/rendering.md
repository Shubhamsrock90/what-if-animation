# Smooth movement and crisp pixel art

These values are suggested production settings. Adapt to the existing project.

## Make volume legible

Stage a warm light above and to one side and a cool blue rim behind the subject. Use dark indigo contact shadows under the body, amber glints on wet surfaces and a restrained violet marsh at dusk. Suggested anchors are #070E26, #33215C, #7563BD, #3A85DD, #9CCF36, #FFBF32 and #FFF1C9. Keep texture marks fixed to the surface with UVs or local coordinates. Start with 5–8 light levels per material and additional tones for eyes and specular highlights. Use restrained ordered dithering in shadow transitions. Avoid fresh random noise per frame.

Build the foreground, hero, midground and distance at distinct depths. Follow a moving part with the camera only when it helps explain the action. Reeds can move a few pixels while the horizon stays nearly fixed. Water rings widen after contact. Keep stationary feet anchored. Avoid idle camera shake, uniform bobbing or perpetual zoom.

## Preserve smoothness

Use frame / fps as the time source, including for secondary motion. At 30 fps the frame range is 0 through 1349. Ease joint motion in world space. Let the rasterizer decide which pixels are covered. A fixed pixel grid keeps the camera move smooth while maintaining crisp edges. Avoid interpolation between unrelated still frames. Keep motion blur off the main contours. Test a 540 × 960 grid enlarged 2× if thin parts vanish during fast movement.

For Three.js, use a dedicated scene canvas at pixel ratio 1 and size 360 × 640 with antialiasing disabled. Keep output colors in sRGB. Use nearest filtering on painted pixel textures. Draw that canvas into the full-size output immediately after rendering, before adding captions. For Blender, render a PNG sequence at the chosen internal resolution, then enlarge before compositing type. For the 360 × 640 sequence an example silent intermediate is

    ffmpeg -framerate 30 -i frame_%04d.png -vf scale=1080:1920:flags=neighbor -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p scene.mp4

## Finish

Place one legible bold word at a time, usually centered around 74% of frame height. Use ivory with a dark edge, gold for an occasional meaningful word, and a small entrance movement. Move the caption band between shots if it would cover the mechanism. Keep away from platform buttons. Do not add duplicate subtitles during export. Review a phone-size encode for clipping, strobing, compression and alignment.

## Frog rig

Use a single consistent head, independent eyeballs, lids, throat, palate surface, tongue and cricket. Connect downward and rearward eye travel to the bulge in the flexible roof of the mouth. Maintain tissue between the eye and prey. In profile the frog faces left and the throat is to the right. Animate the tongue carrying the cricket backward. Keep the eye from striking or piercing the cricket. For an isolated movement test, use frogTestPose in the helper. Its normalized values are artistic timing controls, not biological measurements.

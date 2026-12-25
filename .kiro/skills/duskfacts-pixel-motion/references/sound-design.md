# Sound direction for every Dusk Facts pixel short

**Aim for a small, believable sound at the exact instant something changes.** Start the spoken question immediately. Let an early tactile detail pull the viewer closer. Use one continuous environment, a few distinct materials and space between gestures. Lower the environment on entering an interior and bring it back on exit. Save the softest passage for the surprising fact or the beat before the answer. Close with a sound that can lead back to the opening.

## What Muse should request

- For every episode, Bolt drafts the shot action, voice, caption emphasis, sound source, effect start frame, tail, pitch, pan and slow-motion contact. Muse times these against the recorded voice and locks the final cue sheet with Kiro.
- Kiro generates original local sound effects using the supplied Node script. No music by default. Do not extract, record, imitate an identifiable audio signature from, or import the reference reel. No stock libraries, game effects, social-app tracks, unofficial samples or network calls. The request for “pixel” refers to the picture. Keep the audio smooth, without bit crushing or a beep for each word.
- Review the first three seconds, the main slow reveal and the end-to-start join before full export. Keep sound motivated by a change of material, motion, scale or viewpoint. Most effects in these animations are illustrative Foley. Do not present an invented sound as a measured animal vocalization.
- Return the cue sheet, synthesis code version, provenance, separate stems, master and preview. Flag any unverified source or unresolved mix issue. No release or publication is part of this job.

## Sound vocabulary

| Subject | Suggested combination | Avoid |
|---|---|---|
| Frog or other soft animal | Tapered pop, soft membrane press, small water rings, distant insects | Wet chewing, a hard impact on the eye, constant gulping |
| Machine | A short ramping motor layer, precise detent taps, brief friction at contact | Unrelated mechanical rattles over the explanation |
| A physical spark | One filtered noise burst tied to contact, short fading tail | A loud crack for every visible particle |
| Section or macro view | A quiet air sweep with a darker bed, then a single close contact | A trailer boom or a dramatic effect at every cut |
| Comment and loop | One light touch per choice or a single centered release, quiet pickup into frame zero | A hard end sting, a sonic clue that gives away the answer |

Use 1–3 brief speed changes when motion is too fast to understand. Start at 0.35–0.60× with 5–8 frames of eased entry and exit at 30 fps. Stretch the corresponding sound by changing its duration and synth pitch. Leave voice, word captions and the master clock at normal speed. Keep the action legible without a speed label. Use a fresh sound plan for every topic.

## Install and reproduce the frog track

Run from the Kiro repo root after the main setup. The synthesis and timing scripts use only Node built-ins. Use Node 18+ with the repo's normal Node version. For automatic ducking and final measurement, make the FFmpeg and ffprobe commands available on Kiro or run just the mix on the Muse VM. The base project can play a finished WAV with its existing audio layer.

```sh
KIT=.kiro/skills/duskfacts-pixel-motion/scripts
EP=frog-episode
node "$KIT/check-sound.mjs" "$EP/sound.json" "$EP/timeline.json"
node "$KIT/synth-sfx.mjs" "$EP/sound.json" out/frog-audio
```

The three production WAVs are also supplied in frog-episode/audio. **Use sfx.wav alone or use both separate stems.** Playing all three doubles the same effects. The external listening preview is boosted by 14 dB. Never substitute that MP3 for the production track. All stems start at frame zero. Each contains 2,160,000 samples per channel at 48 kHz, 16-bit stereo, exactly 45 seconds.

### Edit an effect

Edit the episode's sound.json, use a fresh output folder and rebuild. Every event has a stable id, shot, frame, frames, kind, db, pan, pitch and action. Frame is the first audible gesture, frames is the dry duration, and a short reflection may extend up to 91 ms further. db is a dry peak setting before stereo positioning and reflections. Pan runs from −1 to +1. Pitch is a frequency multiplier, where 1 is the normal preset. A fixed seed makes re-renders reproducible. Use one cue id per gesture. The generator has no audio input.

Use these preset names exactly. chirp, tap, drop, ripples, pop, gulp, press, pulse, pluck, hush, brush, pull, slide, motor and spark. For future projects copy the episode schema, replace the events, choose bed as pond, air or none, and adjust interior, quiet and slow windows. Set interior to null to remove it. Use an empty list for unused windows. With loop true a tail can cross into frame zero. Check the join on headphones. For a mechanical cut, for example, a short contact burst could use the following event. Replace shot and frame for the actual contact.

```json
{"id":"contact-a","shot":2,"frame":144,"frames":5,"kind":"spark","db":-26,"pan":0.15,"pitch":0.90,"action":"Friction at first contact"}
```

## Keep the slow action and audio synchronized

Use sound.json as the shared clock. Frames are zero-based and right endpoints are exclusive. Do not slow the entire composition. For the supplied procedural dip, the contact phase begins at zero and reaches 0.5 at the hit frame. The code below reaches maximum displacement exactly on that frame and returns to rest by the end.

```js
import {contactPhase} from './sound-motion.mjs';
// frame is the global useCurrentFrame() value. plan is sound.json.
const ramp = plan.slow.find(s => frame >= s.start && frame < s.end);
const displacement = ramp ? Math.sin(Math.PI * contactPhase(frame, ramp)) : 0;
```

For a continuous baked clip use actionFrame(frame, ramp) instead. Compute source time as (actionFrame(frame, ramp) − actionFrame(ramp.hit, ramp)) / fps + clipContactSeconds. That anchors the known contact in the source clip to the intended presentation frame. Evaluate the same mapping throughout that shot and reset it at the next cut. The rate specifies the middle speed of the action clock. Procedural easing adds its own acceleration. Do not apply both methods to one movement. Give the source clip sufficient handles on both sides of contact. For Blender plates, bake the ramp on the VM before rendering, adding one to the Remotion frame numbers. Play the resulting PNGs at 1×. Avoid repeated frames or interpolating a flattened still.

## Mix under the voice

Starting targets for this series, adjustable by ear. LUFS-I describes average perceived loudness over the file. Peak dBFS values apply to short effects. Do not equate them with LUFS. Check the actual delivery encode for true peaks.

| Element | Starting point |
|---|---|
| Voice | Clean centered recording. Normalize to −16 LUFS-I with a −3 dBTP ceiling before summing. |
| Pond bed | −44 dBFS stereo RMS before dips. Thinner and quieter inside the mouth. |
| Gestures | Dry cue peaks from −32 to −19 dBFS for this episode. Use lower values for bright or busy sounds. |
| Combined production SFX | Supplied WAV measures about −37.7 LUFS-I and −18.7 dBTP. Mixer starts with +4 dB, then ducks under speech. Aim roughly 16–22 LU below voice averaged over this sparse episode. |
| Speech ducking | 12 ms attack, 230 ms release, ratio 2.2:1, threshold 0.055 linear, 73% wet. Aim for a few dB of reduction on voiced passages. |
| Master | Target −15 LUFS-I, within about 1 LU. Use −1.5 dBTP before encoding and check the exported AAC stays below −1 dBTP. |

Record or supply the authorized narration on the master timeline. Place it at out/voice.wav, with no effects or music. Align the words, picture and event frames to the actual performance. The mixer pads a shorter recording at the end and rejects a recording longer than the effects track. Never truncate a spoken word.

```sh
KIT=.kiro/skills/duskfacts-pixel-motion/scripts
ffmpeg -version
ffprobe -version
node "$KIT/mix-voice.mjs" out/voice.wav out/frog-audio/sfx.wav out/frog-master.wav 4
mkdir -p public/duskfacts
cp out/frog-master.wav public/duskfacts/frog-master.wav
```

The optional final number is pre-duck effects gain in dB. Try 1 instead of 4 if consonants are masked. Use a new master filename for every pass. For another language version, align its own recording and captions, update the affected cues and mix again.

Place the premixed WAV once at the top of the Remotion composition and mute any separate voice, ambient, music or effects layers. A compatible existing audio component is sufficient. If needed, add the version-matched package with `npx remotion add @remotion/media` and use the following.

```jsx
import {Audio} from '@remotion/media';
import {staticFile} from 'remotion';
// Place this at frame zero, outside shot-local Sequences.
<Audio src={staticFile('duskfacts/frog-master.wav')} volume={1} />
```

When audio is mixed on Muse after picture lock, mux the silent MP4 with the 45-second WAV instead of adding an audio layer in Kiro. Verify the two durations first. Map exactly one audio track.

```sh
ffmpeg -n -i out/picture.mp4 -i out/frog-master.wav -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/final.mp4
ffmpeg -hide_banner -i out/final.mp4 -vn -af ebur128=peak=true -f null -
ffprobe -v error -show_entries stream=codec_name,duration,sample_rate,channels -of json out/final.mp4
```

## Source and usage records

Use original synthesis only for this series. No audio has been imported into this effects track. The local generator writes provenance.json with the synthesis method, empty source-audio list, seed and SHA-256 hashes. Keep it alongside the event plan and script. Kiro does not need to obtain a sample-pack license for this workflow. No assumptions about exclusive rights or platform fingerprint matches follow from a hash. If a future brief proposes external audio, leave it out under the current rule and flag it to Muse. Handle any narration, voice model or music permissions separately. Never label an unverified clip original, royalty-free or CC0.

## Review

Listen once at low phone volume, once in mono and once on headphones. Confirm the opening word is audible, pressure sounds gentle, numbers and the final choice remain clear, the speed changes preserve the voice and the replay joins without a click. Check a contact at reduced playback speed against the indicated frame. Meter the final encoded file. If the voice is unavailable, deliver the effects and timing guide, identify the pending mix and never mark it as voice-approved.

Implementation references · [Remotion Audio](https://www.remotion.dev/docs/media/audio) · [FFmpeg sidechaincompress](https://ffmpeg.org/ffmpeg-filters.html#sidechaincompress) · [FFmpeg loudnorm](https://ffmpeg.org/ffmpeg-filters.html#loudnorm)

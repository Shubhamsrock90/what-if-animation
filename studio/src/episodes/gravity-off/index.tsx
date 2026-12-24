import React from 'react';
import { defineEpisode, Timeline, LookDef, VChip, CAPTION_Y } from '../../engine';
import timeline from './timeline.json';
import words from './words.json';
import {
  S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24,
} from './shots';

// "What if gravity turned off for one minute?" A vertical (1080 x 1920) episode for Reels and Shorts.
// The power's look is a HUD chip at the top of the safe area: GRAVITY OFF with a clock that runs with the story
// (0:01 for the first second, 0:10, then 1:00), and GRAVITY ON, in green, when it comes back.
const fr = (s: number) => Math.round(s * 30);
const keys: [number, number][] = [[fr(2.5), 0], [fr(3.2), 1], [fr(17.6), 1], [fr(19.0), 10], [fr(27.5), 10], [fr(29.4), 60], [fr(40), 60]];
const clockAt = (f: number) => {
  if (f <= keys[0][0]) return 0;
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i];
    const [b, vb] = keys[i + 1];
    if (f <= b) return va + ((vb - va) * (f - a)) / (b - a);
  }
  return keys[keys.length - 1][1];
};
const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

const gOff: LookDef = {
  Overlay: ({ f }) => <VChip label="GRAVITY OFF" value={mmss(clockAt(f))} color="#FF8A3D" blink={Math.floor(f / 8) % 2 ? 1 : 0.4} />,
};
const gOn: LookDef = {
  Overlay: ({ f }) => <VChip label="GRAVITY" value="ON" color="#6BE28F" blink={1} />,
};

export const gravityOff = defineEpisode('GravityOff', {
  timeline: timeline as Timeline,
  shots: { S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24 },
  looks: { gOff, gOn },
  width: 1080,
  height: 1920,
  captions: { words, style: { y: CAPTION_Y, size: 66 } },
});

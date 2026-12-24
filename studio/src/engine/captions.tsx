import React from 'react';
import { FONT } from './fonts';
import { clamp, backOut } from './anim';

// Burned-in captions for short vertical video: the voice's words in groups of up to four, the spoken word picked out in
// orange, on a dark pill. Placed inside the platforms' safe area (see vertical.tsx), never in the top or bottom UI zones.

export type CaptionWord = { w: string; s: number; e: number; p?: string };
export type CaptionStyle = { y?: number; size?: number; maxChars?: number; maxWords?: number; maxWidth?: number; hot?: string };

type Group = { words: CaptionWord[]; a: number; b: number };

/** Split the words into caption groups at sentence ends and commas, or when a group gets long. */
export const captionGroups = (words: CaptionWord[], fps: number, maxChars = 20, maxWords = 4): Group[] => {
  const groups: Group[] = [];
  let cur: CaptionWord[] = [];
  const flush = () => {
    if (cur.length) groups.push({ words: cur, a: Math.round(cur[0].s * fps) - 2, b: 0 });
    cur = [];
  };
  for (const w of words) {
    const chars = [...cur, w].map((x) => x.w).join(' ').length;
    if (cur.length && (cur.length >= maxWords || chars > maxChars)) flush();
    cur.push(w);
    if (/[.?!,:;]/.test(w.p ?? '')) flush();
  }
  flush();
  groups.forEach((g, i) => {
    const next = groups[i + 1];
    const last = g.words[g.words.length - 1];
    g.b = Math.min(next ? next.a : 1e9, Math.round(last.e * fps) + 10);
  });
  return groups;
};

export const Captions: React.FC<{ words: CaptionWord[]; fps: number; f: number; w: number; h: number; style?: CaptionStyle }> = ({ words, fps, f, w, h, style = {} }) => {
  const { y = Math.round(h * 0.7), size = 66, maxChars = 20, maxWords = 4, hot = '#FFB15A' } = style;
  const groups = React.useMemo(() => captionGroups(words, fps, maxChars, maxWords), [words, fps, maxChars, maxWords]);
  const g = groups.find((x) => f >= x.a && f < x.b);
  if (!g) return null;
  const pop = backOut(clamp((f - g.a) / 5));
  const t = f / fps;
  const parts = g.words.map((x) => ({ text: x.w + (/[?!]/.test(x.p ?? '') ? (x.p ?? '').replace(/[^?!]/g, '') : ''), on: t >= x.s - 0.03 && t < x.e + 0.06 }));
  const total = parts.map((p) => p.text).join(' ');
  const wd = Math.min(w - 120, total.length * size * 0.56 + 90);
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      <g transform={`translate(${w / 2} ${y}) scale(${0.9 + 0.1 * pop})`} opacity={clamp((f - g.a + 1) / 3)}>
        <rect x={-wd / 2} y={-size * 0.92} width={wd} height={size * 1.5} rx={size * 0.5} fill="#0B0A18" opacity={0.62} />
        <text textAnchor="middle" y={0} fontFamily={FONT.title} fontWeight={800} fontSize={size} letterSpacing={1} stroke="#0B0A18" strokeWidth={size * 0.12} paintOrder="stroke">
          {parts.map((p, i) => (
            <tspan key={i} fill={p.on ? hot : '#F6EFE3'}>
              {(i ? ' ' : '') + p.text}
            </tspan>
          ))}
        </text>
      </g>
    </svg>
  );
};

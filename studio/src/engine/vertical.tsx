import React from 'react';
import { clamp, backOut, easeOut } from './anim';
import { FONT } from './fonts';
import { C } from './rig';

// Vertical (1080 x 1920, 9:16) building blocks for Reels and Shorts.
//
// Safe area. The platforms cover the top (search, the account strip) and the bottom (caption, sound, the action buttons on
// the right). Keep everything that must be read, and every face, inside SAFE; scenery may run to the edges.
export const VW = 1080;
export const VH = 1920;
export const SAFE = { top: 260, bottom: 1480, left: 80, right: 940 }; // y 260..1480, x 80..940 (the buttons sit in x > 940)
export const CAPTION_Y = 1370; // the captions' baseline, inside SAFE

/** The premise as a title card in the vertical frame: four stacked lines, each popping on, all within the safe area. */
export const VTitleCard: React.FC<{ t: number; lines: [string, string, string, string]; accent?: number; y?: number }> = ({ t, lines, accent = 1, y = 420 }) => {
  const pop = (d: number) => backOut(clamp((t - d) / 8));
  const sizes = [74, 196, 124, 92];
  const gaps = [0, 150, 130, 112];
  let yy = y;
  return (
    <g>
      {lines.map((ln, i) => {
        yy += gaps[i];
        const isA = i === accent;
        return (
          <g key={i} transform={`translate(540 ${yy}) scale(${pop(2 + i * 3)})`}>
            <text textAnchor="middle" fontFamily={FONT.title} fontWeight={i === 0 ? 600 : 800} fontSize={sizes[i]} letterSpacing={i === 0 ? 8 : 0} fill={isA ? '#FFE27A' : i === 0 ? '#F6EFE3' : C.orange} stroke="#1A1230" strokeWidth={sizes[i] * 0.1} paintOrder="stroke" style={{ filter: i > 0 ? 'drop-shadow(0 0 22px rgba(255,138,61,0.5))' : undefined }}>
              {ln}
            </text>
          </g>
        );
      })}
    </g>
  );
};

/** A mono readout pill centred at the top of the safe area (a timer, a status): used by looks as the HUD. */
export const VChip: React.FC<{ label: string; value: string; color?: string; y?: number; blink?: number }> = ({ label, value, color = '#FF8A3D', y = 300, blink = 1 }) => (
  <g transform={`translate(540 ${y})`}>
    <rect x={-300} y={-52} width={600} height={104} rx={52} fill="#0B0A18" opacity={0.7} />
    <circle cx={-246} cy={0} r={13} fill={color} opacity={blink} />
    <text x={-214} y={14} fontFamily={FONT.ui} fontSize={40} letterSpacing={4} fill="#F6EFE3">
      {label}
    </text>
    <text x={274} y={16} textAnchor="end" fontFamily={FONT.ui} fontSize={52} fill={color}>
      {value}
    </text>
  </g>
);

/** A vertical ruler: ticks every `step` units from `from` to `to`, drawn in a column at x, between y0 (bottom) and y1 (top). */
export const VRuler: React.FC<{ x: number; y0: number; y1: number; from: number; to: number; step: number; unit?: string; labelEvery?: number; color?: string }> = ({ x, y0, y1, from, to, step, unit = '', labelEvery = 2, color = '#F6EFE3' }) => {
  const n = Math.round((to - from) / step);
  return (
    <g>
      <path d={`M ${x} ${y0} L ${x} ${y1}`} stroke={color} strokeWidth={5} strokeLinecap="round" />
      {Array.from({ length: n + 1 }).map((_, i) => {
        const y = y0 + ((y1 - y0) * i) / n;
        const major = i % labelEvery === 0;
        return (
          <g key={i}>
            <path d={`M ${x} ${y} L ${x + (major ? 34 : 20)} ${y}`} stroke={color} strokeWidth={major ? 5 : 3} />
            {major ? (
              <text x={x + 46} y={y + 12} fontFamily={FONT.ui} fontSize={32} fill={color}>
                {(from + i * step).toString() + unit}
              </text>
            ) : null}
          </g>
        );
      })}
    </g>
  );
};

/** A big readout that pops on at t = 0: a number and a unit under it, in the mono face. */
export const VReadout: React.FC<{ x: number; y: number; t: number; value: string; unit: string; color?: string; size?: number }> = ({ x, y, t, value, unit, color = '#FF8A3D', size = 150 }) => {
  if (t < 0) return null;
  const s = backOut(clamp(t / 7));
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <text textAnchor="middle" fontFamily={FONT.ui} fontSize={size} fill={color} stroke="#0B0A18" strokeWidth={size * 0.06} paintOrder="stroke" style={{ filter: `drop-shadow(0 0 18px ${color}88)` }}>
        {value}
      </text>
      <text textAnchor="middle" y={size * 0.42} fontFamily={FONT.ui} fontSize={size * 0.28} letterSpacing={4} fill="#F6EFE3" stroke="#0B0A18" strokeWidth={5} paintOrder="stroke">
        {unit}
      </text>
    </g>
  );
};

/** A wobbling liquid ball (microgravity): a lit sphere that breathes, with a bright highlight and a darker underside. */
export const LiquidBall: React.FC<{ x: number; y: number; r: number; t: number; color?: string; shade?: string; wob?: number }> = ({ x, y, r, t, color = '#7A4A2E', shade = '#4A2A1A', wob = 1 }) => {
  const a = 1 + 0.09 * wob * Math.sin(t / 3.2);
  const b = 1 - 0.09 * wob * Math.sin(t / 3.2 + 0.4);
  const rot = 18 * Math.sin(t / 9);
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${a} ${b})`}>
      <circle r={r * 1.18} fill={color} opacity={0.18} filter="url(#blur10)" />
      <circle r={r} fill={color} stroke="#2A160C" strokeWidth={r * 0.05} />
      <path d={`M ${-r * 0.8} ${r * 0.1} A ${r * 0.82} ${r * 0.82} 0 0 0 ${r * 0.7} ${r * 0.4} A ${r} ${r} 0 0 1 ${-r * 0.8} ${r * 0.1} Z`} fill={shade} opacity={0.8} />
      <ellipse cx={-r * 0.34} cy={-r * 0.38} rx={r * 0.26} ry={r * 0.15} fill="#FFFFFF" opacity={0.75} transform={`rotate(-30 ${-r * 0.34} ${-r * 0.38})`} />
      <circle cx={r * 0.38} cy={r * 0.28} r={r * 0.07} fill="#FFFFFF" opacity={0.4} />
    </g>
  );
};

/** Motion streaks rising or falling through the frame (wind, speed): `dir` -1 up, 1 down; from t = 0. */
export const Streaks: React.FC<{ t: number; seed: number; x0?: number; w?: number; n?: number; speed?: number; dir?: 1 | -1; color?: string; o?: number }> = ({ t, seed, x0 = 0, w = 1080, n = 22, speed = 60, dir = 1, color = '#F6EFE3', o = 0.5 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const r1 = Math.abs(Math.sin(seed * 31.7 + i * 12.9898) * 43758.5453) % 1;
      const r2 = Math.abs(Math.sin(seed * 17.3 + i * 78.233) * 12345.678) % 1;
      const len = 120 + r2 * 280;
      const y = (((r1 * 2400 + dir * t * speed * (0.6 + r2)) % 2400) + 2400) % 2400 - 240;
      const x = x0 + r2 * w;
      return <path key={i} d={`M ${x} ${y} L ${x} ${y + len * dir * -1}`} stroke={color} strokeWidth={3 + r1 * 4} strokeLinecap="round" opacity={o * (0.4 + r1 * 0.6)} />;
    })}
  </g>
);

export const vEase = easeOut;

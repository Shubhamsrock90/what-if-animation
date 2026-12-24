import React from 'react';
import {
  Hero, Pose, basePose, poseAt, faceAt, kf, clamp, easeOut, easeIn, easeInOut, backOut, rnd, camV, LOOKS, LEG_LEN, HEAD,
  Kitchen, KitchenIsland, KITCHEN, islandTop, stand, Rooftop, Schematic, SCH, DrawOn, SchLabel, Mug, Cat, Cookie, Plate, CookieStack, Foreground,
  Glow, FocusRings, DizzyStars, Dial, FONT, ShotProps, VTitleCard, VRuler, VReadout, LiquidBall, Streaks, SAFE,
} from '../../engine';
import { Earth } from '../moon-disappeared/shots';

// "What if gravity turned off for one minute?" A VERTICAL episode (1080 x 1920, Reels and Shorts). Shots are drawn in a
// 1080 x 1920 world; the existing 1920 x 1080 sets (Kitchen, Rooftop) are placed in it with camV at zoom 1.5 or more.
// Safe area: faces and anything to read stay inside y 260..1480 and x 80..940 (see engine/vertical.tsx).

const PIP = LOOKS.pipHood;
const MO = LOOKS.mo;
const ORANGE = '#FF8A3D';
const CYAN = '#7FD4FF';
const GREEN = '#6BE28F';
const RED = '#FF5A6A';

/** Upward drift of a thing that was at rest at frame t0: slow at first (gravity off is gentle), then faster. */
const rise = (t: number, t0: number, px: number, dur = 60) => -px * Math.pow(clamp((t - t0) / dur), 1.7);
const hipY = (ground: number, scale: number) => ground - LEG_LEN * scale;
const S1_STAND = stand(KITCHEN, 0.5, 0.4);

// ---------- S1: the premise: the kitchen, Pip and his mug, the title over the top; the mug starts to lift ----------
export const S1: React.FC<ShotProps> = ({ t, len }) => (
  <g>
    <S1Scene t={t} len={len} f={0} />
    <VTitleCard t={t + 2} lines={['WHAT IF', 'GRAVITY', 'TURNED OFF', 'FOR ONE MINUTE?']} accent={1} y={290} />
  </g>
);
const S1Scene: React.FC<ShotProps> = ({ t, len }) => {
  const pose: Pose = { ...basePose, x: S1_STAND.x, y: S1_STAND.y, scale: S1_STAND.scale, yaw: 0.25, look: 0.2, armL: { a: 12, b: -8 }, armR: { a: 40, b: 70 }, ...faceAt(t, [[0, 'happy'], [44, 'neutral']]) };
  const mug = islandTop(0.58, 0.3);
  const lift = rise(t, 40, 22, 20);
  return (
    <g transform={camV(990, 590, kf(t, [[0, 1.8], [len, 1.9]]))}>
      <Kitchen t={t + 20} id="v1" />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      <KitchenIsland />
      <Mug x={mug.x} y={mug.y - 4 + lift} rot={0} f={t} />
      <Foreground blur={10}>
        <path d="M 1500 1100 Q 1540 800 1700 760 Q 1660 900 1680 1100 Z" fill="#0E1610" />
      </Foreground>
    </g>
  );
};

// ---------- S2, S11, S17: the stopwatch: a switch flips to OFF and the clock runs (0:01, 0:10, 1:00) ----------
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const Stopwatch: React.FC<{ t: number; len: number; from: number; to: number; id: string; flip?: boolean }> = ({ t, len, from, to, id, flip = false }) => {
  const p = easeInOut(clamp((t - 4) / Math.max(10, len - 10)));
  const secs = from + (to - from) * p;
  const frac = to <= 1 ? secs : to <= 10 ? secs / 10 : secs / 60;
  const knob = flip ? easeOut(clamp((t - 2) / 5)) : 1;
  return (
    <g transform={`translate(540 960) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-540 -960)`}>
      <Schematic t={t} id={id} vertical />
      {/* the switch */}
      <g transform="translate(540 450)">
        <rect x={-150} y={-58} width={300} height={116} rx={58} fill={flip && knob < 0.5 ? '#2A3F2E' : '#3A2430'} stroke={SCH.line} strokeWidth={5} />
        <circle cx={-92 + 184 * knob} cy={0} r={44} fill={knob > 0.5 ? RED : GREEN} style={{ filter: `drop-shadow(0 0 14px ${knob > 0.5 ? RED : GREEN})` }} />
        <text y={-90} textAnchor="middle" fontFamily={FONT.ui} fontSize={44} letterSpacing={6} fill={SCH.dim}>
          GRAVITY
        </text>
        <text x={knob > 0.5 ? -62 : 62} y={14} textAnchor="middle" fontFamily={FONT.ui} fontSize={38} fill="#F6EFE3">
          {knob > 0.5 ? 'OFF' : 'ON'}
        </text>
      </g>
      {/* the stopwatch */}
      <g transform="translate(540 1010)">
        <rect x={-24} y={-420} width={48} height={52} rx={10} fill={SCH.line} />
        <circle r={340} fill="#0B1424" stroke={SCH.line} strokeWidth={12} />
        {Array.from({ length: 60 }).map((_, i) => (
          <path key={i} d={`M 0 -310 L 0 ${i % 5 ? -292 : -272}`} stroke={SCH.dim} strokeWidth={i % 5 ? 3 : 6} transform={`rotate(${i * 6})`} />
        ))}
        <circle r={340} fill="none" stroke={ORANGE} strokeWidth={14} strokeDasharray={2 * Math.PI * 340} strokeDashoffset={2 * Math.PI * 340 * (1 - clamp(frac))} transform="rotate(-90)" strokeLinecap="round" style={{ filter: `drop-shadow(0 0 14px ${SCH.glow})` }} />
        <path d="M 0 0 L 0 -250" stroke="#FFE27A" strokeWidth={9} strokeLinecap="round" transform={`rotate(${frac * 360})`} />
        <circle r={20} fill="#FFE27A" />
        <text y={150} textAnchor="middle" fontFamily={FONT.ui} fontSize={140} fill={ORANGE} stroke="#0B0A18" strokeWidth={8} paintOrder="stroke" style={{ filter: `drop-shadow(0 0 16px ${SCH.glow}88)` }}>
          {clock(secs)}
        </text>
      </g>
    </g>
  );
};
export const S2: React.FC<ShotProps> = ({ t, len }) => <Stopwatch t={t} len={len} from={0} to={1} id="sw2" flip />;
export const S11: React.FC<ShotProps> = ({ t, len }) => <Stopwatch t={t} len={len} from={1} to={10} id="sw11" />;
export const S17: React.FC<ShotProps> = ({ t, len }) => <Stopwatch t={t} len={len} from={10} to={60} id="sw17" />;

// ---------- S3: "Nothing falls": the island top, everything lifting off ----------
export const S3: React.FC<ShotProps> = ({ t, len }) => {
  const c = islandTop(0.5, 0.5);
  const things: [number, number, number, number][] = [[-90, 0, 0, 0.9], [60, -10, 4, 1.2], [-10, 20, 8, 0.8], [130, 10, 2, 1.0]];
  return (
    <g transform={camV(c.x, c.y - 120, 2.5)}>
      <Kitchen t={t + 40} id="v3" />
      <KitchenIsland stools={false} />
      <Plate x={c.x - 90} y={c.y + rise(t, 4, 40, 40)} s={0.7} />
      <Cookie x={c.x - 90} y={c.y - 14 + rise(t, 5, 150, 40)} s={0.8} rot={rise(t, 5, 60, 40)} />
      <Mug x={c.x + 60} y={c.y - 4 + rise(t, 8, 210, 40)} rot={rise(t, 8, -30, 40)} f={t} />
      <Cookie x={c.x + 130} y={c.y + 6 + rise(t, 12, 120, 40)} s={0.7} rot={rise(t, 12, 80, 40)} seed={4} />
      <Cookie x={c.x - 10} y={c.y + 20 + rise(t, 16, 170, 40)} s={0.6} rot={rise(t, 16, -90, 40)} seed={7} />
      {things.length ? null : null}
    </g>
  );
};

// ---------- S4: the coffee leaves the mug as a wobbling ball ----------
export const S4: React.FC<ShotProps> = ({ t, len }) => {
  const up = easeOut(clamp((t - 6) / 34));
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-1180 -1230) scale(2.6)">
          <Kitchen t={t + 60} id="v4" />
        </g>
      </g>
      <rect width={1080} height={1920} fill="#0A0A12" opacity={0.25} />
      <g transform="translate(540 1230) scale(3.4)">
        <Mug x={0} y={0} rot={0} f={t} steam={0.5} />
      </g>
      <g opacity={clamp((t - 6) / 4)}>
        <path d={`M 470 ${1110 - 150 * up} Q 540 ${1090 - 50 * up} 610 ${1110 - 150 * up}`} stroke="#4A2A1A" strokeWidth={8} fill="none" opacity={1 - up} />
        <LiquidBall x={540} y={1090 - 440 * up} r={150 + 30 * up} t={t} />
        {[0, 1, 2, 3].map((i) => <circle key={i} cx={460 + i * 54} cy={1060 - (190 + rnd(3, i) * 190) * up - (t * 2 + i * 15) % 40} r={7 + rnd(2, i) * 8} fill="#7A4A2E" opacity={0.85 * (1 - up * 0.2)} />)}
      </g>
    </g>
  );
};

// ---------- S5: Mo, close-up: his hair lifts off in wisps ----------
export const S5: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 5.2 * (1 + 0.04 * clamp(t / len));
  const head = { x: 540, y: 900 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.05, headTilt: 4 * Math.sin(t / 10), ...faceAt(t, [[0, 'happy']]) };
  const lift = easeOut(clamp(t / 24));
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-1150 -1000) scale(2.4)">
          <Kitchen t={t + 90} id="v5" />
        </g>
      </g>
      <rect width={1080} height={1920} fill="#0A0A12" opacity={0.2} />
      <Hero look={MO} pose={pose} rimId="rimR" shadow={0} />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => {
        const bx = 330 + i * 70;
        const top = 560 - 40 * (i % 3);
        const len2 = (110 + rnd(8, i) * 140) * lift;
        const sway = Math.sin(t / 8 + i * 1.7) * 26;
        return <path key={i} d={`M ${bx} ${top + 20} q ${sway} ${-len2 * 0.4} ${-sway * 0.6} ${-len2 * 0.7} q ${sway * 0.8} ${-len2 * 0.3} ${sway * 0.2} ${-len2 * 0.3}`} stroke="#2A1C18" strokeWidth={13} strokeLinecap="round" fill="none" />;
      })}
    </g>
  );
};

// ---------- S6: Pip's feet leave the floor: nothing pushes back ----------
export const S6: React.FC<ShotProps> = ({ t, len }) => {
  const ground = 930;
  const lift = 80 * easeInOut(clamp((t - 8) / 50));
  const pose = poseAt(t, [
    { f: 0, p: { x: 1000, y: hipY(ground, 1.35), scale: 1.35, yaw: 0.2, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } },
    { f: 18, p: { armL: { a: 38, b: 14 }, armR: { a: 38, b: 14 }, legL: { a: 8, b: -10 }, legR: { a: -10, b: -16 } }, ease: easeOut },
    { f: 60, p: { armL: { a: 64, b: 24 }, armR: { a: 64, b: 24 }, headTilt: 4, tilt: 5 } },
  ]);
  return (
    <g transform={camV(1000, 760, 1.55)}>
      <Kitchen t={t + 120} id="v6" />
      <ellipse cx={1000} cy={ground + 8} rx={130 - lift * 0.5} ry={18 - lift * 0.1} fill="#000" opacity={0.45 - lift * 0.003} />
      <Hero look={PIP} pose={{ ...pose, y: pose.y - lift, ...faceAt(t, [[0, 'neutral'], [14, 'happy']]) }} rimId="rimR" shadow={0} />
    </g>
  );
};

// ---------- S7: not into space: Earth below, an arrow up that is struck out ----------
export const S7: React.FC<ShotProps> = ({ t, len }) => {
  const x = easeOut(clamp((t - 14) / 6));
  return (
    <g>
      <Schematic t={t + 10} id="sch7" vertical />
      <Earth x={540} y={1700} r={620} t={t} id="e7" spin={0.2} />
      <circle cx={540} cy={1070} r={22} fill="#FFE27A" style={{ filter: 'drop-shadow(0 0 18px #FFB15A)' }} />
      <DrawOn d="M 540 1020 L 540 420" t={t - 2} dur={12} color={ORANGE} width={12} />
      <path d="M 490 480 L 540 410 L 590 480" stroke={ORANGE} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={clamp((t - 10) / 3)} />
      {t > 12 ? (
        <g opacity={clamp((t - 12) / 3)} style={{ filter: `drop-shadow(0 0 20px ${RED})` }}>
          <path d={`M ${340} ${620 - 80 * 0} L ${340 + 400 * x} ${620 + 400 * x}`} stroke={RED} strokeWidth={34} strokeLinecap="round" />
          <path d={`M ${740} ${620} L ${740 - 400 * x} ${620 + 400 * x}`} stroke={RED} strokeWidth={34} strokeLinecap="round" />
        </g>
      ) : null}
    </g>
  );
};

// ---------- S8: the shoe macro: a ruler, the sole just above the floor, the gap opening to 1.7 cm ----------
const GAP_PX_PER_CM = 130;
export const S8: React.FC<ShotProps> = ({ t, len }) => {
  const gapCm = 1.7 * easeInOut(clamp((t - 8) / 62));
  const gap = gapCm * GAP_PX_PER_CM;
  const floorY = 1260;
  const shoeY = floorY - gap;
  return (
    <g transform={`translate(540 960) scale(${kf(t, [[0, 1], [len + 40, 1.06]])}) translate(-540 -960)`}>
      <rect x={-100} y={0} width={1280} height={floorY} fill="#1B1626" />
      <rect x={-100} y={0} width={1280} height={floorY} fill="url(#g3fadeDown)" opacity={0.3} />
      <ellipse cx={540} cy={floorY - 700} rx={640} ry={700} fill="#2E2848" opacity={0.55} filter="url(#blur16)" />
      <rect x={-100} y={floorY} width={1280} height={760} fill="#2A2030" />
      {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M -100 ${floorY + 40 + i * 120} L 1180 ${floorY + 40 + i * 120}`} stroke="#201824" strokeWidth={5} />)}
      <rect x={-100} y={floorY} width={1280} height={5} fill="#F2B880" opacity={0.6} />
      {/* the contact shadow thins as he rises */}
      <ellipse cx={500} cy={floorY + 20} rx={250 - gapCm * 30} ry={30} fill="#000" opacity={0.5 - gapCm * 0.15} />
      {/* the leg, the shoe */}
      <g filter="url(#rimR)">
        <path d={`M 500 -100 L 500 ${shoeY - 150}`} stroke={PIP.line} strokeWidth={170} strokeLinecap="round" />
        <path d={`M 500 -100 L 500 ${shoeY - 150}`} stroke={PIP.limb} strokeWidth={146} strokeLinecap="round" />
        <ellipse cx={560} cy={shoeY - 62} rx={250} ry={92} fill={PIP.shoe} stroke={PIP.line} strokeWidth={10} />
        <path d={`M 316 ${shoeY - 34} Q 560 ${shoeY - 10} 806 ${shoeY - 34}`} stroke="#F6EFE3" strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.85} />
      </g>
      {/* the ruler on the right, in centimetres, and the gap marked */}
      <g transform="translate(0 0)">
        <VRuler x={900} y0={floorY} y1={floorY - 4 * GAP_PX_PER_CM} from={0} to={4} step={0.5} unit="" labelEvery={2} color="#F6EFE3" />
        <path d={`M 860 ${floorY} L 860 ${shoeY}`} stroke={ORANGE} strokeWidth={10} strokeLinecap="round" />
        <path d={`M 840 ${shoeY} L 880 ${shoeY}`} stroke={ORANGE} strokeWidth={8} />
        <path d={`M 840 ${floorY} L 880 ${floorY}`} stroke={ORANGE} strokeWidth={8} />
      </g>
      <VReadout x={460} y={520} t={t - 62} value="1.7" unit="CENTIMETRES" size={190} />
    </g>
  );
};

// ---------- S9: "That's real": Pip, close-up, smug, a tick pops beside him ----------
const Tick: React.FC<{ x: number; y: number; t: number; r?: number }> = ({ x, y, t, r = 110 }) => {
  if (t < 0) return null;
  const s = backOut(clamp(t / 7));
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <circle r={r} fill={GREEN} stroke="#0B0A18" strokeWidth={10} style={{ filter: `drop-shadow(0 0 24px ${GREEN}99)` }} />
      <path d={`M ${-r * 0.45} ${r * 0.02} L ${-r * 0.1} ${r * 0.38} L ${r * 0.52} ${-r * 0.36}`} stroke="#0B0A18" strokeWidth={r * 0.2} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );
};
export const S9: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 5.4 * (1 + 0.04 * clamp(t / len));
  const head = { x: 500, y: 900 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.15, ...faceAt(t, [[0, 'smug']]) };
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-1080 -1050) scale(2.4)">
          <Kitchen t={t + 150} id="v9" />
        </g>
      </g>
      <rect width={1080} height={1920} fill="#0A0A12" opacity={0.2} />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      <Tick x={830} y={560} t={t - 6} />
    </g>
  );
};

// ---------- S10: Pip floats up the kitchen, 1.7 m measured against the wall ----------
export const S10: React.FC<ShotProps> = ({ t, len }) => {
  const y0 = 790;
  const up = 330 * easeInOut(clamp(t / len));
  const pose = poseAt(t, [
    { f: 0, p: { x: 960, y: y0, scale: 1.1, yaw: 0.2, armL: { a: 50, b: 20 }, armR: { a: 50, b: 20 }, legL: { a: 8, b: -14 }, legR: { a: -10, b: -18 }, tilt: 4 } },
    { f: len, p: { armL: { a: 70, b: 30 }, armR: { a: 70, b: 30 }, tilt: -6, headTilt: 6 } },
  ]);
  return (
    <g transform={camV(960, 560, 1.5)}>
      <Kitchen t={t + 200} id="v10" />
      <Hero look={PIP} pose={{ ...pose, y: y0 - up, ...faceAt(t, [[0, 'happy'], [30, 'shock']]) }} rimId="rimR" shadow={0} />
      <g opacity={clamp((t - 10) / 8)}>
        <path d={`M 760 ${930} L 760 ${y0 - up + LEG_LEN * 1.1}`} stroke={ORANGE} strokeWidth={6} strokeDasharray="14 10" />
        <path d={`M 740 ${930} L 780 ${930} M 740 ${y0 - up + LEG_LEN * 1.1} L 780 ${y0 - up + LEG_LEN * 1.1}`} stroke={ORANGE} strokeWidth={6} />
      </g>
    </g>
  );
};

// ---------- S12: the chair and the cat lift off ----------
const Chair: React.FC<{ x: number; y: number; rot?: number; s?: number }> = ({ x, y, rot = 0, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M -50 -90 L -50 60 M 50 -90 L 50 60 M -46 -4 L 46 -4" stroke="#1A1218" strokeWidth={18} strokeLinecap="round" />
    <path d="M -50 -90 L -50 60 M 50 -90 L 50 60" stroke="#8A6452" strokeWidth={10} strokeLinecap="round" />
    <rect x={-60} y={-8} width={120} height={22} rx={6} fill="#8A6452" stroke="#1A1218" strokeWidth={5} />
    <rect x={-54} y={-150} width={108} height={70} rx={8} fill="#8A6452" stroke="#1A1218" strokeWidth={5} />
  </g>
);
export const S12: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camV(1000, 640, 1.65)}>
    <Kitchen t={t + 260} id="v12" />
    <Chair x={900} y={800 + rise(t, 4, 330, 44)} rot={rise(t, 4, -40, 44)} s={1.2} />
    <Cat x={1130} y={800 + rise(t, 10, 400, 44)} mood="alert" f={t} />
    <ellipse cx={900} cy={880} rx={90} ry={14} fill="#000" opacity={0.3 * (1 - clamp(t / 30))} />
  </g>
);

// ---------- S13: breakfast floats: a plate, cookies, a milk ball ----------
export const S13: React.FC<ShotProps> = ({ t, len }) => (
  <g>
    <g filter="url(#blur16)">
      <g transform="translate(-1180 -1130) scale(2.6)">
        <Kitchen t={t + 300} id="v13" />
      </g>
    </g>
    <rect width={1080} height={1920} fill="#0A0A12" opacity={0.25} />
    <g transform={`translate(0 ${rise(t, 0, 150, 60)})`}>
      <g transform="translate(540 1050) rotate(-8) scale(3.6)">
        <Plate x={0} y={0} s={1} />
      </g>
      <Cookie x={450} y={1000 + rise(t, 4, 190, 50)} s={3.2} rot={20 + rise(t, 0, 40, 50)} seed={3} />
      <Cookie x={640} y={980 + rise(t, 8, 260, 50)} s={2.8} rot={-14} seed={5} />
      <LiquidBall x={820} y={820 + rise(t, 6, 160, 50)} r={110} t={t} color="#F3EEE4" shade="#C8C0B2" />
    </g>
  </g>
);

// ---------- S14: Mo waves from the ceiling ----------
export const S14: React.FC<ShotProps> = ({ t, len }) => {
  const mo = poseAt(t, [
    { f: 0, p: { x: 1060, y: 360, scale: 1.1, yaw: -0.3, armL: { a: 30, b: 14 }, armR: { a: 150, b: 12 }, legL: { a: 10, b: -16 }, legR: { a: -8, b: -22 }, tilt: 8 } },
    { f: len, p: { tilt: -6 } },
  ]);
  const wave = Math.sin(t / 3) * 14;
  const pip = poseAt(t, [{ f: 0, p: { x: 880, y: 600, scale: 0.95, yaw: 0.3, armL: { a: 40, b: 12 }, armR: { a: 150, b: 20 }, legL: { a: 6, b: -14 }, legR: { a: -8, b: -18 }, tilt: -5 } }]);
  return (
    <g transform={camV(980, 470, 1.5)}>
      <Kitchen t={t + 330} id="v14" />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'happy']]) }} rimId="rimR" shadow={0} />
      <Hero look={MO} pose={{ ...mo, y: mo.y + Math.sin(t / 14) * 8, armR: { a: 150 + wave, b: 12 }, ...faceAt(t, [[0, 'happy']]) }} rimId="rimL" shadow={0} />
    </g>
  );
};

// ---------- S15: "On the equator": Earth, the equator lit, a pin ----------
export const S15: React.FC<ShotProps> = ({ t, len }) => {
  const R = 470;
  const glow = easeOut(clamp((t - 4) / 12));
  return (
    <g>
      <Schematic t={t + 70} id="sch15" vertical />
      <Earth x={540} y={1000} r={R} t={t} id="e15" spin={0.2} />
      <ellipse cx={540} cy={1000} rx={R + 6} ry={90} fill="none" stroke={ORANGE} strokeWidth={10} opacity={glow} strokeDasharray="1400" style={{ filter: `drop-shadow(0 0 16px ${SCH.glow})` }} />
      <path d="M 540 880 L 540 930" stroke={RED} strokeWidth={0} />
      <g transform={`translate(${540 + 160} ${1000 + 56})`} opacity={clamp((t - 10) / 4)}>
        <circle r={20} fill={RED} style={{ filter: `drop-shadow(0 0 16px ${RED})` }} />
        <path d="M 0 -20 L 0 -120" stroke={RED} strokeWidth={8} />
        <circle cy={-130} r={13} fill={RED} />
      </g>
      <SchLabel x={540} y={380} t={t - 4} text="THE EQUATOR" size={72} color={SCH.live} />
      <SchLabel x={540} y={450} t={t - 10} text="465 M/S SIDEWAYS" size={42} color={SCH.dim} />
    </g>
  );
};

// ---------- the tall city: a 20-storey tower, a dusk sky. World: the ground at y 3200, the roof at y 1200 (100 px a storey) ----------
const GROUND = 3200;
const ROOF = 1200;
const STOREY = 100;
const TallCity: React.FC<{ t: number; id: string; lit?: number }> = ({ t, id, lit = 0 }) => (
  <g>
    <defs>
      <linearGradient id={`${id}sky`} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#1C1240" />
        <stop offset="45%" stopColor="#5A3270" />
        <stop offset="80%" stopColor="#D9744E" />
        <stop offset="100%" stopColor="#F2985A" />
      </linearGradient>
    </defs>
    <rect x={-200} y={-1000} width={1480} height={GROUND + 1200} fill={`url(#${id}sky)`} />
    {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15].map((i) => <circle key={i} cx={rnd(41, i) * 1080} cy={-200 + rnd(42, i) * 1200} r={1.5 + rnd(43, i) * 2.5} fill="#EAF0FF" opacity={0.55 + 0.3 * Math.sin(t / 9 + i)} />)}
    <circle cx={880} cy={GROUND - 420} r={150} fill="#FFE7B3" opacity={0.9} />
    <circle cx={880} cy={GROUND - 420} r={560} fill="url(#kitBloom)" opacity={0.7} />
    {/* the far blocks */}
    {[[640, 1900, 200], [840, 2100, 180], [-20, 2300, 190], [180, 2000, 150], [960, 1700, 170]].map(([x, top, w], i) => (
      <rect key={i} x={x} y={top} width={w} height={GROUND - top} fill={i % 2 ? '#3A2650' : '#2E1E44'} />
    ))}
    {/* the tower: 5 columns of windows, 20 rows */}
    <rect x={200} y={ROOF} width={460} height={GROUND - ROOF} fill="#2A1C3E" />
    <rect x={200} y={ROOF} width={14} height={GROUND - ROOF} fill="#F2B880" opacity={0.5} />
    <rect x={186} y={ROOF - 26} width={488} height={26} fill="#3A2850" />
    <path d={`M 430 ${ROOF - 26} L 430 ${ROOF - 140}`} stroke="#2A1C3E" strokeWidth={8} />
    <circle cx={430} cy={ROOF - 146} r={8} fill="#FF4A4A" opacity={Math.floor(t / 14) % 2 ? 1 : 0.3} />
    {Array.from({ length: 20 }).map((_, r) =>
      Array.from({ length: 5 }).map((__, c) => {
        const on = lit > r ? 1 : rnd(5, r * 7 + c) > 0.45 ? 0.6 : 0.12;
        return <rect key={`${r}-${c}`} x={228 + c * 84} y={ROOF + 30 + r * STOREY} width={46} height={58} fill={lit > r ? '#FFE27A' : '#FFC27A'} opacity={on} />;
      }),
    )}
    {/* the street */}
    <rect x={-200} y={GROUND} width={1480} height={600} fill="#1A1424" />
    <rect x={-200} y={GROUND} width={1480} height={6} fill="#F2B880" opacity={0.5} />
    <path d={`M -200 ${GROUND + 160} L 1280 ${GROUND + 160}`} stroke="#4A3A58" strokeWidth={6} strokeDasharray="60 50" />
  </g>
);

// ---------- S16: sixty metres up: Pip above the tower, the camera rising with him past a metre ruler ----------
const metresToY = (m: number) => GROUND - m * (GROUND - ROOF) / 60;
export const S16: React.FC<ShotProps> = ({ t, len }) => {
  const m = 1.7 + 58.3 * easeInOut(clamp((t - 4) / (len - 10)));
  const py = metresToY(m) - 170;
  const cam = kf(t, [[0, 2400], [len, 1480]]);
  const pose: Pose = { ...basePose, x: 800, y: py, scale: 1.2, yaw: -0.2, armL: { a: 70, b: 24 }, armR: { a: 70, b: 24 }, legL: { a: 8, b: -14 }, legR: { a: -10, b: -18 }, tilt: 6 * Math.sin(t / 14), ...faceAt(t, [[0, 'shock']]) };
  return (
    <g transform={camV(540, cam, 1.0)}>
      <TallCity t={t} id="c16" />
      <VRuler x={80} y0={GROUND} y1={ROOF} from={0} to={60} step={10} unit=" m" labelEvery={1} color="#F6EFE3" />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      <g transform={`translate(780 ${metresToY(m) + 10})`}>
        <path d="M -200 0 L -40 0" stroke={ORANGE} strokeWidth={5} strokeDasharray="12 10" />
      </g>
    </g>
  );
};

// ---------- S18: "twenty storeys": the tower's rows light up from the bottom, counting ----------
export const S18: React.FC<ShotProps> = ({ t, len }) => {
  const n = Math.min(20, Math.floor((t - 4) / 2.2));
  return (
    <g>
    <g transform={camV(430, kf(t, [[0, 2600], [len, 1700]]), 1.1)}>
      <TallCity t={t + 60} id="c18" lit={Math.max(0, n)} />
      <g transform={`translate(0 0)`}>
        <path d={`M 150 ${GROUND} L 150 ${ROOF}`} stroke={ORANGE} strokeWidth={8} />
        <path d={`M 130 ${GROUND} L 170 ${GROUND} M 130 ${ROOF} L 170 ${ROOF}`} stroke={ORANGE} strokeWidth={8} />
      </g>
    </g>
    <VReadout x={540} y={470} t={t - 30} value="20" unit="STOREYS" size={190} />
    </g>
  );
};


// ---------- S19: "That's real": Pip, worried, close-up over the dusk ----------
export const S19: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 5.4 * (1 + 0.04 * clamp(t / len));
  const head = { x: 540, y: 900 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.1, ...faceAt(t, [[0, 'worried']]) };
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-1250 -1050) scale(2.6)">
          <Rooftop t={t + 400} sunX={1100} sunY={620} low={140} />
        </g>
      </g>
      <rect width={1080} height={1920} fill="#0A0A12" opacity={0.2} />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      <Tick x={840} y={560} t={t - 4} />
    </g>
  );
};

// ---------- S20: gravity comes back: a flash, the chip turns green, everything starts to drop ----------
export const S20: React.FC<ShotProps> = ({ t, len }) => {
  const g = Math.max(0, t - 20);
  const drop = 0.5 * 0.9 * g * g;
  const pose: Pose = { ...basePose, x: 640, y: metresToY(60) - 170 + drop, scale: 1.2, yaw: -0.2, armL: { a: 100 + Math.min(40, g * 4), b: 20 }, armR: { a: 100 + Math.min(40, g * 4), b: 20 }, legL: { a: 8, b: -14 }, legR: { a: -10, b: -18 }, tilt: 6, ...faceAt(t, [[0, 'worried'], [20, 'shock']]) };
  return (
    <g transform={camV(540, kf(t, [[0, 1330], [len, 1500]]), 1.0)}>
      <TallCity t={t + 120} id="c20" />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      {[0, 1, 2].map((i) => <circle key={i} cx={420 + i * 150} cy={metresToY(60) - 60 + (i % 2 ? 50 : 0) + 0.5 * 0.9 * Math.max(0, t - 21 - i * 2) ** 2} r={26} fill="#F6EFE3" stroke="#1A1218" strokeWidth={5} />)}
      <FocusRings x={640} y={pose.y - 190} t={t - 20} r0={50} />
    </g>
  );
};

// ---------- S21: the fall: the camera chases Pip down the tower, streaks rising past ----------
export const S21: React.FC<ShotProps> = ({ t, len }) => {
  const y = 1300 + 0.5 * 2.0 * t * t * 0.9;
  const pose: Pose = { ...basePose, x: 640, y, scale: 1.25, yaw: -0.15, armL: { a: 150, b: 20 }, armR: { a: 150, b: 20 }, legL: { a: 14, b: -20 }, legR: { a: -14, b: -26 }, tilt: 8 * Math.sin(t / 3), ...faceAt(t, [[0, 'shock']]) };
  return (
    <g>
      <g transform={camV(540, y - 140, 1.0)}>
        <TallCity t={t + 180} id="c21" />
        <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      </g>
      <Streaks t={t} seed={3} n={26} speed={90} dir={-1} o={0.35} />
    </g>
  );
};

// ---------- S22: close-up on the fall: the speed gauge, the ground rising ----------
export const S22: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 3.9;
  const head = { x: 540, y: 660 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.05, headTilt: 6 * Math.sin(t / 3), ...faceAt(t, [[0, 'shock']]) };
  const v = Math.round(100 * easeOut(clamp((t - 4) / 24)));
  return (
    <g>
      <g filter="url(#blur6)">
        <rect width={1080} height={1920} fill="#2B1A44" />
        <rect y={1500 + 40 * clamp(t / len)} width={1080} height={600} fill="#1A1424" />
        <Glow x={540} y={1500} r={700} o={0.5 * clamp(t / len)} />
      </g>
      <Streaks t={t} seed={8} n={30} speed={110} dir={-1} o={0.45} />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
      <Dial x={540} y={1020} p={clamp(v / 100)} readout={`${v}+`} r={160} size={88} />
      <SchLabel x={540} y={1230} t={t - 6} text="KM / H" size={46} color="#F6EFE3" />
    </g>
  );
};

// ---------- S23: the landing: a squash, dust, stars ----------
export const S23: React.FC<ShotProps> = ({ t, len }) => {
  const ground = 860;
  const fallT = 8;
  const y = t < fallT ? hipY(ground, 1.3) - (fallT - t) ** 2 * 26 : hipY(ground, 1.3);
  const sq = t >= fallT ? 0.45 * Math.exp(-(t - fallT) / 5) * Math.cos((t - fallT) * 0.7) : -0.25;
  const pose: Pose = { ...basePose, x: 960, y, scale: 1.3, yaw: 0.1, squash: sq, armL: { a: t < fallT ? 150 : 24, b: 8 }, armR: { a: t < fallT ? 150 : 24, b: 8 }, ...faceAt(t, [[0, 'shock'], [fallT + 2, 'dizzy']]) };
  return (
    <g transform={camV(960, 560, 1.55)}>
      <Rooftop t={t + 90} sunX={1160} sunY={650} />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0.6} />
      {t >= fallT
        ? [-1, 1].flatMap((s) => [0, 1, 2].map((i) => <circle key={`${s}${i}`} cx={960 + s * (60 + 90 * easeOut(clamp((t - fallT) / 14)) + i * 24)} cy={ground - 14 - i * 8} r={(26 - i * 6) * (1 - clamp((t - fallT) / 26) * 0.6)} fill="#BFA9C2" opacity={0.65 * (1 - clamp((t - fallT) / 26))} />))
        : null}
      {t >= fallT + 4 ? <DizzyStars x={960} y={pose.y - 220} t={t - fallT - 4} rx={110} ry={44} /> : null}
    </g>
  );
};

// ---------- S24: the closing line: Pip hugging a lamp post, everything else drifting away ----------
export const S24: React.FC<ShotProps> = ({ t, len }) => {
  const ground = 880;
  const lift = 60 * easeInOut(clamp((t - 6) / 40));
  const pose = poseAt(t, [
    { f: 0, p: { x: 930, y: hipY(ground, 1.25) - lift, scale: 1.25, yaw: 0.25, armL: { a: 150, b: 40 }, armR: { a: 150, b: 40 }, legL: { a: 10, b: -26 }, legR: { a: -14, b: -30 }, tilt: 4 } },
    { f: len, p: { legL: { a: 30, b: -10 }, legR: { a: 10, b: -14 }, tilt: 14 } },
  ]);
  const fade = clamp((t - (len - 16)) / 16);
  return (
    <g transform={camV(960, 600, 1.5)}>
      <Rooftop t={t + 40} sunX={1180} sunY={650} />
      {/* the lamp post */}
      <rect x={968} y={300} width={22} height={590} fill="#241C30" />
      <rect x={968} y={300} width={5} height={590} fill="#F2B880" opacity={0.6} />
      <path d="M 979 300 Q 979 250 1040 250" stroke="#241C30" strokeWidth={14} fill="none" />
      <circle cx={1046} cy={258} r={22} fill="#FFE2B0" />
      <Glow x={1046} y={258} r={160} o={0.7} />
      <Hero look={PIP} pose={{ ...pose, ...faceAt(t, [[0, 'worried'], [48, 'smug']]) }} rimId="rimR" shadow={0} />
      {/* behind him, the world drifts up */}
      <g opacity={0.95}>
        <Mug x={720} y={700 + rise(t, 0, 520, 80)} rot={rise(t, 0, 80, 80)} f={t} />
        <Chair x={560} y={820 + rise(t, 6, 600, 80)} rot={rise(t, 6, -70, 80)} s={0.9} />
        <Cat x={1330} y={780 + rise(t, 10, 640, 80)} mood="alert" f={t} />
        <Cookie x={1240} y={760 + rise(t, 14, 560, 80)} s={0.9} rot={rise(t, 14, 120, 80)} seed={9} />
      </g>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#02030A" opacity={fade} />
    </g>
  );
};

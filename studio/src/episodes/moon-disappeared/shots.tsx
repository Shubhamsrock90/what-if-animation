import React from 'react';
import {
  Hero, Pose, basePose, poseAt, faceAt, kf, clamp, easeOut, easeIn, easeInOut, backOut, rnd, settle, camT, LOOKS, LEG_LEN, HEAD, walkPose,
  Rooftop, Schematic, SCH, Arrow, SchLabel, CountUp, DrawOn, Foreground, Sparkle, TitleCard, Glow, Tag, FocusRings, Moon, N, NightSky, Stars, FONT, ShotProps,
} from '../../engine';

// "What if the Moon disappeared?" Twenty-six shots (27 cuts) on the night rooftop, the schematic and a few small sets built
// here (park path, campsite, beach, space). The premise is the first line, spoken and on the title card. Each shot is a
// pure function of its own clock t.

const PIP = LOOKS.pipHood;
const MO = LOOKS.mo;
const ROOF_FEET = 840;
const MOON_X = 1500;
const MOON_Y = 430;
const ICE = '#BFD8FF';
const COOL = '#9FC0FF';
const MONO = FONT.ui;

/** A hip y for a character of this scale standing with their feet on `ground`. */
const hipY = (ground: number, scale: number) => ground - LEG_LEN * scale;

/** The two friends on the roof, looking up at the sky: Pip on the left (facing right), Mo on the right (facing left). */
const lookUp = (yaw: number, tilt = -12): Partial<Pose> => ({ yaw, headTilt: tilt * Math.sign(yaw || 1), look: 0.2 * Math.sign(yaw || 1) });

// ---------- S1: the premise, wide on the night roof, the Moon big over the city ----------
export const S1: React.FC<ShotProps> = ({ t, len }) => {
  const pip = poseAt(t, [
    { f: 0, p: { x: 800, y: hipY(ROOF_FEET, 0.62), scale: 0.62, ...lookUp(0.55), armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } },
    { f: 20, p: { headTilt: -16 } },
  ]);
  const mo = poseAt(t, [{ f: 0, p: { x: 930, y: hipY(ROOF_FEET + 6, 0.6), scale: 0.6, ...lookUp(0.55), armL: { a: 12, b: 4 }, armR: { a: 12, b: 4 } } }]);
  return (
    <g transform={camT(kf(t, [[0, 960], [len, 990]]), kf(t, [[0, 540], [len, 530]]), kf(t, [[0, 1.0], [len, 1.06]]))}>
      <Rooftop t={t} night moon={1} moonX={MOON_X} moonY={MOON_Y} moonR={112} moonlight={1} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'happy']]) }} rimId="rimBlue" shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'happy']]) }} rimId="rimBlue" shadow={0.6} />
      <TitleCard t={t + 3} lines={['WHAT IF', 'THE MOON DISAPPEARED?']} accent="MOON" accentT={20} size={92} y={150} />
    </g>
  );
};

// ---------- S2: low angle, the Moon goes out: a puff and a ring ----------
export const S2: React.FC<ShotProps> = ({ t, len }) => {
  const gone = t >= 5;
  const p = clamp((t - 5) / 14);
  return (
    <g transform={camT(960, 560, kf(t, [[0, 1.0], [len, 1.08]]))}>
      <Rooftop t={t + 120} night low={300} moon={gone ? 0 : 1} moonX={960} moonY={330} moonR={150} moonlight={gone ? 0 : 1} dim={gone ? 0.25 * easeOut(p) : 0} />
      {gone ? (
        <g>
          {[0, 1, 2, 3, 4, 5, 6].map((i) => {
            const a = (i / 7) * Math.PI * 2 + 0.4;
            const d = 40 + 190 * easeOut(p) * (0.6 + rnd(3, i) * 0.6);
            return <circle key={i} cx={960 + Math.cos(a) * d} cy={330 + Math.sin(a) * d * 0.8} r={(40 + rnd(5, i) * 50) * (1 - 0.4 * p)} fill={ICE} opacity={0.55 * (1 - p)} filter="url(#blur10)" />;
          })}
          <circle cx={960} cy={330} r={150 + 380 * easeOut(p)} fill="none" stroke="#F1F3FF" strokeWidth={10 * (1 - p)} opacity={1 - p} />
          <Sparkle x={960} y={330} t={t - 5} s={2.2} />
        </g>
      ) : null}
      <Foreground blur={10}>
        <path d="M 120 1100 Q 150 800 330 760 Q 470 740 520 880 Q 560 980 560 1100 Z" fill="#05070F" />
      </Foreground>
    </g>
  );
};

// ---------- S3: medium: both of them stare at the empty sky ----------
export const S3: React.FC<ShotProps> = ({ t, len }) => {
  const sh = t < 8 ? Math.sin(t * 2.6) * (8 - t) * 0.6 : 0;
  const pip = poseAt(t, [
    { f: 0, p: { x: 840, y: hipY(ROOF_FEET, 1.05), scale: 1.05, ...lookUp(0.4, -14), armL: { a: 20, b: 8 }, armR: { a: 20, b: 8 } } },
    { f: 6, p: { armL: { a: 38, b: 16 }, armR: { a: 38, b: 16 }, headTilt: -20 }, ease: easeOut },
  ]);
  const mo = poseAt(t, [
    { f: 0, p: { x: 1090, y: hipY(ROOF_FEET + 8, 1.0), scale: 1.0, ...lookUp(-0.4, -14), armL: { a: 16, b: 6 }, armR: { a: 16, b: 6 } } },
    { f: 6, p: { armL: { a: 90, b: 40 }, armR: { a: 30, b: 10 }, headTilt: 20 }, ease: easeOut },
  ]);
  return (
    <g transform={`translate(${sh} 0) ${camT(966, 590, kf(t, [[0, 1.75], [len, 1.9]]))}`}>
      <Rooftop t={t + 160} night moon={0} dim={0.25} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'shock']]) }} rimId="rimR" shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'shock']]) }} rimId="rimL" shadow={0.6} />
      <g transform={`translate(840 ${hipY(ROOF_FEET, 1.05) - 190}) scale(0.4) translate(-840 ${-(hipY(ROOF_FEET, 1.05) - 190)})`}>
        <FocusRings x={840} y={hipY(ROOF_FEET, 1.05) - 190} t={t - 3} r0={50} />
      </g>
    </g>
  );
};

// ---------- S4: the schematic: the Moon blinks out, its last light keeps crossing the gap (1.28 s) ----------
export const Earth: React.FC<{ x: number; y: number; r: number; t: number; id: string; tilt?: number; axis?: boolean; spin?: number }> = ({ x, y, r, t, id, tilt = 0, axis = false, spin = 0.5 }) => {
  const shift = (t * spin) % (r * 3.2);
  return (
    <g transform={`translate(${x} ${y}) rotate(${tilt})`}>
      <defs>
        <radialGradient id={`${id}g`} cx="35%" cy="30%" r="80%">
          <stop offset="0%" stopColor="#5B9BE0" />
          <stop offset="60%" stopColor="#2C63A8" />
          <stop offset="100%" stopColor="#14305E" />
        </radialGradient>
        <clipPath id={`${id}c`}>
          <circle r={r} />
        </clipPath>
      </defs>
      {axis ? <path d={`M 0 ${-r * 1.55} L 0 ${r * 1.55}`} stroke={SCH.line} strokeWidth={5} strokeDasharray="14 10" strokeLinecap="round" opacity={0.9} /> : null}
      <circle r={r} fill={`url(#${id}g)`} />
      <g clipPath={`url(#${id}c)`}>
        {[0, 1].map((k) => (
          <g key={k} transform={`translate(${-shift + k * r * 3.2} 0)`}>
            <path d={`M ${-r * 0.9} ${-r * 0.1} Q ${-r * 0.6} ${-r * 0.7} ${-r * 0.2} ${-r * 0.35} Q ${r * 0.1} ${-r * 0.1} ${-r * 0.15} ${r * 0.25} Q ${-r * 0.5} ${r * 0.5} ${-r * 0.8} ${r * 0.2} Z`} fill="#5FA066" />
            <path d={`M ${r * 0.5} ${-r * 0.5} Q ${r * 0.9} ${-r * 0.6} ${r * 1.1} ${-r * 0.1} Q ${r * 0.9} ${r * 0.35} ${r * 0.6} ${r * 0.1} Q ${r * 0.35} ${-r * 0.2} ${r * 0.5} ${-r * 0.5} Z`} fill="#4E8F5A" />
            <path d={`M ${-r * 0.1} ${r * 0.62} Q ${r * 0.2} ${r * 0.5} ${r * 0.45} ${r * 0.7} Q ${r * 0.2} ${r * 0.85} ${-r * 0.1} ${r * 0.62} Z`} fill="#5FA066" />
          </g>
        ))}
        <circle r={r} fill="none" stroke="#0A1630" strokeWidth={r * 0.35} opacity={0.35} />
      </g>
      <circle r={r} fill="none" stroke="#BFD8FF" strokeWidth={3} opacity={0.35} />
    </g>
  );
};

const MoonDot: React.FC<{ x: number; y: number; r: number; o?: number; ghost?: boolean }> = ({ x, y, r, o = 1, ghost = false }) => (
  <g opacity={o}>
    {ghost ? (
      <circle cx={x} cy={y} r={r} fill="none" stroke={SCH.dim} strokeWidth={4} strokeDasharray="10 8" />
    ) : (
      <g>
        <circle cx={x} cy={y} r={r * 2.8} fill="url(#kitMoonBloom)" />
        <circle cx={x} cy={y} r={r} fill={N.moon} />
        <circle cx={x - r * 0.3} cy={y - r * 0.2} r={r * 0.22} fill={N.moonShade} opacity={0.8} />
        <circle cx={x + r * 0.25} cy={y + r * 0.3} r={r * 0.16} fill={N.moonShade} opacity={0.8} />
      </g>
    )}
  </g>
);

export const S4: React.FC<ShotProps> = ({ t, len }) => {
  const EX = 430;
  const MX = 1500;
  const Y = 560;
  const off = 12; // the Moon blinks out here
  const run = clamp((t - off) / 100); // 0..1 over the 1.28 s
  const secs = 1.28 * run;
  const head = MX - (MX - EX - 110) * run; // the front of the light
  const gone = t >= off;
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len + 80, 1.07]])}) translate(-960 -540)`}>
      <Schematic t={t} id="sch4" />
      <Earth x={EX} y={Y} r={105} t={t} id="e4" />
      <SchLabel x={EX} y={Y + 190} t={t - 2} text="EARTH" size={34} color={SCH.dim} />
      <MoonDot x={MX} y={Y} r={42} o={gone ? 0 : 1} />
      {gone ? <MoonDot x={MX} y={Y} r={42} ghost /> : null}
      <SchLabel x={MX} y={Y + 120} t={t - 2} text="MOON" size={34} color={SCH.dim} />
      <DrawOn d={`M ${EX + 140} ${Y - 150} L ${MX - 70} ${Y - 150}`} t={t - 4} dur={10} color={SCH.dim} width={3} />
      <SchLabel x={(EX + MX) / 2} y={Y - 175} t={t - 8} text="384,400 km" size={38} color={SCH.dim} />
      {gone ? <circle cx={MX} cy={Y} r={42 + 150 * easeOut(clamp((t - off) / 10))} fill="none" stroke="#F1F3FF" strokeWidth={6 * (1 - clamp((t - off) / 10))} opacity={1 - clamp((t - off) / 10)} /> : null}
      {/* the light already on its way: a train of pulses, front first */}
      {gone
        ? Array.from({ length: 7 }).map((_, i) => {
            const x = head + i * 82;
            return x < MX + 6 && x > EX + 106 ? <circle key={i} cx={x} cy={Y} r={11 - i * 0.9} fill="#FFF3C8" opacity={1 - i * 0.1} style={{ filter: 'drop-shadow(0 0 12px #FFE9A8)' }} /> : null;
          })
        : null}
      {gone ? <path d={`M ${head} ${Y} L ${Math.min(MX, head + 7 * 82)} ${Y}`} stroke="#FFE9A8" strokeWidth={4} opacity={0.25} /> : null}
      {/* the stopwatch */}
      <SchLabel x={960} y={820} t={t - off} text="LIGHT STILL ARRIVING" size={34} color={SCH.dim} />
      <text x={960} y={930} textAnchor="middle" fontFamily={MONO} fontSize={110} fill={run >= 1 ? '#FFE27A' : SCH.live} style={{ filter: `drop-shadow(0 0 14px ${SCH.glow}66)` }} opacity={gone ? 1 : 0}>
        {secs.toFixed(2)} s
      </text>
    </g>
  );
};

// ---------- S5: close-up: Pip looks up and still sees the Moon ----------
export const S5: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 6.2 * (1 + 0.05 * clamp(t / len));
  const head = { x: 760, y: 760 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.45, headTilt: -10, look: 0.5, ...faceAt(t, [[0, 'neutral'], [8, 'happy']]) };
  const flick = Math.floor(t / 2) % 3 === 0 ? 0.55 : 1;
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-300 -440) scale(1.6)">
          <Rooftop t={t + 200} night moon={flick} moonX={1180} moonY={430} moonR={130} moonlight={1} low={150} />
        </g>
      </g>
      <circle cx={1400} cy={330} r={150} fill="none" stroke={ICE} strokeWidth={4} strokeDasharray="12 10" opacity={0.35 + 0.2 * Math.sin(t / 3)} />
      <rect width={1920} height={1080} fill="#04060E" opacity={0.2} />
      <Hero look={PIP} pose={pose} rimId="rimBlue" shadow={0} />
    </g>
  );
};

// ---------- S6: close-up: Mo, "That's real": the last light arrives, and the Moon is gone ----------
export const S6: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 6.0 * (1 + 0.05 * clamp(t / len));
  const head = { x: 1160, y: 760 };
  const out = t >= 20;
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: -0.45, headTilt: 10, look: -0.5, ...faceAt(t, [[0, 'worried'], [20, 'shock']]) };
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-640 -440) scale(1.6)">
          <Rooftop t={t + 260} night moon={out ? 0 : 1} moonX={900} moonY={400} moonR={130} moonlight={out ? 0 : 1} dim={out ? 0.3 : 0} low={150} />
        </g>
      </g>
      <rect width={1920} height={1080} fill="#04060E" opacity={out ? 0.38 : 0.2} />
      <Hero look={MO} pose={pose} rimId={out ? 'rimR' : 'rimBlueL'} shadow={0} />
    </g>
  );
};

// ---------- S7: wide: the night goes dark (the city's windows stay; the sky and the roof sink) ----------
export const S7: React.FC<ShotProps> = ({ t, len }) => {
  const dim = 0.1 + 0.6 * easeInOut(clamp(t / (len * 0.8)));
  const pip = { ...basePose, x: 820, y: hipY(ROOF_FEET, 0.62), scale: 0.62, yaw: 0.3, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } };
  const mo = { ...basePose, x: 950, y: hipY(ROOF_FEET + 6, 0.6), scale: 0.6, yaw: -0.3, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } };
  return (
    <g transform={camT(kf(t, [[0, 960], [len, 940]]), 545, kf(t, [[0, 1.0], [len, 1.1]]))}>
      <Rooftop t={t + 300} night moon={0} dim={dim} cityLit={1.6} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'worried']]) }} rimId="rimR" shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'worried']]) }} rimId="rimL" shadow={0.6} />
    </g>
  );
};

// ---------- S8: rooftops lose their silver ----------
const Houses: React.FC<{ silver: number; t: number }> = ({ silver, t }) => {
  const roofs = [
    [60, 640, 300, 150], [380, 600, 340, 190], [760, 660, 280, 140], [1060, 590, 360, 200], [1450, 640, 300, 160], [1770, 610, 330, 180],
  ];
  return (
    <g>
      {roofs.map(([x, y, w, h], i) => {
        const ridge = `M ${x - 20} ${y + h * 0.3} L ${x + w / 2} ${y - h * 0.35} L ${x + w + 20} ${y + h * 0.3}`;
        return (
          <g key={i}>
            <rect x={x} y={y + h * 0.3} width={w} height={600} fill="#0C1128" />
            <path d={`${ridge} Z`} fill="#10172F" />
            <rect x={x + w * 0.7} y={y - h * 0.5} width={26} height={h * 0.5} fill="#0C1128" />
            <path d={ridge} stroke={N.rim} strokeWidth={6} fill="none" strokeLinecap="round" opacity={silver * (0.7 + 0.3 * Math.sin(t / 5 + i))} style={{ filter: `drop-shadow(0 0 10px ${COOL})` }} />
            <path d={`M ${x + w * 0.7} ${y - h * 0.5} L ${x + w * 0.7 + 26} ${y - h * 0.5}`} stroke={N.rim} strokeWidth={5} opacity={silver} />
            {rnd(9, i) > 0.4 ? <rect x={x + w * 0.3} y={y + h * 0.6} width={34} height={44} fill="#FFC27A" opacity={0.7} /> : null}
          </g>
        );
      })}
    </g>
  );
};
export const S8: React.FC<ShotProps> = ({ t, len }) => {
  const silver = 1 - easeInOut(clamp((t - 8) / 30));
  return (
    <g transform={camT(kf(t, [[0, 900], [len, 1000]]), 560, kf(t, [[0, 1.0], [len, 1.12]]))}>
      <NightSky id="s8sky" horizonY={700} />
      <Stars seed={4} x0={-200} y0={-100} w={2400} h={600} t={t} n={80} o={0.6 + 0.3 * silver} />
      <circle cx={1300} cy={300} r={420} fill="url(#kitMoonBloom)" opacity={0.35 * silver} />
      <Houses silver={silver} t={t} />
      <rect x={-400} y={-400} width={2720} height={1900} fill="#02030A" opacity={0.5 * (1 - silver)} />
    </g>
  );
};

// ---------- S9: the park path: the Moon's pool on the path goes out, Pip's phone torch clicks on ----------
export const S9: React.FC<ShotProps> = ({ t, len }) => {
  const pool = 1 - easeInOut(clamp((t - 6) / 22));
  const torch = clamp((t - 30) / 3);
  const ph = t * 0.55;
  const px = 380 + t * 8.2;
  const ground = 900;
  const pip = walkPose(px, ph, ground, 1.0, { yaw: 1, ...faceAt(t, [[0, 'happy'], [26, 'worried']]) }, 1);
  const mo = walkPose(px - 250, ph + 1.4, ground + 6, 0.96, { yaw: 1, ...faceAt(t, [[0, 'happy'], [26, 'worried']]) }, 1);
  const hand = { x: px + 70, y: hipY(ground, 1) - 20 };
  return (
    <g transform={camT(kf(t, [[0, 700], [len, 940]]), 560, 1.15)}>
      <NightSky id="s9sky" horizonY={600} />
      <Stars seed={9} x0={-200} y0={-100} w={2400} h={560} t={t} n={70} o={0.8} />
      <circle cx={1240} cy={250} r={300} fill="url(#kitMoonBloom)" opacity={0.5 * pool} />
      <g opacity={pool > 0 ? 1 : 0}>
        <Moon x={1240} y={250} r={72} bloom={0.6} />
      </g>
      {/* far tree line, a lawn, the path */}
      <path d="M -300 640 Q 100 520 300 600 Q 520 500 720 610 Q 980 520 1240 620 Q 1500 500 1760 600 Q 2000 540 2300 640 L 2300 700 L -300 700 Z" fill="#0A1024" />
      <rect x={-300} y={620} width={2700} height={600} fill="#0D1530" />
      <path d="M -300 880 L 2300 860 L 2300 1000 L -300 1000 Z" fill="#161E3C" />
      <path d="M -300 980 L 2300 960 L 2300 1300 L -300 1300 Z" fill="#101732" />
      <ellipse cx={1050} cy={930} rx={900} ry={60} fill={COOL} opacity={0.2 * pool} filter="url(#blur16)" />
      {[260, 620, 1500, 1800].map((x, i) => (
        <g key={i}>
          <rect x={x - 12} y={560} width={24} height={300} fill="#070B1A" />
          <ellipse cx={x} cy={470} rx={130} ry={150} fill="#070B1A" />
        </g>
      ))}
      <Hero look={MO} pose={mo} rimId={pool > 0.4 ? 'rimBlue' : 'rimR'} shadow={0.5} />
      <Hero look={PIP} pose={pip} rimId={pool > 0.4 ? 'rimBlue' : 'rimR'} shadow={0.5} />
      {torch > 0 ? (
        <g opacity={torch}>
          <path d={`M ${hand.x} ${hand.y} L ${hand.x + 520} ${hand.y + 210} L ${hand.x + 560} ${hand.y - 20} Z`} fill="#FFF3C8" opacity={0.32} style={{ mixBlendMode: 'screen' }} />
          <circle cx={hand.x} cy={hand.y} r={10} fill="#FFFFFF" />
          <Glow x={hand.x} y={hand.y} r={90} o={0.8} />
        </g>
      ) : null}
      <rect x={-400} y={-400} width={2720} height={1900} fill="#02030A" opacity={0.45 * (1 - pool)} />
    </g>
  );
};

// ---------- S10: camping: a tent, a small fire, no Moon ----------
export const S10: React.FC<ShotProps> = ({ t, len }) => {
  const fl = 0.8 + 0.2 * Math.sin(t * 1.7) + 0.1 * Math.sin(t * 3.1);
  const pip = poseAt(t, [{ f: 0, p: { x: 1180, y: hipY(900, 0.8), scale: 0.8, yaw: -0.5, armL: { a: 20, b: 10 }, armR: { a: 80, b: 40 } } }, { f: 16, p: { headTilt: -8, look: -0.5 } }]);
  return (
    <g transform={camT(kf(t, [[0, 940], [len, 980]]), 600, kf(t, [[0, 1.05], [len, 1.18]]))}>
      <NightSky id="s10sky" horizonY={640} />
      <Stars seed={21} x0={-200} y0={-100} w={2400} h={640} t={t} n={110} o={0.9} />
      <path d="M -300 700 L 100 560 L 260 650 L 480 520 L 760 650 L 1100 560 L 1400 660 L 1700 540 L 2300 700 L 2300 800 L -300 800 Z" fill="#0A1028" />
      <rect x={-300} y={690} width={2700} height={600} fill="#0C1329" />
      <rect x={-300} y={860} width={2700} height={500} fill="#101834" />
      {/* the tent, lit from inside */}
      <g>
        <path d="M 360 900 L 620 520 L 880 900 Z" fill="#26325A" />
        <path d="M 620 520 L 880 900 L 700 900 Z" fill="#1D2748" />
        <path d="M 560 900 L 620 700 L 690 900 Z" fill="#FFB45E" opacity={0.9 * fl} />
        <Glow x={620} y={820} r={260} o={0.55 * fl} />
        <path d="M 620 520 L 620 470" stroke="#0C1329" strokeWidth={6} />
        <ellipse cx={620} cy={908} rx={300} ry={22} fill="#000" opacity={0.35} />
      </g>
      {/* the fire */}
      <g transform="translate(940 880)">
        <Glow x={0} y={-20} r={300} o={0.7 * fl} />
        <path d="M -60 20 L 60 0 M -60 0 L 60 20" stroke="#2A1A12" strokeWidth={16} strokeLinecap="round" />
        <path d={`M -34 0 Q -44 -50 -10 -${70 * fl} Q -6 -40 12 -${90 * fl} Q 40 -40 34 0 Z`} fill="#FF8A3D" />
        <path d={`M -18 0 Q -22 -26 0 -${44 * fl} Q 20 -24 18 0 Z`} fill="#FFE27A" />
        {[0, 1, 2, 3, 4].map((i) => (
          <circle key={i} cx={Math.sin(t / 6 + i * 2) * 30 + i * 6} cy={-90 - ((t * 2 + i * 22) % 130)} r={3} fill="#FFC27A" opacity={0.8 - ((t * 2 + i * 22) % 130) / 170} />
        ))}
      </g>
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'happy'], [16, 'worried']]) }} rimId="rimL" shadow={0.5} />
      <Foreground blur={10}>
        <path d="M 1500 1100 Q 1540 800 1700 760 Q 1660 900 1680 1100 Z" fill="#04060E" />
      </Foreground>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#02030A" opacity={0.25} />
    </g>
  );
};

// ---------- S11: pitch black: two eyes, a torch that flickers and dies ----------
export const S11: React.FC<ShotProps> = ({ t }) => {
  const look = Math.sin(t / 7) * 22;
  const blink = (t % 22) > 19 ? 0.15 : 1;
  const torch = t >= 6 && t < 18 ? (Math.floor(t / 2) % 2 ? 0.8 : 0.25) : t < 6 ? 0 : 0;
  return (
    <g transform={camT(960, 540, kf(t, [[0, 1.0], [34, 1.12]]))}>
      <rect x={-400} y={-400} width={2720} height={1900} fill="#010208" />
      {torch > 0 ? (
        <g opacity={torch}>
          <path d="M 1300 700 L 760 520 L 780 600 Z" fill="#FFF3C8" opacity={0.2} style={{ mixBlendMode: 'screen' }} />
          <circle cx={1300} cy={700} r={9} fill="#FFFFFF" />
          <Glow x={1300} y={700} r={80} o={0.8} />
        </g>
      ) : null}
      {[-1, 1].map((s) => (
        <g key={s} transform={`translate(${960 + s * 78} 480)`}>
          <ellipse rx={50} ry={60 * blink} fill="#F6EFE3" />
          <ellipse cx={look} cy={4} rx={20} ry={26 * blink} fill="#1D2033" />
          <circle cx={look - 6} cy={-6} r={6} fill="#fff" opacity={blink} />
        </g>
      ))}
    </g>
  );
};

// ---------- the beach (a small set built for this episode): sea, sand, a lighthouse, a pier. tide 0..1 is how far up the sand the water comes ----------
const SEA_Y = 520;
const shoreY = (tide: number) => 560 + 360 * tide;
const Beach: React.FC<{ t: number; id: string; tide: number; moon?: number }> = ({ t, id, tide, moon = 0 }) => {
  const sy = shoreY(tide);
  const waves = Array.from({ length: 7 }).map((_, k) => {
    const y = SEA_Y + 22 + k * ((sy - SEA_Y - 22) / 7);
    let d = `M -300 ${y}`;
    for (let x = -300; x <= 2300; x += 100) d += ` Q ${x + 50} ${y + Math.sin(t / 14 + x / 140 + k) * (3 + k * 1.6)} ${x + 100} ${y}`;
    return <path key={k} d={d} stroke="#9FC0FF" strokeWidth={2 + k * 0.5} fill="none" opacity={0.14 + k * 0.03} />;
  });
  let shore = `M -300 ${sy}`;
  for (let x = -300; x <= 2300; x += 60) shore += ` L ${x + 60} ${sy + Math.sin(t / 10 + x / 110) * 12}`;
  return (
    <g>
      <NightSky id={`${id}sky`} horizonY={SEA_Y} />
      <Stars seed={31} x0={-200} y0={-100} w={2400} h={SEA_Y} t={t} n={100} o={0.85} />
      {moon > 0 ? (
        <g opacity={moon}>
          <Moon x={1380} y={250} r={70} />
          <path d={`M 1380 ${SEA_Y} L 1380 ${sy}`} stroke="#E6EEFF" strokeWidth={90} opacity={0.12} filter="url(#blur16)" />
        </g>
      ) : null}
      <defs>
        <linearGradient id={`${id}sea`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1A2A5A" />
          <stop offset="100%" stopColor="#0C1634" />
        </linearGradient>
        <linearGradient id={`${id}sand`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#4A4466" />
          <stop offset="100%" stopColor="#1E1A34" />
        </linearGradient>
      </defs>
      <rect x={-400} y={SEA_Y} width={2800} height={700} fill={`url(#${id}sea)`} />
      {waves}
      <path d={`${shore} L 2300 1300 L -300 1300 Z`} fill={`url(#${id}sand)`} />
      <path d={shore} stroke="#DDE9FF" strokeWidth={6} fill="none" opacity={0.55} filter="url(#blur3)" />
      <path d={`${shore.replace(/^M -300 \S+/, `M -300 ${sy + 26}`)}`} stroke="#9FC0FF" strokeWidth={3} fill="none" opacity={0.25} transform="translate(0 26)" />
      {/* the lighthouse, with a beam that swings */}
      <g transform="translate(250 0)">
        <path d={`M -34 ${SEA_Y + 6} L -22 330 L 22 330 L 34 ${SEA_Y + 6} Z`} fill="#D8DCEA" />
        <path d={`M -30 ${SEA_Y - 80} L -27 ${SEA_Y - 140} L 27 ${SEA_Y - 140} L 30 ${SEA_Y - 80} Z`} fill="#B8323E" />
        <path d={`M -26 330 L 26 330 L 20 296 L -20 296 Z`} fill="#2A2F4A" />
        <rect x={-16} y={296} width={32} height={34} fill="#FFE9A8" />
        <path d="M -18 296 L 0 270 L 18 296 Z" fill="#B8323E" />
        <Glow x={0} y={312} r={150} o={0.7} />
        <path d={`M 0 312 L ${900 * Math.cos(t / 40)} ${312 - 80} L ${900 * Math.cos(t / 40)} ${312 + 90} Z`} fill="#FFF3C8" opacity={0.14} style={{ mixBlendMode: 'screen' }} />
      </g>
      {/* a pier on the right, posts into the water */}
      <g>
        <rect x={1340} y={SEA_Y + 70} width={700} height={22} fill="#1C2040" />
        {[1380, 1500, 1620, 1740, 1860, 1980].map((x) => (
          <rect key={x} x={x} y={SEA_Y + 92} width={16} height={Math.max(40, sy - SEA_Y - 40 + (x - 1380) * 0.0)} fill="#171A38" />
        ))}
        <Glow x={1360} y={SEA_Y + 60} r={90} o={0.45} />
      </g>
    </g>
  );
};

// ---------- S12: "Next, the oceans": wide beach, the tide breathing in and out ----------
export const S12: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camT(kf(t, [[0, 900], [len, 1010]]), 600, kf(t, [[0, 1.0], [len, 1.1]]))}>
    <Beach t={t} id="b12" tide={0.7 + 0.22 * Math.sin(t / 16)} moon={0} />
  </g>
);

// ---------- S13: the pull: Earth's oceans bulge toward the Moon ----------
export const S13: React.FC<ShotProps> = ({ t, len }) => {
  const draw = easeOut(clamp((t - 6) / 12));
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-960 -540)`}>
      <Schematic t={t + 50} id="sch13" />
      {/* the ocean's bulge: an ellipse stretched toward the Moon, round the Earth */}
      <ellipse cx={720} cy={540} rx={236 + 36 * draw} ry={232} fill="#2C63A8" opacity={0.45} />
      <ellipse cx={720} cy={540} rx={236 + 36 * draw} ry={232} fill="none" stroke={COOL} strokeWidth={4} strokeDasharray="12 10" opacity={0.7} />
      <Earth x={720} y={540} r={200} t={t} id="e13" />
      <MoonDot x={1560} y={540} r={58} />
      <SchLabel x={1560} y={650} t={t - 3} text="MOON" size={34} color={SCH.dim} />
      <Arrow x0={1470} y0={540} x1={980} y1={540} t={t - 4} dur={12} color={SCH.live} bend={0} />
      <SchLabel x={1230} y={494} t={t - 12} text="PULL" size={42} color={SCH.live} />
    </g>
  );
};

// ---------- S14: Moon's pull vs the Sun's: 2.2 to 1 ----------
export const S14: React.FC<ShotProps> = ({ t, len }) => {
  const bar = (x: number, h: number, c: string, p: number) => <rect x={x} y={860 - h * p} width={190} height={h * p} rx={10} fill={c} style={{ filter: `drop-shadow(0 0 16px ${c}88)` }} />;
  const g = easeOut(clamp((t - 6) / 26));
  const g2 = easeOut(clamp((t - 14) / 26));
  return (
    <g>
      <Schematic t={t + 90} id="sch14" />
      <path d="M 520 860 L 1400 860" stroke={SCH.line} strokeWidth={4} />
      {bar(640, 462, '#BFD8FF', g)}
      {bar(1000, 210, '#FFC25E', g2)}
      <MoonDot x={735} y={190} r={52} />
      <circle cx={1095} cy={190} r={52} fill="#FFC25E" style={{ filter: 'drop-shadow(0 0 20px #FFC25E)' }} />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <path key={i} d={`M 1095 190 L ${1095 + Math.cos(i * 0.785) * 90} ${190 + Math.sin(i * 0.785) * 90}`} stroke="#FFC25E" strokeWidth={5} strokeLinecap="round" opacity={0.7} transform={`rotate(${t * 0.8} 1095 190)`} />)}
      <SchLabel x={735} y={940} t={t - 6} text="MOON" size={34} color={SCH.dim} />
      <SchLabel x={1095} y={940} t={t - 14} text="SUN" size={34} color={SCH.dim} />
      <CountUp x={735} y={780 - 462 * g + 10} t={t - 6} to={2.2} dur={26} size={72} color="#E6EEFF" format={(v) => v.toFixed(1)} suffix=" x" />
      <CountUp x={1095} y={780 - 210 * g2 + 10} t={t - 14} to={1} dur={26} size={72} color="#FFC25E" format={(v) => v.toFixed(1)} suffix=" x" />
      <SchLabel x={1560} y={560} t={t - 34} text="TIDAL PULL" size={30} color={SCH.dim} />
      <SchLabel x={1560} y={618} t={t - 36} text="MORE THAN 2 TO 1" size={36} color={SCH.live} />
    </g>
  );
};

// ---------- S15: a pier piling and the sea: the water falls to less than half ----------
export const S15: React.FC<ShotProps> = ({ t, len }) => {
  const HIGH = 400;
  const LOW = 900;
  const newHigh = LOW - (LOW - HIGH) * 0.44;
  const level = kf(t, [[0, HIGH + 20], [16, HIGH], [24, HIGH], [58, newHigh]], easeInOut);
  const marks = Array.from({ length: 11 }).map((_, i) => HIGH + i * 50);
  let sea = `M -300 ${level}`;
  for (let x = -300; x <= 2300; x += 80) sea += ` Q ${x + 40} ${level + Math.sin(t / 9 + x / 110) * 8} ${x + 80} ${level}`;
  return (
    <g transform={camT(960, 560, kf(t, [[0, 1.0], [len, 1.05]]))}>
      <NightSky id="s15sky" horizonY={300} />
      <Stars seed={15} x0={-200} y0={-100} w={2400} h={400} t={t} n={50} o={0.8} />
      <rect x={-400} y={300} width={2800} height={400} fill="#14214A" />
      <path d={`${sea} L 2300 1400 L -300 1400 Z`} fill="#17306A" opacity={0.92} />
      <path d={sea} stroke="#BFD8FF" strokeWidth={5} fill="none" opacity={0.7} />
      {/* the piling */}
      <rect x={900} y={180} width={120} height={1200} fill="#23264A" />
      <rect x={900} y={180} width={14} height={1200} fill="#3A3F6E" />
      {marks.map((y, i) => <path key={i} d={`M 900 ${y} L ${i % 2 ? 950 : 975} ${y}`} stroke="#8E9AC4" strokeWidth={4} />)}
      {/* where high tide is now, and where it would reach */}
      <path d={`M 560 ${HIGH} L 1360 ${HIGH}`} stroke="#FFE27A" strokeWidth={5} strokeDasharray="18 12" />
      <path d={`M 560 ${newHigh} L 1360 ${newHigh}`} stroke="#FF8A3D" strokeWidth={5} strokeDasharray="18 12" opacity={clamp((t - 40) / 8)} />
      <g opacity={clamp((t - 44) / 10)}>
        <path d={`M 1230 ${HIGH + 10} L 1230 ${newHigh - 10}`} stroke={SCH.live} strokeWidth={6} />
        <path d={`M 1214 ${newHigh - 28} L 1230 ${newHigh - 6} L 1246 ${newHigh - 28}`} stroke={SCH.live} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
      <Tag x={420} y={HIGH - 20} t={t - 4} text="HIGH TIDE" w={220} />
      <Tag x={420} y={newHigh - 20} t={t - 46} text="NO MOON" w={220} mark="x" markT={6} />
    </g>
  );
};

// ---------- S16: the two of them at the water's edge, the sea far away ----------
export const S16: React.FC<ShotProps> = ({ t, len }) => {
  const ground = 930;
  const pip = poseAt(t, [{ f: 0, p: { x: 640, y: hipY(ground, 1.25), scale: 1.25, yaw: 0.5, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } }, { f: 10, p: { headTilt: 6, armR: { a: 40, b: 40 } } }]);
  const mo = poseAt(t, [{ f: 0, p: { x: 900, y: hipY(ground + 10, 1.2), scale: 1.2, yaw: 0.5, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } }, { f: 10, p: { armL: { a: 70, b: 20 }, headTilt: 4 } }]);
  return (
    <g transform={camT(kf(t, [[0, 820], [len, 880]]), 600, kf(t, [[0, 1.0], [len, 1.1]]))}>
      <Beach t={t + 40} id="b16" tide={0.3} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'worried']]) }} rimId="rimR" shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'shock']]) }} rimId="rimR" shadow={0.6} />
    </g>
  );
};

// ---------- S17: "the real trouble is slow": a lone Earth, the empty orbit, an hourglass ----------
export const S17: React.FC<ShotProps> = ({ t, len }) => {
  const sand = clamp(t / (len * 1.4));
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.08]])}) translate(-960 -540)`}>
      <Schematic t={t + 20} id="sch17" />
      <ellipse cx={620} cy={540} rx={420} ry={420} fill="none" stroke={SCH.dim} strokeWidth={3} strokeDasharray="8 14" opacity={0.8} />
      <Earth x={620} y={540} r={170} t={t} id="e17" spin={0.25} />
      {/* the hourglass */}
      <g transform="translate(1440 540)">
        <path d="M -110 -230 L 110 -230 M -110 230 L 110 230" stroke={SCH.line} strokeWidth={10} strokeLinecap="round" />
        <path d="M -90 -230 Q -90 -40 0 0 Q -90 40 -90 230 M 90 -230 Q 90 -40 0 0 Q 90 40 90 230" stroke={SCH.line} strokeWidth={7} fill="none" strokeLinecap="round" />
        <path d={`M -80 ${-215 + 150 * sand} Q -80 -60 0 -4 Q 80 -60 80 ${-215 + 150 * sand} Z`} fill={SCH.live} opacity={0.9} />
        <path d={`M 0 -4 L 0 ${200 - 120 * sand}`} stroke={SCH.live} strokeWidth={4} />
        <path d={`M -82 220 L 82 220 Q 60 ${220 - 130 * sand} 0 ${220 - 140 * sand} Q -60 ${220 - 130 * sand} -82 220 Z`} fill={SCH.live} opacity={0.9} />
      </g>
    </g>
  );
};

// ---------- S18 and S19: the tilt, held steady by the Moon: 22.1 to 24.5 degrees ----------
const MoonOrbit: React.FC<{ x: number; y: number; t: number; rx?: number; fade?: number }> = ({ x, y, t, rx = 400, fade = 1 }) => {
  const a = t / 30;
  return (
    <g>
      <ellipse cx={x} cy={y} rx={rx} ry={rx * 0.34} fill="none" stroke={SCH.dim} strokeWidth={3} strokeDasharray="8 12" opacity={0.8} />
      <MoonDot x={x + Math.cos(a) * rx} y={y + Math.sin(a) * rx * 0.34} r={34} o={fade} />
    </g>
  );
};
export const S18: React.FC<ShotProps> = ({ t, len }) => {
  const tilt = 23.4 + 1.1 * Math.sin(t / 9);
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-960 -540)`}>
      <Schematic t={t + 30} id="sch18" />
      <MoonOrbit x={760} y={540} t={t} />
      <Earth x={760} y={540} r={150} t={t} id="e18" tilt={tilt} axis />
      <path d="M 760 360 L 760 250" stroke={SCH.dim} strokeWidth={3} strokeDasharray="6 8" />
      <path d={`M 760 280 A 120 120 0 0 1 ${760 + Math.sin((tilt * Math.PI) / 180) * 120} ${540 - 540 + 280 + (120 - Math.cos((tilt * Math.PI) / 180) * 120)}`} stroke={SCH.live} strokeWidth={5} fill="none" strokeLinecap="round" />
      <text x={1360} y={520} textAnchor="middle" fontFamily={MONO} fontSize={130} fill={SCH.live} style={{ filter: `drop-shadow(0 0 14px ${SCH.glow}66)` }}>
        {tilt.toFixed(1)}°
      </text>
      <SchLabel x={1360} y={590} t={t - 6} text="EARTH'S TILT" size={36} color={SCH.dim} />
    </g>
  );
};

export const S19: React.FC<ShotProps> = ({ t, len }) => {
  const a0 = (22.1 * Math.PI) / 180;
  const a1 = (24.5 * Math.PI) / 180;
  const R = 520;
  const cx = 700;
  const cy = 900;
  const grow = easeOut(clamp((t - 6) / 16));
  const p = (a: number, r: number) => `${cx + Math.sin(a) * r} ${cy - Math.cos(a) * r}`;
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-960 -540)`}>
      <Schematic t={t + 60} id="sch19" />
      <path d={`M ${cx} ${cy} L ${cx} ${cy - R - 40}`} stroke={SCH.dim} strokeWidth={3} strokeDasharray="6 8" />
      <path d={`M ${cx} ${cy} L ${p(a0, R)} A ${R} ${R} 0 0 1 ${p(a0 + (a1 - a0) * grow, R)} Z`} fill={SCH.live} opacity={0.35} />
      <path d={`M ${cx} ${cy} L ${p(a0, R + 30)}`} stroke={SCH.line} strokeWidth={5} />
      <path d={`M ${cx} ${cy} L ${p(a0 + (a1 - a0) * grow, R + 30)}`} stroke={SCH.live} strokeWidth={5} />
      <circle cx={cx} cy={cy} r={16} fill={SCH.line} />
      <SchLabel x={cx + 330} y={cy - R - 54} t={t - 10} text="22.1° TO 24.5°" size={44} color={SCH.line} anchor="start" />
      <text x={1360} y={520} textAnchor="middle" fontFamily={MONO} fontSize={150} fill={SCH.live} style={{ filter: `drop-shadow(0 0 14px ${SCH.glow}66)` }} opacity={clamp((t - 16) / 6)}>
        {(2.4 * grow).toFixed(1)}°
      </text>
      <SchLabel x={1360} y={600} t={t - 20} text="THE WHOLE SWING" size={36} color={SCH.dim} />
    </g>
  );
};

// ---------- S20: the Moon slips off its orbit; the years count up; the tilt starts to creep ----------
export const S20: React.FC<ShotProps> = ({ t, len }) => {
  const leave = clamp((t - 6) / 24);
  const years = 10_000_000 * easeIn(clamp((t - 10) / (len - 14)));
  const tilt = 23.4 + 4 * clamp((t - 30) / 40) * Math.sin(t / 7);
  const a = t / 30;
  const mx = 760 + Math.cos(a) * (400 + 900 * leave * leave);
  const my = 540 + Math.sin(a) * 136 - 200 * leave;
  return (
    <g transform={`translate(960 540) scale(${kf(t, [[0, 1], [len, 1.06]])}) translate(-960 -540)`}>
      <Schematic t={t + 10} id="sch20" />
      <ellipse cx={760} cy={540} rx={400} ry={136} fill="none" stroke={SCH.dim} strokeWidth={3} strokeDasharray="8 12" opacity={0.8 * (1 - leave)} />
      <MoonDot x={mx} y={my} r={34} o={1 - leave} />
      <Earth x={760} y={540} r={150} t={t} id="e20" tilt={tilt} axis />
      <CountUp x={1380} y={520} t={t - 8} to={years} dur={1} size={92} color={SCH.live} format={() => Math.round(years).toLocaleString('en-US')} />
      <SchLabel x={1380} y={590} t={t - 12} text="YEARS" size={40} color={SCH.dim} />
    </g>
  );
};

// ---------- S21: the tilt swings wildly ----------
export const S21: React.FC<ShotProps> = ({ t, len }) => {
  const tilt = 45 + 40 * Math.sin(t / 8.5) * (0.7 + 0.3 * Math.sin(t / 23));
  const danger = clamp(Math.abs(tilt - 23.4) / 60);
  const sh = t > 20 ? Math.sin(t * 2.3) * 3 * danger : 0;
  return (
    <g transform={`translate(${sh} 0) translate(960 540) scale(${kf(t, [[0, 1], [len, 1.1]])}) translate(-960 -540)`}>
      <Schematic t={t + 40} id="sch21" />
      <Earth x={760} y={540} r={170} t={t} id="e21" tilt={tilt} axis />
      <path d="M 760 250 L 760 150" stroke={SCH.dim} strokeWidth={3} strokeDasharray="6 8" />
      <text x={1380} y={520} textAnchor="middle" fontFamily={MONO} fontSize={150} fill={danger > 0.5 ? '#FF5A6A' : SCH.live} style={{ filter: `drop-shadow(0 0 14px ${SCH.glow}66)` }}>
        {Math.abs(tilt).toFixed(0)}°
      </text>
      <SchLabel x={1380} y={600} t={t - 4} text="TILT: ANYTHING GOES" size={36} color={SCH.dim} />
    </g>
  );
};

// ---------- S22: the seasons race past on one hill ----------
const SEASONS = [
  { sky: ['#6FB5E8', '#BFE3F5'], hill: '#4E8F5A', leaf: '#4E9A55', sun: '#FFE7B3' },
  { sky: ['#C77B5A', '#F2C58A'], hill: '#9A7B3E', leaf: '#D8742F', sun: '#FFD29A' },
  { sky: ['#8C9AB5', '#D9E2EE'], hill: '#E6EEF6', leaf: '#F1F6FB', sun: '#F4F7FB' },
  { sky: ['#7FC3EE', '#D4EEF8'], hill: '#6AB070', leaf: '#7FC25E', sun: '#FFF1C2' },
];
export const S22: React.FC<ShotProps> = ({ t, len }) => {
  const k = Math.floor(t / 8) % 4;
  const S = SEASONS[k];
  const flash = t % 8 < 1;
  return (
    <g transform={camT(960, 540, kf(t, [[0, 1.0], [len, 1.1]]))}>
      <defs>
        <linearGradient id="s22sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={S.sky[0]} />
          <stop offset="100%" stopColor={S.sky[1]} />
        </linearGradient>
      </defs>
      <rect x={-400} y={-400} width={2720} height={1900} fill="url(#s22sky)" />
      <circle cx={1450} cy={260} r={90} fill={S.sun} style={{ filter: `drop-shadow(0 0 40px ${S.sun})` }} />
      <path d="M -300 760 Q 300 520 900 700 Q 1500 560 2300 740 L 2300 1300 L -300 1300 Z" fill={S.hill} />
      <path d="M -300 860 Q 500 760 1100 840 Q 1700 760 2300 860 L 2300 1300 L -300 1300 Z" fill={S.hill} opacity={0.8} />
      <rect x={930} y={500} width={60} height={320} fill="#4A3426" />
      <ellipse cx={960} cy={420} rx={250} ry={190} fill={S.leaf} />
      <ellipse cx={850} cy={470} rx={150} ry={110} fill={S.leaf} opacity={0.9} />
      {k === 2 ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => <circle key={i} cx={rnd(2, i) * 1920} cy={((t * 9 + rnd(3, i) * 1100) % 1100) - 20} r={5 + rnd(4, i) * 5} fill="#fff" opacity={0.9} />) : null}
      {k === 1 ? [0, 1, 2, 3, 4, 5, 6].map((i) => <ellipse key={i} cx={760 + rnd(5, i) * 400 + Math.sin(t / 5 + i) * 30} cy={((t * 6 + rnd(6, i) * 600) % 600) + 400} rx={14} ry={8} fill="#D8742F" />) : null}
      {flash ? <rect x={-400} y={-400} width={2720} height={1900} fill="#fff" opacity={0.35} /> : null}
    </g>
  );
};

// ---------- S23: close-up: Pip, worried, "That's real" ----------
export const S23: React.FC<ShotProps> = ({ t, len }) => {
  const sc = 6.4 * (1 + 0.04 * clamp(t / len));
  const head = { x: 960, y: 740 };
  const pose: Pose = { ...basePose, x: head.x, y: head.y - HEAD.y * sc, scale: sc, yaw: 0.1, look: 0.1, ...faceAt(t, [[0, 'worried']]) };
  return (
    <g>
      <g filter="url(#blur16)">
        <g transform="translate(-600 -560) scale(2)">
          <Rooftop t={t + 400} night moon={0} dim={0.35} low={160} />
        </g>
      </g>
      <rect width={1920} height={1080} fill="#03040C" opacity={0.25} />
      <Hero look={PIP} pose={pose} rimId="rimR" shadow={0} />
    </g>
  );
};

// ---------- S24: "So tonight, look up": the two of them from behind, and the Moon is back ----------
export const S24: React.FC<ShotProps> = ({ t, len }) => {
  const back = easeOut(clamp((t - 26) / 18));
  const pip = poseAt(t, [{ f: 0, p: { x: 820, y: hipY(ROOF_FEET, 1.0), scale: 1.0, yaw: 0.35, headTilt: 0, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } }, { f: 20, p: { headTilt: -18, look: 0.3 }, ease: easeOut }]);
  const mo = poseAt(t, [{ f: 0, p: { x: 1060, y: hipY(ROOF_FEET + 8, 0.96), scale: 0.96, yaw: -0.35, headTilt: 0, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } } }, { f: 20, p: { headTilt: 18, look: -0.3 }, ease: easeOut }]);
  return (
    <g transform={camT(960, 520, kf(t, [[0, 1.5], [len, 1.62]]))}>
      <Rooftop t={t + 500} night moon={back} moonX={1020} moonY={300} moonR={120} moonlight={back} dim={0.3 * (1 - back)} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'neutral'], [34, 'happy']]) }} rimId={back > 0.5 ? 'rimBlue' : 'rimR'} shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'neutral'], [34, 'happy']]) }} rimId={back > 0.5 ? 'rimBlueL' : 'rimL'} shadow={0.6} />
    </g>
  );
};

// ---------- S25: close-up on the Moon, glowing, a slow push-in ----------
export const S25: React.FC<ShotProps> = ({ t, len }) => (
  <g transform={camT(960, 540, kf(t, [[0, 1.0], [len, 1.18]]))}>
    <NightSky id="s25sky" horizonY={900} />
    <Stars seed={25} x0={-200} y0={-100} w={2400} h={1200} t={t} n={140} o={0.9} />
    <Moon x={960} y={540} r={300 + Math.sin(t / 20) * 4} bloom={1.1} />
    {[0, 1, 2].map((i) => <circle key={i} cx={960} cy={540} r={380 + i * 70 + ((t * 1.2) % 70)} fill="none" stroke={COOL} strokeWidth={2} opacity={0.14 - i * 0.04} />)}
  </g>
);

// ---------- S26: the last shot: wide, the two of them small under a glowing Moon; it fades to black ----------
export const S26: React.FC<ShotProps> = ({ t, len }) => {
  const pip = { ...basePose, x: 800, y: hipY(ROOF_FEET, 0.62), scale: 0.62, yaw: 0.55, headTilt: -14, look: 0.2, armL: { a: 14, b: 6 }, armR: { a: 14, b: 6 } };
  const mo = { ...basePose, x: 930, y: hipY(ROOF_FEET + 6, 0.6), scale: 0.6, yaw: 0.55, headTilt: -14, look: 0.2, armL: { a: 12, b: 4 }, armR: { a: 12, b: 4 } };
  const fade = clamp((t - (len - 14)) / 14);
  return (
    <g transform={camT(kf(t, [[0, 960], [len, 1030]]), kf(t, [[0, 540], [len, 520]]), kf(t, [[0, 1.0], [len, 1.12]]))}>
      <Rooftop t={t + 560} night moon={1} moonX={MOON_X} moonY={MOON_Y} moonR={112} moonlight={1} />
      <Hero look={PIP} pose={{ ...pip, ...faceAt(t, [[0, 'happy']]) }} rimId="rimBlue" shadow={0.6} />
      <Hero look={MO} pose={{ ...mo, ...faceAt(t, [[0, 'happy']]) }} rimId="rimBlue" shadow={0.6} />
      <rect x={-400} y={-400} width={2720} height={1900} fill="#02030A" opacity={fade} />
    </g>
  );
};

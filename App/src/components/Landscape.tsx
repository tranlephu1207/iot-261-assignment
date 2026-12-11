import { useId } from 'react';
import Svg, { Circle, Defs, G, LinearGradient, Path, Rect, Stop } from 'react-native-svg';

function Turbine({ x, y, scale }: { x: number; y: number; scale: number }) {
  return (
    <G transform={`translate(${x} ${y}) scale(${scale})`}>
      <Path d="M-1.2 0 L-3.2 92 H3.2 L1.2 0Z" fill="#DCEEFF" />
      {[18, 138, 258].map((angle) => (
        <Path
          key={angle}
          rotation={angle}
          fill="#FFFFFF"
          d="M0 1 Q-6.5 -18 0 -48 Q3 -47 2.8 -19 Z"
        />
      ))}
      <Circle r="4.2" fill="#FFFFFF" />
      <Circle r="1.8" fill="#136AE8" />
    </G>
  );
}

export function Landscape() {
  const uid = useId().replace(/[^a-zA-Z0-9]/g, '');
  const skyId = `sky${uid}`;
  const midId = `mid${uid}`;
  const frontId = `front${uid}`;

  return (
    <Svg width="100%" height="100%" viewBox="0 0 400 210" preserveAspectRatio="xMidYMid slice">
      <Defs>
        <LinearGradient id={skyId} x1="0%" y1="0%" x2="100%" y2="100%">
          <Stop offset="0%" stopColor="#0836A6" />
          <Stop offset="52%" stopColor="#1264E8" />
          <Stop offset="100%" stopColor="#1C9AF6" />
        </LinearGradient>
        <LinearGradient id={midId} x1="0%" y1="0%" x2="100%" y2="0%">
          <Stop offset="0%" stopColor="#0D4CC7" />
          <Stop offset="100%" stopColor="#1881EE" />
        </LinearGradient>
        <LinearGradient id={frontId} x1="0%" y1="0%" x2="100%" y2="0%">
          <Stop offset="0%" stopColor="#072D88" />
          <Stop offset="100%" stopColor="#0D4FBE" />
        </LinearGradient>
      </Defs>

      <Rect width="400" height="210" fill={`url(#${skyId})`} />

      <Circle
        cx="324"
        cy="54"
        r="54"
        fill="none"
        stroke="#36B2FF"
        strokeWidth="1.2"
        opacity="0.35"
      />
      <Circle cx="324" cy="54" r="82" fill="none" stroke="#36B2FF" strokeWidth="1" opacity="0.2" />

      <Path d="M0 152 Q72 114 156 142 T292 136 Q356 104 400 124V210H0Z" fill="#1676EC" />
      <Path d="M0 168 Q106 116 228 158 Q318 182 400 132V210H0Z" fill="#105ED8" />

      <Turbine x={246} y={118} scale={0.58} />
      <Turbine x={326} y={86} scale={1.04} />

      <Path d="M0 158 Q78 146 192 180 Q288 212 400 146V210H0Z" fill={`url(#${midId})`} />
      <Path d="M0 194 Q102 204 214 174 T400 184V210H0Z" fill={`url(#${frontId})`} />
      <Path d="M0 204 Q102 226 232 192 T400 204V210H0Z" fill="#052166" />
    </Svg>
  );
}

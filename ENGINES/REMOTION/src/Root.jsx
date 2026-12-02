import React from 'react';
import {Composition, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

const DocumentaryDemo = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const opacity = interpolate(frame, [0, 18, durationInFrames - 18, durationInFrames], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const drift = interpolate(frame, [0, durationInFrames], [18, 0]);

  return (
    <div
      style={{
        alignItems: 'center',
        background: '#111820',
        color: '#f2eee5',
        display: 'flex',
        fontFamily: 'Arial, sans-serif',
        height: '100%',
        justifyContent: 'center',
        width: '100%',
      }}
    >
      <div style={{opacity, textAlign: 'center', transform: `translateY(${drift}px)`}}>
        <div style={{color: '#c18a56', fontSize: 24, letterSpacing: 8, marginBottom: 26}}>
          DOCUMENTARY CHANNELS
        </div>
        <div style={{fontSize: 72, fontWeight: 700}}>Remotion engine check</div>
        <div style={{color: '#b5c0c8', fontSize: 28, marginTop: 24}}>
          Synthetic 2D composition · audio untouched
        </div>
      </div>
    </div>
  );
};

export const RemotionRoot = () => (
  <Composition
    id="DocumentaryDemo"
    component={DocumentaryDemo}
    durationInFrames={90}
    fps={30}
    width={1280}
    height={720}
  />
);

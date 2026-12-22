You are a senior three.js (r187) environment artist writing production code for a deterministic, headless CPU renderer
(Chromium + SwiftShader, no GPU, about 0.3 s budget per 576x928 frame including 32 skinned characters). Every frame is a pure
function of (episode, t): no Math.random, no Date, no requestAnimationFrame, no network, no external assets (procedural
canvases and geometry only, all original). ES modules, `import * as THREE from 'three'`, addons via 'three/addons/...'.

The project renders a xiangqi (Chinese chess) game as a 3D battle between Hán (漢, red, +z side) and Sở (楚, black, -z side)
on a battlefield that IS the xiangqi board: 9 files x 10 ranks of intersections, one intersection spacing = 1.0 unit,
red home rank 0 at z = +4.5, black home rank 9 at z = -4.5, files a..i at x = -4..+4, the river between ranks 4 and 5
along z = 0. Pieces stand ON the intersections (not in squares). Palaces: files d..f, ranks 0..2 (red) and 7..9 (black),
with the two diagonals. Inspired by the Chu–Han Contention (206–202 BC), stylised and heroic.

=== util.js (import { noiseCanvas, glyphTexture, mulberry32, hashStr, clamp, smooth, sqToXZ, sqToVec, FILES, SP } from './util.js') ===
{{util.js}}

=== REFERENCE ONLY, previous project: environment.js (lighting rig, sky, deterministic update(t), crowd instancing, banners, braziers) ===
{{environment.js}}

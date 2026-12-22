// V6 skeleton definitions (bind pose, metres, unit faces +z, its left side is +x).
// HUMANOID and HORSE_RIDER come from the owner's covua-clip V3.1 rig; the elephant, chariot and
// traction-trebuchet rigs are new for the Hán Sở battlefield.
import { HUMANOID, HORSE_RIDER } from './rig.js';
export { HUMANOID, HORSE_RIDER };

// Upper body + seated legs of a rider, hanging off a 'saddle' bone (same names as HORSE_RIDER's rider,
// so rider poses are shared between horse and elephant clips).
const SEATED = [
  ['hips', 'saddle', [0, 0.06, 0]],
  ['spine', 'hips', [0, 0.12, 0]],
  ['chest', 'spine', [0, 0.2, 0]],
  ['neck', 'chest', [0, 0.22, 0]],
  ['head', 'neck', [0, 0.1, 0]],
  ['shoulder.L', 'chest', [0.12, 0.17, 0]],
  ['upperarm.L', 'shoulder.L', [0.1, 0, 0]],
  ['forearm.L', 'upperarm.L', [0.02, -0.29, 0]],
  ['hand.L', 'forearm.L', [0, -0.26, 0]],
  ['shoulder.R', 'chest', [-0.12, 0.17, 0]],
  ['upperarm.R', 'shoulder.R', [-0.1, 0, 0]],
  ['forearm.R', 'upperarm.R', [-0.02, -0.29, 0]],
  ['hand.R', 'forearm.R', [0, -0.26, 0]],
  ['thigh.L', 'hips', [0.12, -0.02, 0]],
  ['shin.L', 'thigh.L', [0.12, -0.12, 0.3]],
  ['thigh.R', 'hips', [-0.12, -0.02, 0]],
  ['shin.R', 'thigh.R', [-0.12, -0.12, 0.3]],
  ['cape.1', 'chest', [0, 0.14, -0.15]],
  ['cape.2', 'cape.1', [0, -0.5, -0.03]],
];

// Standing humanoid chain below a parent bone: hips sit 0.95 m above the parent's floor height.
function standing(parent, hipsOffset) {
  return [
    ['hips', parent, hipsOffset],
    ['spine', 'hips', [0, 0.12, 0]],
    ['chest', 'spine', [0, 0.2, 0]],
    ['neck', 'chest', [0, 0.22, 0]],
    ['head', 'neck', [0, 0.1, 0]],
    ['shoulder.L', 'chest', [0.12, 0.17, 0]],
    ['upperarm.L', 'shoulder.L', [0.1, 0, 0]],
    ['forearm.L', 'upperarm.L', [0.02, -0.29, 0]],
    ['hand.L', 'forearm.L', [0, -0.26, 0]],
    ['shoulder.R', 'chest', [-0.12, 0.17, 0]],
    ['upperarm.R', 'shoulder.R', [-0.1, 0, 0]],
    ['forearm.R', 'upperarm.R', [-0.02, -0.29, 0]],
    ['hand.R', 'forearm.R', [0, -0.26, 0]],
    ['thigh.L', 'hips', [0.1, -0.04, 0]],
    ['shin.L', 'thigh.L', [0, -0.43, 0]],
    ['foot.L', 'shin.L', [0, -0.44, 0]],
    ['thigh.R', 'hips', [-0.1, -0.04, 0]],
    ['shin.R', 'thigh.R', [0, -0.43, 0]],
    ['foot.R', 'shin.R', [0, -0.44, 0]],
    ['cape.1', 'chest', [0, 0.14, -0.15]],
    ['cape.2', 'cape.1', [0, -0.55, -0.03]],
  ];
}

// War elephant (Tượng) with a mahout on its neck and a small banner howdah on its back.
// Barrel centre 1.45 m; legs: upper 1.15 -> 0.55, lower 0.55 -> ground. Trunk tip ~0.35 m above ground.
export const ELEPHANT_RIDER = [
  ['root', null, [0, 0, 0]],
  ['ele.body', 'root', [0, 1.45, 0]],
  ['ele.head', 'ele.body', [0, 0.3, 0.95]],
  ['trunk.1', 'ele.head', [0, -0.3, 0.32]],
  ['trunk.2', 'trunk.1', [0, -0.38, 0.04]],
  ['trunk.3', 'trunk.2', [0, -0.34, 0.0]],
  ['ear.L', 'ele.head', [0.3, 0.08, -0.12]],
  ['ear.R', 'ele.head', [-0.3, 0.08, -0.12]],
  ['ele.tail', 'ele.body', [0, 0.05, -0.95]],
  ['eleg.FL.u', 'ele.body', [0.34, -0.3, 0.6]], ['eleg.FL.l', 'eleg.FL.u', [0, -0.6, 0]],
  ['eleg.FR.u', 'ele.body', [-0.34, -0.3, 0.6]], ['eleg.FR.l', 'eleg.FR.u', [0, -0.6, 0]],
  ['eleg.BL.u', 'ele.body', [0.34, -0.3, -0.62]], ['eleg.BL.l', 'eleg.BL.u', [0, -0.6, 0]],
  ['eleg.BR.u', 'ele.body', [-0.34, -0.3, -0.62]], ['eleg.BR.l', 'eleg.BR.u', [0, -0.6, 0]],
  ['howdah', 'ele.body', [0, 0.62, -0.2]],
  ['saddle', 'ele.body', [0, 0.55, 0.5]],
  ...SEATED,
];

// War chariot (Xe): two-wheeled car (wheel radius 0.6, axle 0.62 m), pole, a pair of horses (h1 left, h2 right),
// a standing halberdier (standard humanoid names, hips 0.95 m above the car floor) and a kneeling driver.
function horseChain(p, x) {
  return [
    [p + '.body', 'root', [x, 1.02, 0.95]],
    [p + '.neck', p + '.body', [0, 0.16, 0.48]],
    [p + '.head', p + '.neck', [0, 0.42, 0.2]],
    [p + '.tail', p + '.body', [0, 0.08, -0.62]],
    [p + '.FL.u', p + '.body', [0.13, -0.1, 0.42]], [p + '.FL.l', p + '.FL.u', [0, -0.46, 0]],
    [p + '.FR.u', p + '.body', [-0.13, -0.1, 0.42]], [p + '.FR.l', p + '.FR.u', [0, -0.46, 0]],
    [p + '.BL.u', p + '.body', [0.13, -0.08, -0.48]], [p + '.BL.l', p + '.BL.u', [0, -0.46, 0]],
    [p + '.BR.u', p + '.body', [-0.13, -0.08, -0.48]], [p + '.BR.l', p + '.BR.u', [0, -0.46, 0]],
  ];
}
export const CHARIOT = [
  ['root', null, [0, 0, 0]],
  ['car', 'root', [0, 0.62, -0.35]],
  ['wheel.L', 'car', [0.62, 0.0, 0.0]],
  ['wheel.R', 'car', [-0.62, 0.0, 0.0]],
  ['pole', 'car', [0, 0.25, 0.55]],
  ...horseChain('h1', 0.26),
  ...horseChain('h2', -0.26),
  ...standing('car', [0.14, 0.95, -0.12]),
  ['drv', 'car', [-0.16, 0.0, 0.22]],
  ['drv.body', 'drv', [0, 0.45, 0]],
  ['drv.head', 'drv.body', [0, 0.38, 0.02]],
  ['drv.arms', 'drv.body', [0, 0.28, 0.06]],
];

// Traction trebuchet (Pháo, 砲): wheeled chassis, A-frame pivot 1.7 m high, throwing beam along z in bind
// pose (short end +0.55 with pull ropes, long end -1.25 with the sling), a standing gunner-officer at the
// back-left (standard humanoid names) and two rope pullers at the front sides.
export const TREBUCHET = [
  ['root', null, [0, 0, 0]],
  ['frame', 'root', [0, 0.25, 0]],
  ['wheel.FL', 'frame', [0.42, -0.07, 0.42]], ['wheel.FR', 'frame', [-0.42, -0.07, 0.42]],
  ['wheel.BL', 'frame', [0.42, -0.07, -0.42]], ['wheel.BR', 'frame', [-0.42, -0.07, -0.42]],
  ['axle', 'frame', [0, 1.45, 0]],
  ['arm', 'axle', [0, 0, 0]],
  ['sling', 'arm', [0, 0, -1.25]],
  ...standing('frame', [-0.62, 0.75, -0.5]),
  ['c1', 'frame', [0.58, -0.25, 0.62]], ['c1.body', 'c1', [0, 0.95, 0]], ['c1.head', 'c1.body', [0, 0.42, 0]], ['c1.arms', 'c1.body', [0, 0.3, 0.05]],
  ['c2', 'frame', [-0.58, -0.25, 0.62]], ['c2.body', 'c2', [0, 0.95, 0]], ['c2.head', 'c2.body', [0, 0.42, 0]], ['c2.arms', 'c2.body', [0, 0.3, 0.05]],
];

export const RIG_OF = { k: 'human', a: 'human', p: 'human', n: 'horse', b: 'elephant', r: 'chariot', c: 'trebuchet' };
export const RIGS = { human: HUMANOID, horse: HORSE_RIDER, elephant: ELEPHANT_RIDER, chariot: CHARIOT, trebuchet: TREBUCHET };

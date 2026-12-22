Write the complete file `clips6.js` (V6 animation library). Output exactly one ```js code block with the whole file and nothing else.

Use the same clip format, sampling and pose application as the reference clips.js: a clip =
{ name, duration, loop, impact?, keys: [[t, {bone:[rx,ry,rz]}, {bone:[dx,dy,dz]}?], ...] }, rotations are Euler XYZ
radians added on top of a per-type STANCE; offsets are added to the bone's rest position (metres, model space).
Conventions as in the reference (unit faces +z; arm forward = negative x on upperarm; elbow flex = negative x on forearm;
spine lean forward = positive x; left arm outward = +z rot, right arm outward = -z rot). For the trebuchet beam: rotation
about x of bone 'arm'; a NEGATIVE x angle lowers the long (sling) end at -z, a positive angle swings it up and over to
the front. Rest stance of 'arm' = [-0.62, 0, 0]. Wheel bones (wheel.*) are spun by the caller from distance travelled:
never animate wheel rotation in clips.

Exports (exact names):
- `export const STANCE = { k:{...}, a:{...}, b:{...}, n:{...}, r:{...}, c:{...}, p:{...} }` (bind-pose corrections: weapons
  held ready, elephant trunk curled slightly forward, chariot halberdier holding his ji upright, trebuchet arm at rest).
- `export const CLIPS = { k:{...}, a:{...}, b:{...}, n:{...}, r:{...}, c:{...}, p:{...} }` where every type has AT LEAST these
  clips: spawn (unit rises/settles in 0.8 s: offsets on 'hips' or the rig's root-most moving bone, ends at rest),
  idle (loop, breathing: chest/head, cape, ears/trunk/tail for animals), ready (loop, weight forward, weapon raised),
  walk (loop), run (loop), turn (0.6 s pivot-in-place body twist; the caller rotates the object), attack_1 ... attack_N
  (N = 4 for k, a, n, r; 3 for b and c; 5 for p; each with `impact` = normalized hit time between 0.4 and 0.65, all
  distinct and readable: e.g. p: thrust, overhead thrust, sweep, shield bash + stab, charge-lunge; k: diagonal cut,
  thrust, spinning cut, two-handed overhead; a: ji hook pull, ji thrust, shield bash, sweep; n: lance charge, side cut,
  rear-and-strike, ride-by sweep; b: trunk swipe, rear up and stomp, tusk charge; r: horses rear + halberd sweep,
  halberd thrust over the horses, charge (horses gallop in place, halberd low), double sweep; c: full throw (beam from
  -0.62 to about +1.9 rad with crew pulling down hard at the impact moment = release), quick shot, heavy throw with
  anticipation), block (0.7 s: shield/weapon raised, braced), hit (0.6 s recoil), defeat (1.4 s: kneel/collapse to the
  ground and stay down, NO gore; animals kneel, chariot horses kneel and the warrior slumps, trebuchet beam drops to the
  ground and crew kneel), victory (1.4 s: weapon raised, animals trumpet/rear), alert (loop: braced, head turning, used
  when the commander is in check), cheer (1.0 s, arms up, for the winning army at mate).
- `export function clipFor(type, name)` returning the clip (fallback idle; 'attack' alone = attack_1).
- `export function attackNames(type)` listing that type's attack clip names in order.
- `export function samplePose(clip, t)`, `export function blendPose(p, q, w)`, `export function applyPose(unit, pose)`
  (unit has .type, .bones and .rest like the reference; STANCE[unit.type] applies), `export function toAnimationClip(clip, type)`.

Bones per type (from rigs6.js): k, a, p = HUMANOID; n = HORSE_RIDER (horse.* bones, leg.FL.u..., saddle and seated rider
bones); b = ELEPHANT_RIDER (ele.body, ele.head, trunk.1-3, ear.L/R, ele.tail, eleg.FL/FR/BL/BR .u/.l, howdah, saddle,
seated rider bones); r = CHARIOT (car, wheel.L/R, pole, h1.* and h2.* horse chains with .body .neck .head .tail and
.FL/.FR/.BL/.BR .u/.l, standing humanoid bones for the halberdier, drv, drv.body, drv.head, drv.arms);
c = TREBUCHET (frame, wheel.*, axle, arm, sling, standing humanoid gunner bones, c1/c1.body/c1.head/c1.arms and c2.*).
Animal gaits: elephant walk = slow lateral sequence (both legs on one side move nearly together), body sway, trunk swing,
ears flap; chariot horses gallop like the reference gallop with h2 offset in phase by 0.15 of the cycle; trebuchet walk =
crew leaning forward pushing, gunner walking, beam slightly bobbing. Keep every clip continuous at its ends (loops start =
end), amplitudes plausible, nothing passing through the ground. Write the complete file without TODOs.

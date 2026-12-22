Write the complete file `units.js` (V6 Hán Sở unit library). Output exactly one ```js code block with the whole file and nothing else.

Exports (exact names):
- `export const UNIT_TYPES = ['k','a','b','n','r','c','p']` (FEN letters: k commander 帥/將, a guard 仕/士, b war elephant 相/象,
  n cavalry 傌/馬, r war chariot 俥/車, c traction trebuchet 炮/砲, p spear infantry 兵/卒).
- `export const SIDES = { r: {...}, b: {...} }` palettes. Red = Hán: vermilion lacquer 0xb8321f-ish, bronze 0xb07a3a metal,
  gold trim, ivory/cream cloth, dark red-brown leather, banners red with gold. Black = Sở: blued dark steel 0x3a4250 metal,
  bright silver trim 0xc9d0da, indigo cloth 0x27306a, near-black lacquer, cold blue-white glow. The two sides must be
  distinguishable at 480p in silhouette and value, not only hue: red side = warm, lighter armour plates; black side =
  dark plates with bright silver edges.
- `export const UNIT_NAMES = { k: { vi:'Tướng', en:'Commander', zh: { r:'帥', b:'將' } }, ... }` for all 7 types (vi names:
  Tướng, Sĩ, Tượng, Mã, Xe, Pháo, Tốt; zh red/black: 帥/將, 仕/士, 相/象, 傌/馬, 俥/車, 炮/砲, 兵/卒).
- `export const UNIT_HEIGHT = { k: 1.0, a: 0.9, b: 1.18, n: 1.06, r: 1.0, c: 1.0, p: 0.82 }` on-board heights (one board
  intersection spacing = 1.0). FOOTPRINT after scaling (must hold, design proportions so it does): humans and horse radius
  <= 0.42; elephant, chariot (with horses) and trebuchet overall length <= 1.12 and width <= 0.85 along/around the unit's
  own z axis. Use one uniform scale per type = UNIT_HEIGHT / MODEL_HEIGHT (export MODEL_HEIGHT too).
- `export function makeMaterials(side)` and `export const SLOTS = [...]` (slot names used by the builders).
- `export function buildUnit(type, side, { lods = true } = {})` returning
  `{ object, holder, skeleton, bones, rest, meshes, materials, stats, scale, type, side, height, rig, anchors }` exactly like
  the reference buildCharacter, with: rig = RIG_OF[type]; skeleton from RIGS[rig] (rigs6.js; do not change bone names or
  offsets); three LODs (detail 1.0 / 0.55 / 0.32 at distances 0 / 9 / 18) on THREE.LOD; holder uniform scale; `anchors` =
  { weapon: [boneName, [x,y,z]] (tip of the main weapon in that bone's bind-space), head: [bone,[...]],
    projectile: ['sling',[0,-0.1,0]] for c only, chest: [bone,[...]] } so the FX code can find impact points.
- Also `export function buildProjectile(side)` returning a small THREE.Mesh (stone ball wrapped in rope, ~0.12 board units
  diameter after the caller adds it to the scene; geometry already at board scale) and
  `export function buildBannerTexture(type, side)` (canvas glyph texture of the piece's Chinese character, via glyphTexture,
  red: gold glyph on vermilion; black: silver glyph on indigo).

Designs (14 prototypes = 7 types x 2 sides; each side needs its own details, not just colours: different helmet shape,
crest, shield shape/emblem and one weapon variant):
1. k Commander: tallest human, ornate long lamellar coat to the knees over a robe, broad shoulder guards (layered plates),
   cape, helmet with tall plume/tassel (red: rounded bronze helmet + red tassel; black: flared steel helmet + black-and-silver
   pheasant feathers, a Chu motif), jian sword in right hand, a command banner pole on the back with a square flag carrying
   帥 (red) or 將 (black) via buildBannerTexture. Stern face with moustache/beard (use faceGeometry, beard as geometry).
2. a Guard (palace bodyguard): heavy lamellar, ji halberd (spear tip + crescent side blade) in right hand, shield on left
   forearm (red: round lacquered shield with gold sun disc; black: tall rectangular shield with silver phoenix-like
   chevrons). Helmet with neck guard.
3. p Spear infantry: lighter armour vest of lamellae over a knee-length robe, puttees, cloth headwrap with topknot
   (red) or simple conical iron cap (black), long qiang spear (red) / mao spear with a small pennant (black), small shield
   on the back. Youngest, leanest build.
4. n Cavalry: rider on a horse (HORSE_RIDER rig: imitate the reference horse construction quality: body/head/legs from
   sculpt.js), quilted horse cloth (not Roman barding) with side tassels, saddle, rider in lamellar with a lance-length ji
   (red) or a curved dao + spear (black), helmet with streamers.
5. b War elephant: ELEPHANT_RIDER rig. Sculpted elephant (wrinkled grey hide: use a displaced sphere/ellipsoid body, domed
   head, big ears on ear.L/R bones, segmented trunk skinned across trunk.1..3 with smooth weights, curved ivory tusks
   with metal caps, thick column legs on eleg.*), a decorated head plate and a back cloth in side colours, a small
   wooden howdah frame on 'howdah' with a banner (side glyph 相/象), mahout seated on 'saddle' holding a goad.
6. r War chariot: CHARIOT rig. Two-wheeled box car with high spoked wheels (spokes as thin boxes, rim torus, hub) on
   wheel.L/R (wheels must rotate about the bone's local x axis cleanly: model each wheel centred on its bone), canopy umbrella
   pole optional, yoke and pole to two horses (h1, h2 chains: smaller simplified horses built like the reference horse
   but sized to the chain offsets, legs on the .u/.l bones), standing halberdier (standard humanoid names) with a long ji
   and armour, kneeling driver on drv.* holding reins (thin lines to the horses' heads are optional).
7. c Traction trebuchet (砲): TREBUCHET rig. Wheeled timber chassis (4 wheels on wheel.* bones, same rotation rule),
   two A-frames meeting at 'axle', a throwing beam on 'arm' lying along z in bind pose (short end +0.55 with 4-6 pull
   ropes hanging down, long end -1.25), a sling pouch hanging from 'sling' holding a stone, a standing gunner-officer
   (standard humanoid names) with a command flag, two rope pullers on c1.* / c2.* (simple robed bodies, heads with caps,
   arms reaching up to the ropes). Rest pose of the beam is set by clips, not geometry.

Every unit stands on a low team pedestal (like the reference baseDisc but octagonal, lacquer + glow ring), radius
<= 0.42 board units for humans/horse and an oval for the big units, so occupancy is readable from any camera.
Keep the total budget: LOD0 under 22k triangles for humans, 30k for horse, 40k for elephant/chariot/trebuchet.
Materials: MeshStandardMaterial/MeshPhysicalMaterial with procedural canvases (lacquer, hammered metal, weave, hide
wrinkles), alphaHash true on all (the caller fades units by material.opacity), glow slot emissive.
Code quality: deterministic, no console logs, helper functions for lamellar plates (e.g. a function that wraps rows of
small boxes around a lathe profile or skins rows of plates as one merged geometry), helmets, robes, weapons, shields,
faces. Write the complete file; do not leave TODOs or placeholders.

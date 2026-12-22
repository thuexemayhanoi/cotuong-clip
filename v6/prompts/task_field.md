Write the complete file `battlefield.js`. Output exactly one ```js code block with the whole file and nothing else.

Exports (exact names):
- `export const BATTLEFIELDS = { hanso: { name:'Hán Sở Tranh Hùng', exposure, ... } }` (one theme now; keep the structure
  data-driven so 'tamquoc' and 'chienquoc' themes can be added later by palette/props).
- `export function buildBattlefield(scene, renderer, name = 'hanso', opts = {})` returning
  `{ group, def, update(t), sun, setMarkers(list), riverZ: 0, bounds }` where:
  * update(t) animates deterministically from t only: river water (vertex or uv scroll), banners/flags waving (vertex
    shader-free: update geometry positions or use bones-free cloth via position attribute), brazier flames and smoke,
    drifting dust motes, distant army spear sway.
  * setMarkers(list): list of { sq:'e4', kind:'from'|'to'|'path'|'check'|'threat'|'ghost'|'mate', opacity:0..1 } drawn as
    flat glowing ground decals on intersections (pooled meshes, up to 24, reused per frame: kind colours: from = pale gold
    ring, to = bright gold ring + inner disc, path = small gold dots, check = pulsing red ring, threat = orange ring,
    ghost = cool cyan ring (variation lines), mate = deep red double ring). Hidden when opacity is 0.
- Ground: the 9x10 playing field is a rammed-earth and stone parade ground (procedural canvas: earth, pebbles, worn
  paths) with the board grid inlaid as slightly raised dark stone lines (lines 0.035 wide) along files and ranks, broken
  by the river (vertical lines stop at the river except the two edge files, as on a real xiangqi board); intersection
  studs; palace diagonals; small cross markers at the cannon and soldier starting points (b2,h2,b7,h7 and a3,c3,e3,g3,i3,
  a6,c6,e6,g6,i6). The 9x10 area must stay readable from low camera angles: the line colour contrasts with the earth.
- River (between ranks 4 and 5, |z| < 0.5): shallow water channel with low stone banks, gentle animated ripples, a few
  stepping stones that do not cover the grid intersections. Carved stone tablets on each bank facing the players:
  "楚 河" on the black half and "漢 界" on the red half (glyphTexture or a canvas with Noto Serif CJK), as on a xiangqi board.
- Surroundings outside the field (|x| > 4.6 or |z| > 5.0), framed for a narrow vertical camera: Hán camp behind red
  (+z): red tents with gold trim, red banners with 漢, war drums on stands, palisade; Sở camp behind black (-z): dark indigo
  tents, black banners with silver 楚, palisade; along both long sides (x = ±6..±9): rows of distant soldiers as
  InstancedMesh (low-poly silhouettes with spears, side colours, 300-600 instances total), weapon racks, braziers.
  Background: layered hills and mountains (low-poly, atmospheric perspective), a fortified gate tower far behind each camp,
  warm late-afternoon sky gradient (canvas sky dome) with a low sun and soft haze (scene.fog). No buildings closer than 1.2
  units to the field edge. Nothing may stand on the playing area except the river, studs and markers.
- Lighting: hemisphere light + one directional sun with a 2048 shadow map whose frustum covers the 9x10 field tightly
  (shadow bias tuned, PCF), a cool fill light from the other side, a subtle rim light so dark (black side) armour still
  reads. Return `sun` so the caller can tweak it. Provide an environment map for metals via PMREMGenerator from a small
  procedural scene or RoomEnvironment-like canvas (no external HDR).
- Performance: merge static geometry per material, InstancedMesh for repeated props, total static triangles under
  250k, at most ~60 draw calls for the environment, no per-frame allocation in update(t).
Write the complete file without TODOs or placeholders.

import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {buildUnit, buildProjectile} from '/battle/js/units.js'
import {clipFor, blendPose, applyPose, samplePose, attackNames} from '/battle/js/clips6.js'
import {cue, clamp, ramp} from './motion.mjs'
import {field, overlay} from './valley.mjs'

const W=560,H=912, V=(...p)=>new T.Vector3(...p)
const renderer=new T.WebGLRenderer({alpha:true,antialias:false,preserveDrawingBuffer:true})
renderer.setSize(W,H)
renderer.toneMapping=T.ACESFilmicToneMapping
renderer.toneMappingExposure=.87
const output=document.createElement('canvas')
output.width=W; output.height=H
const g=output.getContext('2d',{alpha:false,willReadFrequently:true})
const camera=new T.PerspectiveCamera(36,W/H,.04,60)
const scene=new T.Scene()
const env=new T.PMREMGenerator(renderer)
scene.environment=env.fromScene(new RoomEnvironment(),.08).texture
scene.environmentIntensity=.195
const key=new T.DirectionalLight(0xffe2bb,2.3), rim=new T.DirectionalLight(0xffce7a,4.4)
key.position.set(-4,6,4); rim.position.set(3,3,-4)
scene.add(key,rim,new T.HemisphereLight(0xd3eeff,0xe1b28a,.78))
const pool=new Map()
const rock=buildProjectile('r')
scene.add(rock)
function actor(id,role){
  const k=id.slice(0,2)+role
  if(!pool.has(k)){
    const u=buildUnit(id[1],id[0],{lods:false,cinema:true})
    const red=id[0]==='r'
    u.materials.cloth.color.set(red?0xc82311:0x123d88)
    u.materials.cape.color.set(red?0xad1010:0x142a60)
    u.materials.lacquer.color.set(red?0xc21c0b:0x194c92)
    u.materials.primary.metalness=.76
    u.materials.skin.color.set(0xd59972)
    u.bones.head.scale.setScalar(1.09)
    scene.add(u.object)
    pool.set(k,u)
  }
  const u=pool.get(k)
  u.object.visible=true
  return u
}
function pose(u,name,t){
  const clip=clipFor(u.type,name)
  return samplePose(clip,clip.duration*(clip.loop?t:clamp(t)))
}
// Inverse cinématique sagittale. Ancrage en phase d'appui puis retour en arc.
function plant(u,dist,weight){
  if(!'kap'.includes(u.type)||weight<=0)return
  const b=u.bones
  b.hips.position.y-=.047*weight
  for(const side of ['L','R']){
    const cycle=(dist/.91+(side==='L'?0:.5))%1
    const lift=Math.max(0,-Math.sin(cycle*Math.PI*2))
    const z=cycle<.5 ? .2275-.91*cycle : -.2275+.455*ramp(cycle,.5,1)
    const y=b.hips.position.y-.13-.135*lift
    const knee=Math.acos(T.MathUtils.clamp((y*y+z*z-.43**2-.44**2)/(.86*.44),-1,1))
    const hip=-Math.atan2(z,y)-Math.atan2(.44*Math.sin(knee),.43+.44*Math.cos(knee))
    for(const [part,angle] of [['thigh',hip],['shin',knee],['foot',-hip-knee]]){
      const joint=b[part+'.'+side]
      joint.rotation.x+=(angle-joint.rotation.x)*weight
    }
  }
}
const width={k:.20,a:.20,p:.19,n:.47,b:.58,c:.48,r:.65}
const project=v=>{const p=v.clone().project(camera);return [(1+p.x)*W/2,(1-p.y)*H/2]}
const head=u=>u.bones.head.getWorldPosition(V())
const mix=T.MathUtils.lerp
export function render(e,i){
  for(const u of pool.values())u.object.visible=false
  const a=actor(e.id,0), b=e.victim&&actor(e.victim,1), s=e.screenId&&actor(e.screenId,2)
  const c=cue(e,i), {cannon,age,frame,hit,flight,end,variant,replay}=c
  const time=i/30
  const act=attackNames(e.type)[variant], contact=clipFor(e.type,act).impact
  const wind=cannon?hit*.375:hit
  const phase=frame<wind?contact*frame/wind:contact+(1-contact)*ramp(frame,wind,wind+21)
  const step=ramp(frame,0,hit), stride=cannon?0:step*('nr'.includes(e.type)?.82:.43)
  let p=pose(a,'idle',time*.43)
  const gait='nr'.includes(e.type)?'run':'walk'
  const walking=cannon?0:ramp(frame,0,4)*(1-ramp(age,-3,7))
  p=blendPose(p,pose(a,gait,stride/(a.scale*('nr'.includes(e.type)?2:.91))),walking)
  if(b)p=blendPose(p,pose(a,act,phase),ramp(frame,0,wind*.72)*(1-ramp(age,10,26)))
  if(e.mate || e.check || !b){
    const name=e.mate?'victory':e.check?'alert':['ready','alert','block'][variant]
    p=blendPose(p,pose(a,name,(age-8)/39),ramp(age,8,30)*(e.mate?1:1-ramp(age,49,90)))
  }
  applyPose(a,p)
  if('pan'.includes(a.type)){
    // Nghiêng cán thương ra xa mặt khi máy tiến vào.
    a.bones['hand.R'].rotation.z+=.25*(b?end:1)
  }
  plant(a,stride/a.scale,walking*(b?1-ramp(frame,hit*.4,hit):1))
  a.bones.head.rotation.y+=.13*Math.sin(time*2+variant)-.14*end
  a.bones['cape.2'].rotation.z+=.09*Math.sin(time*5)
  for(const [k,j] of Object.entries(a.bones))if(k.startsWith('wheel.'))j.rotation.x=stride/a.scale/(e.type==='c'?.18:.58)
  const turn=e.type==='n'?ramp(frame,hit*.32,hit*.63):1
  const reach={p:.78,a:.76,k:.50,b:.65,n:.78,r:.9}
  const gap=b?(cannon?2.18:reach[a.type]+width[b.type]):0
  const dx=stride-(cannon?0:('nr'.includes(e.type)?.82:.43))
  const ax=-gap/2+dx
  a.object.position.set(ax,e.type==='n'?.10*Math.sin(step*Math.PI):0,(turn-1)*.35)
  a.object.rotation.y=(b?1.43:1.04)-(1-turn)*.785
  if(b){
    const guard=pose(b,'block',frame/(hit*1.35))
    const fall=blendPose(pose(b,'hit',age/12),pose(b,'defeat',age/24),ramp(age,3,12))
    applyPose(b,blendPose(guard,fall,ramp(age,0,3)))
    b.object.rotation.y=-1.28
    b.object.position.set(gap/2+.11*ramp(age,0,11),0,-.045)
    b.object.visible=age<26
    for(const m of Object.values(b.materials))m.opacity=1-ramp(age,14,26)
  }
  // Hướng vũ khí tới mặt trước của đối thủ trong sáu khung cuối.
  if(b && 'kapn'.includes(a.type)){
    const hand=a.bones['hand.R']
    const target=V(gap/2-width[b.type]*.62,.50,0)
    const grip=hand.getWorldPosition(V())
    const dir=target.sub(grip).normalize()
    const aim=new T.Quaternion().setFromUnitVectors(V(0,1,0),dir)
    aim.premultiply(hand.parent.getWorldQuaternion(new T.Quaternion()).invert())
    hand.quaternion.slerp(aim,ramp(age,-6,0)*(1-ramp(age,1,9)))
  }
  rock.visible=!!s && flight>0 && flight<=1 && age<=0
  if(s){
    applyPose(s,pose(s,'idle',time*.35))
    s.object.position.set(0,0,-.18); s.object.rotation.y=s.side===a.side?1.23:-1.23
    s.object.visible=age<21
    for(const m of Object.values(s.materials))m.opacity=1-ramp(age,9,21)
    a.materials.stone.visible=frame<=wind
    rock.position.set(mix(ax,gap/2,flight),mix(.91,.52,flight)+3.6*flight*(1-flight),0)
    rock.rotation.x=flight*11
    rock.scale.setScalar(1.42)
  }
  scene.updateMatrixWorld(true)
  const orbit=(variant-1)*.26+Math.sin(time*.88)*.22
  const yaw=mix(replay?(cannon?-.21:-.39):orbit*.53,(b?.87:.46)+orbit,end)
  const elevation=mix(replay?.35:.19+.09*variant,.085+.06*variant,end)
  const focus=b?mix(dx*.42+(s?.36*(flight-.5):0),ax,end):ax
  const aim=V(focus,mix(s?.7:.51,a.height*.54,end),0)
  const portrait={k:2.25,a:2.36,p:2.15,r:3.45,n:2.98,b:3.12,c:3.6}[a.type]
  const span=b?gap+width[a.type]+width[b.type]+.06-dx:0
  let distance=mix(b?Math.max(2.62,span*2.42)/c.zoom:portrait*1.14,portrait,end)
  const direction=V(Math.sin(yaw)*Math.cos(elevation),Math.sin(elevation),Math.cos(yaw)*Math.cos(elevation))
  const shake=b&&age>=0?.014*Math.exp(-age*.27)*Math.sin(2.1*age):0
  aim.y+=shake
  // Bảo toàn đầu cả hai bên khi máy hạ thấp, rẽ hoặc vào cận cảnh.
  const active=[a,b,s].filter(u=>u?.object.visible)
  const points=active.flatMap(u=>[head(u).add(V(0,.105,0)),u.object.position])
  if(rock.visible)points.push(rock.position)
  for(let j=0;j<8;j++){
    camera.position.copy(aim).addScaledVector(direction,distance)
    camera.lookAt(aim); camera.updateMatrixWorld()
    let ratio=1
    for(const v of points){
      const [x,y]=project(v)
      ratio=Math.max(ratio,Math.abs(x-280)/235,Math.abs(y-456)/338)
    }
    if(ratio<=1.001) break
    distance*=1+.8*(ratio-1)
  }
  const feet=active.map(u=>project(u.object.position))
  const heads=active.map(u=>project(head(u)))
  const contactXY=project(V(gap/2-(s?0:b?width[b.type]:0),s?.52:.48,0))
  renderer.render(scene,camera)
  const data={...c,time,feet,heads,distance,contactXY,yaw,elevation,ball:rock.visible?project(rock.position):null}
  field(g,e,data)
  g.drawImage(renderer.domElement,0,0,W,H)
  overlay(g,e,data)
  return {jpg:output.toDataURL('image/jpeg',.942).split(',')[1],meta:{heads,feet,distance,replay,age,ball:data.ball}}
}

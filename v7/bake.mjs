import fs from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import {createRequire} from 'node:module'
const {chromium}=createRequire(import.meta.url)('playwright')
const out='cache/v7/atlas'
fs.mkdirSync(out,{recursive:true})
const base=path.resolve('v6/web')
const server=http.createServer((req,res)=>{
 const file=path.resolve(base,'.'+req.url)
 if(!file.startsWith(base+'/')||!fs.existsSync(file)) return res.writeHead(404).end()
 res.setHeader('Content-Type',file.endsWith('.js')?'application/javascript':'text/html')
 fs.createReadStream(file).pipe(res)
})
await new Promise(r=>server.listen(0,'127.0.0.1',r))
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']})
try{
 const page=await browser.newPage()
 await page.goto('http://127.0.0.1:'+server.address().port+'/battle/index.html')
 const manifest={}
 for(const type of 'pncrbak') for(const side of 'rb'){
 const id=side+type
 const result=await page.evaluate(async({type,side})=>{
 const T=await import('three')
 const {buildUnit}=await import('./js/units.js')
 const {CLIPS,samplePose,applyPose}=await import('./js/clips6.js')
 const u=buildUnit(type,side,{lods:false}), s=new T.Scene()
 const r=window.baker??=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
 r.setSize(160,160)
 r.toneMapping=T.ACESFilmicToneMapping
 r.toneMappingExposure=1.23
 const cam=new T.OrthographicCamera(-1,1,1,-1,0.1,40)
 cam.position.set(0,5,10);cam.lookAt(0,.48,0)
 const key=new T.DirectionalLight(0xffeccd,3.2),rim=new T.DirectionalLight(0xaddfff,3)
 key.position.set(-3,6,5);rim.position.set(3,3,-4)
 s.add(u.object,key,rim,new T.HemisphereLight(0xfff3de,0xa8adae,1.85))
 const actions={idle:8,run:10,walk:8,block:5,hit:5,defeat:9,victory:7,alert:6,attack_1:12,attack_2:12,attack_3:12}
 const canvas=document.createElement('canvas')
 canvas.width=160*12;canvas.height=160*Object.keys(actions).length
 const ctx=canvas.getContext('2d'), clips={}
 let row=0
 for(const [name,n] of Object.entries(actions)){
 const clip=CLIPS[type][name]
 clips[name]={row,n,impact:clip.impact??.6,loop:clip.loop}
 for(let i=0;i<n;i++){
 const phase=i/(clip.loop?n:n-1)
 applyPose(u,samplePose(clip,phase*clip.duration))
 for(const [k,b] of Object.entries(u.bones)) if(k.startsWith('wheel.')) b.rotation.x=phase*Math.PI*2
 u.object.rotation.y=0.66
 r.render(s,cam)
 ctx.drawImage(r.domElement,160*i,160*row)
 }
 row++
 }
 return {clips,stats:u.stats,png:canvas.toDataURL().split(',')[1]}
 },{type,side})
 fs.writeFileSync(out+'/'+id+'.png',Buffer.from(result.png,'base64'))
 manifest[id]={clips:result.clips,stats:result.stats}
 console.log(id,process.uptime())
 }
 fs.writeFileSync(out+'/clips.json',JSON.stringify(manifest))
}finally{await browser.close();server.close()}

// Tranh nền nhiều lớp, sông và doanh trại tạo bằng hàm thuần, không lấy ảnh ngoài.
import {ramp} from './motion.mjs'
import {impactStyle} from './battle_quality.mjs'
const W=560,H=912, pi=Math.PI, sin=Math.sin
const noise=n=>{const x=sin(n*782.17)*27633;return x-Math.floor(x)}
function grad(g,y,h,...colors){
  const f=g.createLinearGradient(0,y,0,y+h)
  colors.forEach((c,i)=>f.addColorStop(i/(colors.length-1),c))
  return f
}
function halo(g,x,y,w,h,col){
  g.save();g.translate(x,y);g.scale(w,h)
  const f=g.createRadialGradient(0,0,0,0,0,1)
  f.addColorStop(0,col);f.addColorStop(1,col.slice(0,7)+'00')
  g.fillStyle=f;g.fillRect(-1,-1,2,2);g.restore()
}
function line(g,x,y,X,Y,color,w=1){
  g.strokeStyle=color;g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()
}
function keep(g,x,y,s){
  g.save();g.translate(x,y);g.scale(s,s)
  for(let i=0;i<3;i++){
    const w=48-i*10
    g.fillStyle='#523b33';g.fillRect(-w*.72,-27,w*1.44,30)
    for(let q=-2;q<=2;q++)line(g,q*w/4,-25,q*w/4,-4,'#da955d',4)
    g.fillStyle='#26333a';g.beginPath();g.moveTo(-w,-29);g.quadraticCurveTo(-w*.73,-20,-w*.32,-43)
    g.lineTo(w*.32,-43);g.quadraticCurveTo(w*.73,-20,w,-29);g.lineTo(w*.7,-19);g.lineTo(-w*.7,-19);g.fill()
    line(g,-w*.43,-44,w*.43,-44,'#563b31',3);g.translate(0,-37)
  }
  line(g,0,0,0,-24,'#3b3230',2)
  g.restore()
}
const cache=new Map()
function matte(mood){
  if(cache.has(mood))return cache.get(mood)
  const canvas=document.createElement('canvas'); canvas.width=900;canvas.height=1200
  const g=canvas.getContext('2d')
  g.fillStyle=grad(g,0,429,['#344859','#2b3d56','#532e32'][mood],['#bfd4cc','#edb684','#ff995b'][mood],'#ffe5ae')
  g.fillRect(0,0,900,1200)
  for(let i=1;i<1400;i++){
    const x=noise(i)*900, y=noise(-i)*330+25*sin(x*.014)
    halo(g,x,y,noise(i+2)*95,noise(i+3)*19,i%2?'#fff3cf13':'#462d3914')
  }
  halo(g,565,264,235,213,'#ffce82df')
  g.fillStyle='#fffad9';g.beginPath();g.arc(565,264,39,0,pi*2);g.fill()
  for(let j=0;j<4;j++){
    g.beginPath();g.moveTo(0,470)
    for(let x=0;x<=900;x++){
      let y=260+j*43+47*sin(x*.008+j*.4)+26*sin(x*.034+4*j)+6*sin(x*.115+j)+6*noise(x)
      g.lineTo(x,y)
    }
    g.lineTo(900,470);g.fillStyle=grad(g,225+j*45,115,'#304253ac','#ffe0ae87');g.fill()
  }
  for(const [x,s] of [[170,.84],[292,.48],[690,1.06],[518,.38]])keep(g,x,444,s)
  g.fillStyle='#59443c';g.fillRect(0,430,900,28)
  for(let i=0;i<90;i++)g.fillRect(i*10,425,6,7)
  halo(g,482,433,680,123,'#ffdeb4dc')
  g.fillStyle=grad(g,453,75,'#6f8c93','#b8c7b5','#476573')
  g.fillRect(0,453,900,75)
  for(let i=0;i<2300;i++){
    const x=noise(i)*900,y=noise(i+3)*75+453
    line(g,x,y,x+noise(i+11)*22,y,Math.abs(x-565)<noise(i+7)*90?'#ffeca4b0':'#f2eace3f')
  }
  g.fillStyle=grad(g,520,620,'#9e805a','#d6b483','#a77e55','#513e37')
  g.fillRect(0,520,900,680)
  for(let i=0;i<45000;i++){
    const x=noise(i)*900,y=520+noise(i+7)*680
    const size=(y-456)/560
    g.fillStyle=i%2?'#46271a23':'#ffedbd36'
    g.fillRect(x,y,noise(i+11)*10*size,noise(i+5)*3*size)
  }
  for(let i=0;i<160;i++){
    const x=noise(i)*900,y=520+noise(i+8)*650
    halo(g,x,y,90,27,i%2?'#3d291b36':'#fff4c130')
  }
  cache.set(mood,canvas)
  return canvas
}
function banner(g,x,y,d,t,red){
  line(g,x,y,x,y+226,'#3b2620',4)
  for(let k=0;k<83;k++){
    const a=sin(k*.1-t*3), h=y+10+k*.09+a*k*.09
    g.fillStyle=red?'#a22616':'#16314d'
    g.fillRect(x+d*k,h,2,91-k*.29)
    g.fillStyle=a>0?'#ffc07929':'#140b1438';g.fillRect(x+d*k,h,2,91-k*.29)
    g.fillStyle='#d9ab67';g.fillRect(x+d*k,h+5,2,2);g.fillRect(x+d*k,h+85-k*.29,2,2)
  }
  g.textAlign='center';g.fillStyle='#ffde91';g.font='bold 42px "Noto Serif CJK SC"'
  g.fillText(red?'漢':'楚',x+d*37,y+59+3*sin(3.7-3*t))
}
export function field(g,e,d){
  const {time:t,yaw,elevation,feet,distance}=d
  const x=Math.round(168+80*yaw+50*sin(e.ply)), y=Math.round(238-elevation*390)
  g.drawImage(matte(e.check?2:e.victim?1:0),-x,-y)
  for(let k=0;k<2;k++){
    const left=k===0, xx=(left?24:536)-yaw*38
    banner(g,xx,311-y,left?1:-1,t+k,left)
    for(let j=0;j<13;j++){
      const h=(t*.24+noise(j))%1
      halo(g,xx+78*h+noise(j+2)*48,434-y-h*220,18+h*62,22+h*49,'#51464633')
    }
  }
  for(let j=0;j<43;j++){
    const x0=(noise(j)*560+t*11)%560, y0=458+noise(-j)*58-y
    line(g,x0,y0,x0+9,y0,'#fff5bb99',1.6)
  }
  for(let j=0;j<feet.length;j++){
    const [x0,y0]=feet[j],r=({k:125,p:110,a:122,b:279,r:316,c:250,n:263}[[e.id,e.victim,e.screenId][j][1]])/distance
    g.save();g.globalAlpha=j?1-ramp(d.age,12,23):1
    halo(g,x0-r*.5,y0+6,r*2.1,r*.43,'#30181590')
    halo(g,x0,y0,r*1.16,r*.27,'#23151be0')
    g.restore()
  }
}
const names={k:'Tướng',a:'Sĩ',b:'Tượng',n:'Mã',r:'Xe',c:'Pháo',p:'Tốt'}
function tag(g,id,x,y,w,small=false){
  const red=id[0]==='r'
  g.fillStyle=red?'#8a1a12':'#102e51';g.strokeStyle=red?'#ffc17e':'#a2ddff';g.lineWidth=3
  g.beginPath();g.roundRect(x-w/2,y-29,w,58,7);g.fill();g.stroke()
  g.font='bold '+(small?28:36)+'px "Noto Sans"';g.fillStyle='#fff6de'
  g.fillText(names[id[1]]+(red?' Đỏ':' Đen'),x,y+12,w-16)
}
export function overlay(g,e,d){
  const {time:t,feet,age,ball,contactXY:[x,y],replay}=d
  for(let i=0;i<47;i++){
    const u=(noise(i+1)+t*.23)%1
    const xx=(noise(-i)*560+89*u)%560,yy=feet[0][1]+26-u*177
    if(i%4===0)halo(g,xx,yy,84,43,'#ffcf8421')
    else {g.fillStyle='#ffeda196';g.fillRect(xx,yy,2,2)}
  }
  if(ball){
    const [bx,by]=ball
    for(const [j,[tx,ty]] of (d.trail||[]).entries()){
      g.save();g.globalAlpha=(1-j/7)*.38;halo(g,tx,ty,12+j*1.8,8+j*1.5,'#dfc092ab');g.restore()
    }
    halo(g,bx,by,18,18,'#e9c18f66')
    g.beginPath();g.arc(bx,by,10,0,2*pi);g.fillStyle='#634b3e';g.fill();g.strokeStyle='#d9b587';g.lineWidth=2;g.stroke()
  }
  if(e.victim){
    const f=impactStyle(e.type,age)
    if(f.energy){
      const u=f.progress, x0=x, y0=y
      g.save();g.globalAlpha=f.energy
      // Bụi nặng quẩn ở mặt đất; tia giáp ngắn theo hướng đánh, không lấp mặt nhân vật.
      if(f.kind==='dust'||f.kind==='stone'||f.kind==='charge'){
        for(let k=0;k<9;k++){
          const q=noise(k*5+e.ply), px=x0+(q-.5)*f.reach*(.25+u),py=feet[0][1]+(noise(-k)-.5)*20-38*u
          halo(g,px,py,22+u*28,10+u*16,'#c39b716e')
        }
      }
      if(f.kind==='steel'||f.kind==='charge')halo(g,x0,y0,f.radius,f.radius*.72,f.color+'90')
      for(let k=0;k<f.sparks;k++){
        const a=(noise(k+e.ply)-.5)*Math.PI*1.55, v=(.3+noise(-k))*f.reach
        const xx=x0+v*u*Math.cos(a),yy=y0+v*u*sin(a)+46*u*u
        line(g,xx,yy,xx+v*.07*Math.cos(a),yy+v*.07*sin(a),f.color,k%3?1.4:2.2)
      }
      g.restore()
    }
  }
  g.fillStyle=grad(g,0,188,'#07141bd9','#0e151900');g.fillRect(0,0,W,188)
  g.fillStyle=grad(g,730,182,'#1a120900','#130f0aee');g.fillRect(0,730,W,182)
  g.textAlign='center'
  if(e.victim){
    tag(g,e.id,132,55,232);tag(g,e.victim,428,55,232)
    g.fillStyle='#ffe4a6';g.font='bold 44px sans-serif';g.fillText('→',280,68)
    if(age>=0)line(g,323,79,532,79,'#ffbc62',6)
  }else tag(g,e.id,280,55,272)
  if(e.screenId&&d.age<12){
    const [sx,sy]=feet[2]
    g.fillStyle='#312010';g.font='bold 29px "Noto Sans"';g.fillText('Ngòi · '+e.screen.toUpperCase(),sx,sy+48)
  }
  const result=e.mate?'CHIẾU BÍ':e.check?'CHIẾU TƯỚNG':e.victim?'BẮT '+names[e.victim[1]].toUpperCase():e.river?'QUA SÔNG':''
  g.fillStyle='#ffe7aa';g.font='bold 34px "Noto Sans"'
  g.fillText(replay?'PHÁT LẠI  ×0,4':age>=0?result:'',280,813)
  g.fillStyle='#fff2d2';g.font='bold 25px "Noto Sans"'
  g.fillText('MINH HỌA NGHỆ THUẬT',280,883)
  const fade=replay?1-ramp(d.frame,0,2.4)+ramp(d.frame,31,33.5):0
  if(fade){g.fillStyle='rgba(22,17,12,'+fade*.6+')';g.fillRect(0,110,W,641)}
}

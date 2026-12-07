"""Browser 3D model (three.js) with level toggles, x-ray walls and a real sun for any month and hour."""
import json
from dataclasses import asdict
from .detail import panels
from .model import KINDS, PLINTH, SLAB, WALL, PLOT_EW, PLOT_NS, LAT, LON, walls

FILL = {"live": "#f0cfa4", "sleep": "#cdb9e6", "serv": "#bcd6ee", "store": "#dccbb3", "stair": "#e3d9c6",
        "circ": "#ebe3d3", "veran": "#efe4cb", "play": "#f6d97a", "open": "#9cc48a", "terr": "#e4d8c2", "sky": "#cfe6d8"}


def model_json(design):
    return {
        "title": design.title, "w": design.width, "d": design.depth, "off": list(design.site_offset),
        "rooms": [dict(asdict(r), enclosed=KINDS[r.kind]["enclosed"], color=FILL[r.kind]) for r in design.rooms],
        "roofs": [asdict(f) for f in design.roofs],
        "walls": walls(design), "measured": bool(design.plan_walls),
        "cars": design.cars or [(PLOT_EW - 11, PLOT_NS - 7), (PLOT_EW - 11, PLOT_NS - 17)],
        "flights": [asdict(f) for f in design.flights], "fittings": [asdict(f) for f in design.fittings],
        "panels": (panels(design) + panels(design, upper=True)) if design.plan_walls else [], "platforms": [list(p) for p in design.platforms], "landings": [list(l) for l in design.landings],
    }


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · 3D</title>
<style>
html,body{margin:0;height:100%;background:#f7f3ec;font:14px system-ui,Segoe UI,sans-serif;color:#2a2420;overflow:hidden}
#c{position:fixed;inset:0}
#ui{position:fixed;left:12px;top:12px;background:#fffdf8ee;border:1px solid #d9cfc1;border-radius:12px;padding:10px 14px;max-width:300px}
#ui h1{font-size:15px;margin:0 0 6px} #ui label{display:block;margin:4px 0} #ui input[type=range]{width:100%;accent-color:#b5562d}
#ui select{width:100%;padding:4px;margin-bottom:6px} .mut{color:#7a6e63;font-size:12px}
.lg{display:inline-block;width:11px;height:11px;border-radius:2px;margin:0 4px 0 8px;vertical-align:-1px;border:1px solid #0003}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<canvas id="c"></canvas>
<div id="ui">
  <h1 id="ttl"></h1>
  <select id="var"></select>
  <label><input type="checkbox" id="up" checked> Upper levels</label>
  <label><input type="checkbox" id="rf" checked> Roofs</label>
  <label><input type="checkbox" id="xr"> X-ray walls (see inside)</label>
  <label><input type="checkbox" id="nb"> Neighbours (assumed G+1)</label>
  <label>Month: <b id="ml"></b><input type="range" id="mo" min="0" max="11" value="3"></label>
  <label>Time: <b id="tl"></b><input type="range" id="hr" min="6" max="18" step="0.25" value="15"></label>
  <div class="mut" id="sun"></div>
  <div class="mut" style="margin-top:6px">Drag to orbit · scroll to zoom · right-drag to pan<br>
  <span class="lg" style="background:#f0cfa4"></span>living <span class="lg" style="background:#cdb9e6"></span>bedrooms <span class="lg" style="background:#bcd6ee"></span>baths <span class="lg" style="background:#f6d97a"></span>play</div>
</div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const MODELS = __MODELS__;
const P = {PLINTH:__PLINTH__, SLAB:__SLAB__, WALL:__WALL__, EW:__EW__, NS:__NS__, LAT:__LAT__, LON:__LON__};
const R = Math.PI/180;
const renderer = new THREE.WebGLRenderer({canvas:document.getElementById('c'), antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color('#e9f1f7');
const cam = new THREE.PerspectiveCamera(40, 1, 0.5, 2000); cam.position.set(105, 55, 25);
const ctl = new OrbitControls(cam, renderer.domElement); ctl.target.set(25, 8, -21); ctl.update();
scene.add(new THREE.HemisphereLight('#ffffff', '#b7a98f', 0.9));
const sun = new THREE.DirectionalLight('#fff4dd', 2.2); sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048); Object.assign(sun.shadow.camera,{left:-60,right:60,top:60,bottom:-60,near:1,far:400});
scene.add(sun); scene.add(sun.target); sun.target.position.set(30,0,-21);
const P3 = (x,y,z)=>new THREE.Vector3(x, z, -y);   // plan x east, y north, z up -> three
function box(x0,y0,z0,x1,y1,z1,color,opts={}){
  const g=new THREE.BoxGeometry(Math.max(x1-x0,.05),Math.max(z1-z0,.05),Math.max(y1-y0,.05));
  const m=new THREE.MeshStandardMaterial({color,roughness:.9,transparent:!!opts.transparent,opacity:opts.opacity??1});
  const b=new THREE.Mesh(g,m); b.position.copy(P3((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); b.castShadow=b.receiveShadow=true; return b;
}
function quad(pts,color){ // pts: 4 plan points [x,y,z]
  const g=new THREE.BufferGeometry(); const v=[]; for(const i of [0,1,2,0,2,3]){const p=P3(...pts[i]);v.push(p.x,p.y,p.z);}
  g.setAttribute('position',new THREE.Float32BufferAttribute(v,3)); g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color,side:THREE.DoubleSide,roughness:.85})); m.castShadow=m.receiveShadow=true; return m;
}
let groups = {};
function build(M){
  for(const k in groups) scene.remove(groups[k]);
  groups = {site:new THREE.Group(), ground:new THREE.Group(), upper:new THREE.Group(), roof:new THREE.Group(), walls:new THREE.Group(), nb:new THREE.Group()};
  for(const k in groups) scene.add(groups[k]);
  const [ox,oy]=M.off, gz=-P.PLINTH;   // FFL is 0; garden sits PLINTH below
  // site
  const ground=box(-40,-40,gz-1,P.EW+50,P.NS+40,gz,'#c9c2b1'); groups.site.add(ground);
  groups.site.add(box(0,0,gz-0.98,P.EW,P.NS,gz+0.02,'#a7c78f'));
  groups.site.add(box(P.EW+2,-40,gz-0.97,P.EW+26,P.NS+40,gz+0.03,'#8d8a86'));
  for(const [cx,cy] of M.cars) groups.site.add(box(cx-8,cy-4,gz,cx+8,cy+4,gz+4.5,'#ffffff'));
  for(const [tx,ty,r] of [[4,10,5],[4,30,6],[P.EW-6,6,5],[30,1.5,3]]){const t=box(tx-.4,ty-.4,gz,tx+.4,ty+.4,gz+9,'#7a5a3a');groups.site.add(t);
    const s=new THREE.Mesh(new THREE.SphereGeometry(r,16,12),new THREE.MeshStandardMaterial({color:'#5f8f4e',roughness:1}));s.position.copy(P3(tx,ty,gz+10+r*.5));s.castShadow=true;groups.site.add(s);}
  for(const b of [[10,48,37,80],[10,-37,37,-5],[-37,5,-10,37]]) groups.nb.add(box(b[0],b[1],gz,b[2],b[3],gz+23,'#d4cfc6'));
  // plinth
  for(const r of M.rooms){ if(r.z<5 && r.kind!=='open') groups.ground.add(box(ox+r.x0,oy+r.y0,gz,ox+r.x1,oy+r.y1,Math.min(0,r.z),'#9a948b')); }
  const xr=document.getElementById('xr').checked;
  for(const r of M.rooms){
    const g = r.z>=5 ? groups.upper : groups.ground;
    const X0=ox+r.x0, Y0=oy+r.y0, X1=ox+r.x1, Y1=oy+r.y1;
    if(r.kind==='open'){
      g.add(box(X0,Y0,gz,X1,Y1,-0.5,'#9cc48a'));
      const jm={transparent:true,opacity:.55};
      if(r.x0===0) g.add(box(X0,Y0,-0.5,X0+.4,Y1,8,'#c9744a',jm));
      if(r.x1===M.w) g.add(box(X1-.4,Y0,-0.5,X1,Y1,8,'#c9744a',jm));
      if(r.y0===0) g.add(box(X0,Y0,-0.5,X1,Y0+.4,8,'#c9744a',jm));
      if(r.y1===M.d) g.add(box(X0,Y1-.4,-0.5,X1,Y1,8,'#c9744a',jm));
      const cx=(X0+X1)/2, cy=(Y0+Y1)/2; g.add(box(cx-.35,cy-.35,-0.5,cx+.35,cy+.35,9,'#7a5a3a'));
      const s=new THREE.Mesh(new THREE.SphereGeometry(3.2,16,12),new THREE.MeshStandardMaterial({color:'#5f8f4e'}));s.position.copy(P3(cx,cy,11));s.castShadow=true;g.add(s);
      continue;
    }
    g.add(box(X0,Y0,r.z-P.SLAB,X1,Y1,r.z,r.color));
    if(r.enclosed || (M.measured && r.z<5)){ /* walls are drawn from M.walls below */ } else if(r.z>0 || r.kind==='terr'){
      for(const [a,b,c,d] of [[X0,Y0,X1,Y0+.2],[X0,Y1-.2,X1,Y1],[X0,Y0,X0+.2,Y1],[X1-.2,Y0,X1,Y1]]) g.add(box(a,b,r.z,c,d,r.z+3,'#8a6a48'));
    } else {
      for(const [px,py] of [[X0,Y0],[X1,Y0],[X0,Y1],[X1,Y1]]) g.add(box(px-.35,py-.35,0,px+.35,py+.35,r.h,'#8a6a48'));
    }
  }
  const wmat=new THREE.MeshStandardMaterial({color:'#c9744a',roughness:.95,transparent:xr,opacity:xr?0.18:1});
  for(const w of M.walls){
    const L=Math.hypot(w.x1-w.x0,w.y1-w.y0); if(L<0.1) continue;
    const sh=new THREE.Shape([new THREE.Vector2(0,w.z0),new THREE.Vector2(L,w.z0),new THREE.Vector2(L,w.tb),new THREE.Vector2(0,w.ta)]);
    const g=new THREE.ExtrudeGeometry(sh,{depth:w.t??P.WALL,bevelEnabled:false}); g.translate(0,0,-(w.t??P.WALL)/2);
    const m=new THREE.Mesh(g,wmat); m.castShadow=m.receiveShadow=true;
    // local x along wall, y up, z across; place at (x0,y0) and rotate about Y
    m.position.copy(P3(ox+w.x0,oy+w.y0,0)); m.rotation.y=Math.atan2(w.y1-w.y0,w.x1-w.x0);
    m.userData.upper=w.upper; groups.walls.add(m);
  }
  for(const p of M.panels){const solid=p[1]==='jaali'||p[1]==='shutter'; groups.walls.add(box(ox+p[2],oy+p[3],p[6],ox+p[4],oy+p[5],p[7],p[1]==='jaali'?'#b5562d':p[1]==='shutter'?'#8a5a2b':'#9fd0ea',solid?{}:{transparent:true,opacity:.45}));}
  for(const l of M.landings) groups.ground.add(box(ox+l[1],oy+l[2],l[5]-.2,ox+l[3],oy+l[4],l[5],'#4b4b4b'));
  for(const f of M.fittings) groups.ground.add(box(ox+f.x0,oy+f.y0,f.z0,ox+f.x1,oy+f.y1,f.z0+f.h,/plant/i.test(f.name)?'#6fa35a':'#8a6a48'));
  for(const p of M.platforms) groups.ground.add(box(ox+p[1],oy+p[2],0,ox+p[3],oy+p[4],p[5],'#b9ab94'));
  for(const f of M.flights) for(let i=0;i<f.treads;i++){
    const a=i/f.treads, b=(i+1)/f.treads, z=f.z0+(i+1)*f.riser, dx=f.x1-f.x0, dy=f.y1-f.y0;
    const q={N:[f.x0,f.y0+a*dy,f.x1,f.y0+b*dy],S:[f.x0,f.y1-b*dy,f.x1,f.y1-a*dy],E:[f.x0+a*dx,f.y0,f.x0+b*dx,f.y1],W:[f.x1-b*dx,f.y0,f.x1-a*dx,f.y1]}[f.dir];
    groups.ground.add(box(ox+q[0],oy+q[1],z-.2,ox+q[2],oy+q[3],z,f.floating?'#4b4b4b':'#8a6a48'));
  }
  for(const f of M.roofs){
    const oh=f.overhang, X0=ox+f.x0-oh, X1=ox+f.x1+oh, Y0=oy+f.y0-oh, Y1=oy+f.y1+oh;
    const z=(x,y)=>{const t=f.axis==='x'?((x-ox)-f.x0)/(f.x1-f.x0):((y-oy)-f.y0)/(f.y1-f.y0);return f.z_a+(f.z_b-f.z_a)*t;};
    if(f.kind==='tile'){ groups.roof.add(quad([[X0,Y0,z(X0,Y0)],[X1,Y0,z(X1,Y0)],[X1,Y1,z(X1,Y1)],[X0,Y1,z(X0,Y1)]],'#b0532c')); }
    else if(f.kind==='vent'){ groups.roof.add(box(X0,Y0,f.z_a-0.5,X1,Y1,f.z_a,'#6f6a63'));
      for(let i=0;i<4;i++) groups.roof.add(box(ox+f.x0+.2,oy+f.y0-.1,f.z_a-1.2-i*.8,ox+f.x1-.2,oy+f.y0+.1,f.z_a-1-i*.8,'#2f74b5'));
      groups.walls.add(box(ox+f.x0,oy+f.y0,10,ox+f.x0+P.WALL,oy+f.y1,f.z_a,'#c9744a'));
      groups.walls.add(box(ox+f.x1-P.WALL,oy+f.y0,10,ox+f.x1,oy+f.y1,f.z_a,'#c9744a'));
      groups.walls.add(box(ox+f.x0,oy+f.y1-P.WALL,10,ox+f.x1,oy+f.y1,f.z_a,'#c9744a'));
    }
    else if(f.kind==='sky' && f.z_a!==f.z_b) groups.roof.add(quad([[X0,Y0,z(X0,Y0)],[X1,Y0,z(X1,Y0)],[X1,Y1,z(X1,Y1)],[X0,Y1,z(X0,Y1)]],'#9fd0ea'));
    else if(f.kind==='sky') groups.roof.add(box(X0,Y0,f.z_a-.1,X1,Y1,f.z_a,'#9fd0ea',{transparent:true,opacity:.4}));
    else { groups.roof.add(box(X0,Y0,f.z_a-P.SLAB,X1,Y1,f.z_a,f.z_a<12?'#8fae7a':'#8b857c')); }
  }
  vis();
}
function vis(){
  const up=document.getElementById('up').checked, rf=document.getElementById('rf').checked;
  groups.upper.visible=up; groups.roof.visible=rf&&up; groups.nb.visible=document.getElementById('nb').checked;
  groups.walls.children.forEach(w=>w.visible=up||!w.userData.upper);
}
function sunpos(doy,hour){
  const g=2*Math.PI/365*(doy-1+(hour-12)/24);
  const eqt=229.18*(0.000075+0.001868*Math.cos(g)-0.032077*Math.sin(g)-0.014615*Math.cos(2*g)-0.040849*Math.sin(2*g));
  const d=0.006918-0.399912*Math.cos(g)+0.070257*Math.sin(g)-0.006758*Math.cos(2*g)+0.000907*Math.sin(2*g)-0.002697*Math.cos(3*g)+0.00148*Math.sin(3*g);
  const ha=((hour*60+eqt+4*P.LON-330)/4-180)*R, p=P.LAT*R;
  const alt=Math.asin(Math.sin(p)*Math.sin(d)+Math.cos(p)*Math.cos(d)*Math.cos(ha))/R;
  const az=((Math.atan2(Math.sin(ha),Math.cos(ha)*Math.sin(p)-Math.tan(d)*Math.cos(p))/R)+540)%360;
  return [alt,az];
}
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], DOY=[21,52,80,111,141,172,202,233,264,294,325,355];
function setSun(){
  const m=+document.getElementById('mo').value, t=+document.getElementById('hr').value;
  const [alt,az]=sunpos(DOY[m],t); const hh=Math.floor(t), mm=Math.round((t-hh)*60);
  document.getElementById('ml').textContent='21 '+MON[m]; document.getElementById('tl').textContent=(hh%12||12)+':'+String(mm).padStart(2,'0')+(hh<12?' am':' pm');
  const a=Math.max(alt,1)*R, z=az*R, D=150;
  sun.position.set(30+D*Math.cos(a)*Math.sin(z), D*Math.sin(a), -21-D*Math.cos(a)*Math.cos(z));
  sun.intensity = alt>0 ? 2.2 : 0.05;
  document.getElementById('sun').textContent = alt>0 ? `Sun ${alt.toFixed(0)}° high, from ${az.toFixed(0)}° (${['N','NE','E','SE','S','SW','W','NW'][Math.round(az/45)%8]})` : 'Sun below horizon';
}
const sel=document.getElementById('var');
MODELS.forEach((M,i)=>{const o=document.createElement('option');o.value=i;o.textContent=M.title;sel.appendChild(o);});
sel.onchange=()=>{document.getElementById('ttl').textContent=MODELS[sel.value].title;build(MODELS[sel.value]);};
['up','rf','nb'].forEach(id=>document.getElementById(id).onchange=vis);
document.getElementById('xr').onchange=()=>build(MODELS[sel.value]);
['mo','hr'].forEach(id=>document.getElementById(id).oninput=setSun);
document.getElementById('ttl').textContent=MODELS[0].title; build(MODELS[0]); setSun();
function resize(){renderer.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;cam.updateProjectionMatrix();}
addEventListener('resize',resize); resize();
renderer.setAnimationLoop(()=>{ctl.update();renderer.render(scene,cam);});
</script></body></html>
"""


def page(designs):
    models = [model_json(d) for d in designs]
    return (TEMPLATE.replace("__TITLE__", designs[0].title).replace("__MODELS__", json.dumps(models))
            .replace("__PLINTH__", str(PLINTH)).replace("__SLAB__", str(SLAB)).replace("__WALL__", str(WALL))
            .replace("__EW__", str(PLOT_EW)).replace("__NS__", str(PLOT_NS)).replace("__LAT__", str(LAT)).replace("__LON__", str(LON)))

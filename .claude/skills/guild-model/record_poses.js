// Runs the real client script of 墜星 with a fake game, and writes where each
// part is in every frame: [[[part, 4x4 matrix by rows], ...], ...]. From the
// root of the repo:  node .claude/skills/guild-model/record_poses.js poses.json
// Blocks, muzzle at +z; the half turn that flPart gives the model is in them.
// For another model change the paths, the parts and go().
const fs=require('fs'),vm=require('vm');
const mul=(a,b)=>{const o=[];for(let r=0;r<4;r++)for(let c=0;c<4;c++){let v=0;for(let k=0;k<4;k++)v+=a[r*4+k]*b[k*4+c];o.push(v)}return o};
const ID=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
class Pose{constructor(){this.m=ID;this.s=[]}pushPose(){this.s.push(this.m)}popPose(){this.m=this.s.pop()}
translate(x,y,z){if([x,y,z].some(v=>!Number.isFinite(v)))throw Error('NaN');this.m=mul(this.m,[1,0,0,x,0,1,0,y,0,0,1,z,0,0,0,1])}scale(x,y,z){this.m=mul(this.m,[x,0,0,0,0,y,0,0,0,0,z,0,0,0,0,1])}mulPose(q){this.m=mul(this.m,q)}}
const rot=ax=>({rotationDegrees:d=>{if(!Number.isFinite(d))throw Error('NaN');const a=d*Math.PI/180,c=Math.cos(a),s=Math.sin(a);return ax=='X'?[1,0,0,0,0,c,-s,0,0,s,c,0,0,0,0,1]:ax=='Y'?[c,0,s,0,0,1,0,0,-s,0,c,0,0,0,0,1]:[c,-s,0,0,s,c,0,0,0,0,1,0,0,0,0,1]}});
const AX={XP:rot('X'),YP:rot('Y'),ZP:rot('Z')};
const any=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':any,apply:()=>any,construct:()=>any});
let rec;const parts=[];
const ctx={console,Date,Math,Object,String,JSON,global:{EG_FALLING_STAR:null},ClientEvents:{tick(){}},NetworkEvents:{dataReceived(){}},JEIEvents:{hideItems(){}},
Java:{loadClass:n=>n.endsWith('Axis')?AX:any},Item:{of:()=>{const o={};return{getOrCreateTag:()=>({putInt:(k,v)=>{o.v=v}}),o}}}};
const start=fs.readFileSync('kubejs/startup_scripts/eg_falling_star.js','utf8');
ctx.global.EG_FALLING_STAR={parts:eval(start.match(/const FS_PARTS = (\[[^\]]*\])/)[1])};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync('kubejs/client_scripts/eg_falling_star.js','utf8')+`
flAsk=()=>{};flPlay=()=>null;flStop=()=>{};
this.go=(at,script,step,mods)=>{fl=flNew({},false);fl.mods=mods;fl.sway={yaw:0,pitch:45};fl.reach=170;const out=[];
 for(let k=0;k<script.length;k++){if(script[k].leave&&!fl.leaving){fl.leaving=true;fl.time=Math.min(fl.time,FL_AWAY.from)}if(fl.leaving&&fl.time<=0)break;fl.state=Object.assign({heat:0,locked:false,ammo:480,charge:0,firing:false,reload:false},script[k]);flAdvance({},step/20,k*50*step);at.rec=[];flSolid(at,0);flGlass(at);out.push(at.rec)}return out}`,ctx);
const at={pose:new Pose(),level:0,buffers:0,items:{renderStatic:(st,a,b,c,pose)=>at.rec.push([ctx.global.EG_FALLING_STAR.parts[st.o.v-1],pose.m])}};
const n=(k,o)=>Array(k).fill(o);const step=2;
const ch=[];for(let i=0;i<12;i++)ch.push({charge:i/11});
const script=[...n(80,{}),...ch,...n(20,{firing:true}),...n(25,{locked:true}),...n(22,{reload:true}),...n(12,{}),...n(20,{leave:true})];
fs.writeFileSync(process.argv[2],JSON.stringify(ctx.go(at,script,step,{prism:process.argv.includes('prism'),thrust:process.argv.includes('thrust')})));console.log(script.length,'frames');

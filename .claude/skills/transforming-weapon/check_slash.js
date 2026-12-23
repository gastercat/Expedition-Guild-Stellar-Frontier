// Runs the slashes of 晨昏絕響 against stand-ins for the game, from the repo root:
//   node .claude/skills/transforming-weapon/check_slash.js
// Fails when a cut leaves no slash, when one is not where the player looks, when
// something is still drawn after the move, or when the script switched itself off.
// It cannot tell whether the names exist in Java, or how it looks: that takes the game.
const fs=require('fs');let bad=0;const expect=(m,ok)=>{console.log(ok?'ok':'FAIL',m);if(!ok)bad++}
const errors=[],hooks={tick:[],net:{}},global={};let verts=[],ended=0,held='egsf:triform_twin',yaw=0,sparks=0
const anything=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'x':anything,construct:()=>({}),apply:()=>anything})
const stage={equals:o=>o===stage},buffer={vertex:(...a)=>{if(a.length!==14||a.some(n=>typeof n!=='number'||isNaN(n)))errors.push('vertex '+a);verts.push(a)}}
const mc={options:{getCameraType:()=>({isFirstPerson:()=>true})},renderBuffers:()=>({bufferSource:()=>({getBuffer:()=>buffer,endBatch:()=>ended++})})}
const classes={'net.minecraft.client.Minecraft':{getInstance:()=>mc},'net.minecraft.client.renderer.RenderType':{eyes:r=>r},'net.minecraft.resources.ResourceLocation':class{constructor(a){this.id=a;if(!fs.existsSync('kubejs/assets/egsf/'+a.split(':')[1]))errors.push('no texture '+a)}},'net.minecraftforge.client.event.RenderLevelStageEvent$Stage':{AFTER_PARTICLES:stage}}
const env={global,Platform:{isClientEnvironment:()=>false},Java:{loadClass:n=>classes[n]||anything},ClientEvents:{tick:f=>hooks.tick.push(f)},NetworkEvents:{dataReceived:(c,f)=>hooks.net[c]=f},console:{error:m=>errors.push(m),info(){}}}
for(const f of ['startup_scripts/eg_vanguard_forms_star','client_scripts/eg_vanguard_forms_slash_arcs','client_scripts/eg_vanguard_forms_slash'])new Function(...Object.keys(env),fs.readFileSync(`kubejs/${f}.js`,'utf8'))(...Object.values(env))
const player={getId:()=>7,isAlive:()=>true,getMainHandItem:()=>({getId:()=>held}),isCrouching:()=>false,getX:()=>100,getY:()=>64,getZ:()=>-50,getYaw:()=>yaw,get yBodyRot(){return yaw}};player.level={getEntity:()=>player,spawnParticles:(...a)=>{if(a.length!==10||a.slice(2).some(isNaN))errors.push('spark '+a);sparks++}}
const one={m00:()=>1,m10:()=>0,m20:()=>0,m01:()=>0,m11:()=>1,m21:()=>0,m02:()=>0,m12:()=>0,m22:()=>1}
const draw=t=>{verts=[];global.EG_SLASH_DRAW({getStage:()=>stage,getCamera:()=>({getPosition:()=>({x:()=>100,y:()=>65.62,z:()=>-50})}),getPoseStack:()=>({last:()=>({pose:()=>one})}),getPartialTick:()=>t});return verts}
const tick=()=>hooks.tick.forEach(f=>f({player})),cast=()=>hooks.net['egsf_triform_skill']({data:{getInt:()=>7,getString:()=>'starburst'}})
const star=global.EG_STAR;expect('one strip for each hit',star.hits.length===16&&global.EG_STAR_ARCS.length===16&&global.EG_STAR_ARCS.every(a=>a.length===13*6));expect('free after the last hit, before the end',star.free>star.hits[15]&&star.free<star.end&&star.end<star.stop)
for(const [y,ahead] of [[0,v=>v[2]],[90,v=>-v[0]],[180,v=>-v[2]],[-90,v=>v[0]]]){yaw=y;cast();let most=0,seen=0;for(let t=1;t<70;t++){tick();if(star.hits.includes(t+1)){seen++;const v=draw(.9);const strip=v.slice(-96);if(strip.reduce((n,p)=>n+ahead(p),0)/96<.5)errors.push(`yaw ${y}, tick ${t}: not in front`)}if(star.hits.includes(t))hooks.net['egsf_star_hit']({data:{getInt:()=>star.hits.indexOf(t),getString:()=>'100.0,65.0,-47.0,101.0,65.0,-47.0'}});most=Math.max(most,draw(.5).length)}expect(`yaw ${y}: 16 cuts in front, at most ${most} corners a frame`,seen===16&&most>96&&most<700);expect('nothing left',draw(.5).length===0)}
cast();for(let i=0;i<8;i++)tick();held='minecraft:stick';for(let i=0;i<8;i++)tick();expect('another weapon ends it',draw(.5).length===0)
expect('sparks '+sparks,sparks>0);expect('no errors '+errors.slice(0,3).join(' | '),errors.length===0);process.exit(bad?1:0)

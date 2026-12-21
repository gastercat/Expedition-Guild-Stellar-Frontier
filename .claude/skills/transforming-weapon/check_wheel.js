// Draws the transform wheel with stand-ins for the game and picks from it:
//   node .claude/skills/transforming-weapon/check_wheel.js
// Fails when a text or icon leaves the ring, when the wheel does not follow the
// forms the weapon carries, or when the pose stack is left open.
const fs=require('fs');const read=f=>fs.readFileSync('kubejs/'+f,'utf8');let bad=0;const expect=(m,a)=>{console.log(a?'ok':'FAIL',m);if(!a)bad++};
const global={EG_FORM_COOLDOWN_ITEM:id=>id==='egsf:triform_greatsword'?'egsf:triform_sweep_cooldown':id};const none=()=>{};
const list=read('startup_scripts/eg_vanguard_forms_model.js').match(/global\.EG_FORM_SETS = \[[\s\S]*?\n\]\n/)[0];new Function('global',list)(global);
new Function('global','StartupEvents',read('startup_scripts/eg_vanguard_forms_bench.js'))(global,{registry:none});new Function('global','ForgeEvents',read('startup_scripts/eg_vanguard_forms_shoot.js'))(global,{onEvent:none});
const set=global.EG_FORM_SETS[0];const DRAW='drawString(net.minecraft.client.gui.Font,java.lang.String,float,float,int,boolean)';
const wide=t=>[...t].reduce((a,c)=>a+(c.charCodeAt(0)>255?9:6),0);let log=[],sent=[],mouse=[0,0],held,cool=true;
const pose={d:0,at:[[0,0]],pushPose(){this.d++;this.at.push([...this.at.at(-1)])},popPose(){this.d--;this.at.pop()},translate(x,y){this.at.at(-1)[0]+=x;this.at.at(-1)[1]+=y},scale:none};
const g={pose:()=>pose,blit:(...a)=>{if(a.length!==9||!a[0])throw Error('blit');log.push({ring:a[0].id,wide:a[7]})},renderItem:s=>log.push({icon:s.id,x:pose.at.at(-1)[0],y:pose.at.at(-1)[1]}),[DRAW]:(f,t,x,y,c,s)=>{if(typeof t!=='string'||isNaN(x+y))throw Error('text');if(s)log.push({text:t,x,y,w:wide(t)});return x+wide(t)}};
const player={isAlive:()=>true,getMainHandItem:()=>held,sendData:(c,d)=>sent.push(d.form),getCooldowns:()=>({getCooldownPercent:(i,p)=>cool?.9-p/240:0})};let down=false;
const mc={player,screen:null,font:{},getWindow:()=>({getGuiScaledWidth:()=>600,getGuiScaledHeight:()=>340,getScreenWidth:()=>600,getScreenHeight:()=>340}),mouseHandler:{xpos:()=>300+mouse[0],ypos:()=>170+mouse[1],releaseMouse:none,grabMouse:none}};
class RL{constructor(a,b){this.id=b}}const classes={'net.minecraft.client.Minecraft':{getInstance:()=>mc},'net.minecraft.resources.ResourceLocation':RL,'com.mojang.blaze3d.systems.RenderSystem':{enableBlend:none},'io.redspace.ironsspellbooks.gui.overlays.SpellWheelOverlay':{instance:{active:false}}};
const errors=[];const net={};let tick;const env={global,Java:{loadClass:n=>classes[n]},Item:{of:id=>({id,getId:()=>id,getItem:()=>id,getOrCreateTag:()=>({putString:none})})},ClientEvents:{tick:f=>tick=f},NetworkEvents:{dataReceived:(c,f)=>net[c]=f},Text:{},console:{error:m=>errors.push(m)}};
new Function(...Object.keys(env),read('client_scripts/eg_vanguard_forms_wheel.js'))(...Object.values(env));global.EG_FORM_WHEEL_KEY={isDown:()=>down};
const know=t=>net.egsf_triform_known({data:{getString:()=>t}});know('0,1,2,3,4,5,6,7');
const weapon=(n,forms)=>({isEmpty:()=>false,getId:()=>set[n].id,nbt:{getString:k=>k==='EgForms'?forms:''}});
for(const [forms,want] of [['',[0,1,2,3]],['4,2,0,1',[4,2,0,1]],['3,4,1,2',[3,4,1,2]]])for(const now of [0,4]){
  held=weapon(now,forms);log=[];global.EG_FORM_WHEEL_OPEN=true;mouse=[0,0];global.EG_FORM_WHEEL_DRAW(g);
  expect(`carries ${want}, holds ${now}: icons in order`,log.filter(e=>e.icon).map(e=>e.icon).join()===want.map(n=>set[n].id).join()&&log[0].ring.endsWith('_4.png')&&log[0].wide===800);
  expect('  middle names the form in hand',log.some(e=>e.text&&e.text.startsWith(set[now].name+'：')));
  const out=log.filter(e=>e.text&&!e.text.includes('：')&&!/[◆◇]/.test(e.text)).filter(e=>[[e.x,e.y],[e.x+e.w,e.y],[e.x,e.y+8],[e.x+e.w,e.y+8]].some(([x,y])=>Math.hypot(x-300,y-170)>80));expect('  names stay on the ring '+out.map(e=>e.text),!out.length);
  global.EG_FORM_WHEEL_OPEN=false;want.forEach((n,i)=>{sent=[];down=true;tick({player});mouse=[Math.sin(i*Math.PI/2)*50,-Math.cos(i*Math.PI/2)*50];down=false;tick({player});if(String(sent)!==(n===now?'':String(n))){expect(`  part ${i} picks ${n}, sent ${sent}`,false)}});
}
// learning: one form opens nothing, two share the ring, unknown ones stay out
const opens=()=>{down=true;for(let i=0;i<9;i++)tick({player});const o=global.EG_FORM_WHEEL_OPEN;down=false;tick({player});return o};
know('');held=weapon(1,'');expect('nothing learned: no wheel',!opens());know('0,1');expect('two forms: opens',opens());log=[];global.EG_FORM_WHEEL_OPEN=true;global.EG_FORM_WHEEL_DRAW(g);global.EG_FORM_WHEEL_OPEN=false;
expect('two icons, ring of two',log.filter(e=>e.icon).map(e=>e.icon).join()===[0,1].map(n=>set[n].id).join()&&log[0].ring.endsWith('_2.png'));
held=weapon(0,'');sent=[];down=true;tick({player});mouse=[0,50];down=false;tick({player});expect('the lower half picks the second: '+sent,String(sent)==='1');held=weapon(0,'6,5,1,0');sent=[];mouse=[0,0];down=true;tick({player});mouse=[0,-50];down=false;tick({player});expect('unknown ones are left out, order kept: '+sent,String(sent)==='1');know('0,1,2,3,4,5,6,7');
// the crossbow: a tap of the key reloads, holding it opens the wheel
held={isEmpty:()=>false,getId:()=>'tacz:modern_kinetic_gun',nbt:{getString:k=>k==='GunId'?'egsf:setting_sun':''}};sent=[];mouse=[0,-50];down=true;for(let i=0;i<4;i++)tick({player});expect('gun: a tap opens nothing',!global.EG_FORM_WHEEL_OPEN);down=false;tick({player});down=true;for(let i=0;i<7;i++)tick({player});expect('gun: holding opens it',global.EG_FORM_WHEEL_OPEN);down=false;tick({player});expect('gun: picks',String(sent)==='0');
held={isEmpty:()=>false,getId:()=>'tacz:modern_kinetic_gun',nbt:{getString:k=>k==='GunId'?'tacz:glock_17':''}};down=true;for(let i=0;i<9;i++)tick({player});expect('another gun: no wheel',!global.EG_FORM_WHEEL_OPEN);down=false;tick({player});
expect('pose stack closed',pose.d===0);expect('no errors '+errors[0],!errors.length);process.exit(bad?1:0);

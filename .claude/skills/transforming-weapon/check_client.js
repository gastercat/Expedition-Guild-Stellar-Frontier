// Runs the weapon's client scripts against stand-ins for the game:
//   node .claude/skills/transforming-weapon/check_client.js kubejs/client_scripts/eg_vanguard_forms_pose.js
// Fails when a script function is handed to a Java object (that crashed the game on
// every swing, 2026-12-19), when the chain blade's head does not run out on a swing,
// or when a skill has no move.
const fs=require('fs');const file=process.argv[2];let bad=0;const fail=m=>{bad++;console.log('FAIL',m)};
const strict=name=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>name:k==='prototype'?t.prototype:strict(name+'.'+String(k)),construct:(t,a)=>{a.forEach(x=>typeof x==='function'&&!x.java&&fail('function given to new '+name));const o=strict('new '+name);return o},apply:(t,s,a)=>{a.forEach(x=>{if(typeof x==='function'&&!String(x).startsWith('function(){}'))fail('function given to '+name)});return strict(name+'()')}});
let upswing=0,now=1e6,sent=[],played=[];const hooks={tick:[],net:{}};
class Map2{constructor(){this.m=new Map()}get(k){return this.m.get(k)||null}put(k,v){this.m.set(k,v)}}
class Layer{setAnimation(a){if(a)played.push(a.name)}} class Player2{constructor(a){this.name=a.name}setFirstPersonMode(){}setFirstPersonConfiguration(){}}
const mc={screen:null,getUpswingTicks:()=>upswing,mouseHandler:{},options:{keyAttack:{isDown:()=>button}}};let button=false,strength=1;
const classes={'dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess':{getPlayerAnimLayer:()=>({addAnimLayer(){}})},'dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry':{getAnimation:r=>({name:r.id})},
 'dev.kosmx.playerAnim.api.layered.ModifierLayer':Layer,'dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer':Player2,'net.minecraft.resources.ResourceLocation':class{constructor(a,b){this.id=b?a+':'+b:a}},'java.util.WeakHashMap':Map2,'net.minecraft.client.Minecraft':{getInstance:()=>mc}};
const ids=['sword','greatsword','spear','chain','banner','scythe','crossbow'].map(x=>'egsf:triform_'+x);const global={EG_FORM_SETS:[ids.map(id=>({id,name:id,note:''}))]};
const errors=[];const env={global,Java:{loadClass:n=>classes[n]||strict(n)},ClientEvents:{tick:f=>hooks.tick.push(f)},NetworkEvents:{dataReceived:(c,f)=>hooks.net[c]=f},Item:{},Text:{},Date:{now:()=>now},console:{error:m=>errors.push(m),info(){}}};
for(const f of [file.replace('_pose','_morph'),file.replace('_pose','_shoot'),file]){const src=fs.readFileSync(f==='-'?0:f,'utf8');new Function(...Object.keys(env),src)(...Object.values(env))}
let held='egsf:triform_chain';const stack=()=>({isEmpty:()=>false,getId:()=>held,nbt:null});const empty={isEmpty:()=>true,getId:()=>'minecraft:air',nbt:null};
const player={getId:()=>7,getMainHandItem:stack,getOffhandItem:()=>empty,isUsingItem:()=>false,getUseItem:()=>empty,isShiftKeyDown:()=>false,onGround:()=>true,getYaw:()=>0,addMotion(){},isPlayer:()=>true,getAttackStrengthScale:()=>strength,isAlive:()=>true,resetAttackStrengthTicker:()=>{strength=0},getCurrentItemAttackStrengthDelay:()=>15.4,sendData:(c,d)=>sent.push([c,d])};
player.level={getTime:()=>100,getPlayers:()=>[player],getEntity:()=>player};
const tick=()=>{hooks.tick.forEach(f=>f({player}));now+=50};const expect=(m,a)=>a?console.log('ok',m):fail(m);
const swing=()=>{let out=0;for(upswing=8;upswing>0;upswing--){tick();out=Math.max(out,global.EG_FORM_WHIP(player))}for(let i=0;i<8;i++){tick();out=Math.max(out,global.EG_FORM_WHIP(player))}return out};
tick();let o=swing();expect('chain blade: head runs out '+o.toFixed(2),o===1);expect('told the server once',sent.length===1&&sent[0][1].blow>=300&&sent[0][1].blow<=450);expect('head is back',global.EG_FORM_WHIP(player)===0);
o=swing();expect('second swing too',o===1&&sent.length===2);held='minecraft:iron_sword';o=swing();expect('another weapon: nothing',o===0&&sent.length===2);
held='egsf:triform_chain';hooks.net['egsf_triform_whip']({player,data:{getInt:k=>k==='id'?7:400}});now+=400;expect('seen by others',global.EG_FORM_WHIP(player)===1);
for(const s of ['sweep','spin','thrust','whirl','plant','reap','shot','pin']){hooks.net['egsf_triform_skill']({player,data:{getInt:()=>7,getString:()=>s}});for(let i=0;i<20;i++)tick()}
expect('skill moves '+played.join(','),played.length>=8);const flag={isEmpty:()=>false,getId:()=>'egsf:triform_banner',nbt:{contains:()=>true,getLong:()=>100,getByte:()=>1}};const waves=new Set();let still=true;const t0=now;
for(;now<t0+700;now+=50)if(global.EG_FORM_WAVE(flag,null,player,7+2)!==0)still=false;now=t0+800;for(let i=0;i<30;i++,now+=50)waves.add(global.EG_FORM_WAVE(flag,null,player,7+2));
expect('banner is still during the change',still);expect('then waves in six steps',waves.size===6);expect('waves with no holder (planted)',global.EG_FORM_WAVE({...flag,nbt:null},null,null,0)>=0);
const shots=()=>sent.filter(s=>s[0]==='egsf_triform_shoot').length;mc.player=player;
held='egsf:triform_crossbow';const bow={isEmpty:()=>false,getId:()=>held,nbt:null};const empty1=()=>global.EG_FORM_EMPTY(bow,null,player,9);now+=5000;expect('bolt on the string',empty1()===0);
hooks.net['egsf_triform_skill']({player,data:{getInt:()=>7,getString:()=>'shot'}});expect('gone after a shot',empty1()===1);now+=15.4*40+1;expect('and back for the next',empty1()===0);
held='minecraft:iron_sword';strength=1;button=true;expect('other weapons keep their click',global.EG_FORM_TRIGGER()===false);tick();expect('and do not shoot',shots()===0);
held='egsf:triform_crossbow';button=false;tick();expect('no click, no shot',shots()===0);expect('a click is taken',global.EG_FORM_TRIGGER()===true);tick();expect('a short click shoots once',shots()===1);for(let i=0;i<9;i++)tick();expect('and not again',shots()===1);
button=true;tick();expect('not while loading',shots()===1);strength=1;tick();tick();expect('held: the next when ready',shots()===2);strength=1;mc.screen={};tick();expect('not with a screen open',shots()===2);mc.screen=null;global.EG_FORM_WHEEL_OPEN=true;tick();expect('not with the wheel open',shots()===2);global.EG_FORM_WHEEL_OPEN=false;button=false;held='egsf:triform_banner';
expect('no errors '+errors.slice(0,2).join(' | '),errors.length===0);process.exit(bad?1:0)

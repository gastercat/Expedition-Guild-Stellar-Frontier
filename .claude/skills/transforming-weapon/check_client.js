// Runs the weapon's client scripts against stand-ins for the game:
//   node .claude/skills/transforming-weapon/check_client.js kubejs/client_scripts/eg_vanguard_forms_pose.js
// Fails when a script function is handed to a Java object (that crashed the game on
// every swing, 2026-12-19), when the chain blade's head does not run out on a swing,
// or when a skill has no move, also after the player died once.
const fs=require('fs');const file=process.argv[2];let bad=0;const fail=m=>{bad++;console.log('FAIL',m)};
const strict=name=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>name:k==='prototype'?t.prototype:strict(name+'.'+String(k)),construct:(t,a)=>{a.forEach(x=>typeof x==='function'&&!x.java&&fail('function given to new '+name));const o=strict('new '+name);return o},apply:(t,s,a)=>{a.forEach(x=>{if(typeof x==='function'&&!String(x).startsWith('function(){}'))fail('function given to '+name)});return strict(name+'()')}});
let upswing=0,now=1e6,sent=[],played=[];const hooks={tick:[],net:{}};
// like the game's: entities are equal when their ids are
class Map2{constructor(){this.e=[]}i(k){return this.e.findIndex(x=>x[0]===k||(k.getId&&x[0].getId&&x[0].getId()===k.getId()))}get(k){const i=this.i(k);return i<0?null:this.e[i][1]}put(k,v){const i=this.i(k);if(i<0)this.e.push([k,v]);else this.e[i][1]=v}}
class Layer{setAnimation(a){if(a&&this.on===stackOf(hooks.body))played.push(a.name)}} const stacks=new Map();const stackOf=p=>{if(!stacks.has(p)){const s={addAnimLayer(n,l){l.on=s}};stacks.set(p,s)}return stacks.get(p)}; class Player2{constructor(a){this.name=a.name}setFirstPersonMode(){}setFirstPersonConfiguration(){}}
const mc={screen:null,getUpswingTicks:()=>upswing,mouseHandler:{}};
const classes={'dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess':{getPlayerAnimLayer:stackOf},'dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry':{getAnimation:r=>({name:r.id})},
 'dev.kosmx.playerAnim.api.layered.ModifierLayer':Layer,'dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer':Player2,'net.minecraft.resources.ResourceLocation':class{constructor(a,b){this.id=b?a+':'+b:a}},'java.util.WeakHashMap':Map2,'net.minecraft.client.Minecraft':{getInstance:()=>mc}};
const ids=['sword','greatsword','spear','chain','banner','scythe','crossbow','twin'].map(x=>'egsf:triform_'+x);const global={EG_FORM_SETS:[ids.map(id=>({id,name:id,note:''}))]};
const errors=[];const env={global,Java:{loadClass:n=>classes[n]||strict(n)},ClientEvents:{tick:f=>hooks.tick.push(f)},NetworkEvents:{dataReceived:(c,f)=>hooks.net[c]=f},Item:{},Text:{},Date:{now:()=>now},console:{error:m=>errors.push(m),info(){}}};
for(const f of [file.replace('_pose','_morph'),file]){const src=fs.readFileSync(f==='-'?0:f,'utf8');new Function(...Object.keys(env),src)(...Object.values(env))}
let held='egsf:triform_chain';const stack=()=>({isEmpty:()=>false,getId:()=>held,nbt:null});const empty={isEmpty:()=>true,getId:()=>'minecraft:air',nbt:null};
const player={getId:()=>7,getMainHandItem:stack,getOffhandItem:()=>empty,isUsingItem:()=>false,getUseItem:()=>empty,isShiftKeyDown:()=>false,onGround:()=>true,getYaw:()=>0,addMotion(){},setMotion(x,y,z){dash.push(z)},isPassenger:()=>false,isPlayer:()=>true,getAttackStrengthScale:()=>1,getCurrentItemAttackStrengthDelay:()=>15.4,sendData:(c,d)=>sent.push([c,d])};
player.level={getTime:()=>100,getPlayers:()=>[player],getEntity:()=>hooks.body};hooks.body=player;
const dash=[];const tick=()=>{hooks.tick.forEach(f=>f({player}));now+=50};const expect=(m,a)=>a?console.log('ok',m):fail(m);
const swing=()=>{let out=0;for(upswing=8;upswing>0;upswing--){tick();out=Math.max(out,global.EG_FORM_WHIP(player))}for(let i=0;i<8;i++){tick();out=Math.max(out,global.EG_FORM_WHIP(player))}return out};
tick();let o=swing();expect('chain blade: head runs out '+o.toFixed(2),o===1);expect('told the server once',sent.length===1&&sent[0][1].blow>=300&&sent[0][1].blow<=450);expect('head is back',global.EG_FORM_WHIP(player)===0);
o=swing();expect('second swing too',o===1&&sent.length===2);held='minecraft:iron_sword';o=swing();expect('another weapon: nothing',o===0&&sent.length===2);
held='egsf:triform_chain';hooks.net['egsf_triform_whip']({player,data:{getInt:k=>k==='id'?7:400}});now+=400;expect('seen by others',global.EG_FORM_WHIP(player)===1);
for(const s of ['sweep','spin','thrust','whirl','plant','reap','dash','counter','starburst','bash']){hooks.net['egsf_triform_skill']({player,data:{getInt:()=>7,getString:()=>s}});for(let i=0;i<20;i++)tick()}
expect('skill moves '+played.join(','),played.length>=7);
// what the left hand holds asks the weapon where it came from
{const was=held;held='egsf:triform_twin';const weapon={isEmpty:()=>false,getId:()=>held,nbt:{getByte:()=>3}};const who={...player,getMainHandItem:()=>weapon};expect('dusk and shield follow the weapon',global.EG_FORM_FROM({getId:()=>'egsf:triform_dusk',nbt:null},who)===3&&global.EG_FORM_FROM({getId:()=>'egsf:triform_shield',nbt:null},who)===3&&global.EG_FORM_FROM(weapon)===3);held=was}
// the arms of a change between 永晝 and 晨昏
for(const [from,to,want] of [[0,'twin','spread'],[7,'sword','spread_back'],[1,'sword','spread_back'],[1,'twin','dock_back'],[7,'greatsword','dock']]){const p2={...player,getMainHandItem:()=>({isEmpty:()=>false,getId:()=>'egsf:triform_'+to,nbt:{contains:()=>true,getLong:()=>100,getByte:()=>from}})};p2.level={getTime:()=>100,getPlayers:()=>[p2],getEntity:()=>p2};const body=hooks.body;hooks.body=p2;played.length=0;hooks.tick.forEach(f=>f({player:p2}));hooks.body=body;expect(`arms ${from} to ${to}: ${played}`,played.join()==='egsf:triform_'+want)}
const reborn={...player};hooks.body=reborn;played.length=0;for(const s of ['sweep','reap'])hooks.net['egsf_triform_skill']({player:reborn,data:{getInt:()=>7,getString:()=>s}});expect('the dash pushes ahead '+dash.length+' ticks, then lets go',dash.length===6&&dash[0]>1&&dash[5]<.5);expect('skill moves after a death '+played.join(','),played.length===2);const flag={isEmpty:()=>false,getId:()=>'egsf:triform_banner',nbt:{contains:()=>true,getLong:()=>100,getByte:()=>1}};const waves=new Set();let still=true;const t0=now;
for(;now<t0+700;now+=50)if(global.EG_FORM_WAVE(flag,null,player,7+2)!==0)still=false;now=t0+800;for(let i=0;i<30;i++,now+=50)waves.add(global.EG_FORM_WAVE(flag,null,player,7+2));
expect('banner is still during the change',still);expect('then waves in six steps',waves.size===6);expect('waves with no holder (planted)',global.EG_FORM_WAVE({...flag,nbt:null},null,null,0)>=0);
expect('no errors '+errors.slice(0,2).join(' | '),errors.length===0);process.exit(bad?1:0)

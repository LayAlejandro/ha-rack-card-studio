// One ephemeral context per Rack (or standalone Unit/Cluster/Panel).
const alternate=/^alternate_state_([a-z0-9]+)_([a-z0-9]+)_([a-z0-9]+)_(.+)$/;
export class PSTContext extends EventTarget {
 constructor(){super();this.positions=new Map();this.groups=new Map();this.serial=0;}
 activate(panel,action){
  const id=`${panel}.${action.id}`,states=action.states;
  if(!Array.isArray(states)||!states.length)return;
  const next=((this.positions.get(id)??-1)+1)%states.length;
  this.positions.set(id,next);const state=states[next];
  this.groups.set(`${action.primary}_${action.secondary}`,{state,serial:++this.serial});
  this.dispatchEvent(new Event('change'));return state;
 }
}
// Appearance maps inside one component share precedence. Nested component records
// (Panel components and grid positions) remain independent.
const boundaries=new Set(['components','ports','panels','actions','units','clusters','config']);
function latest(value,context){
 let chosen=null;
 function visit(v){if(!v||typeof v!=='object')return;if(Array.isArray(v)){v.forEach(visit);return;}
  for(const [k,item] of Object.entries(v)){const m=alternate.exec(k);if(m){const g=context?.groups.get(`${m[1]}_${m[2]}`);if(g&&(!chosen||g.serial>chosen.serial))chosen=g;}else if(!boundaries.has(k))visit(item);}
 }visit(value);return chosen;
}
export function resolved(value,context,selected=undefined){
 if(Array.isArray(value))return value.map(v=>resolved(v,context,selected));
 if(!value||typeof value!=='object')return value;
 const chosen=selected===undefined?latest(value,context):selected,result={};
 for(const [k,v] of Object.entries(value)){
  if(alternate.test(k))continue;
  if(k==='config')result[k]=v;
  else if(k==='ports')result[k]=Object.fromEntries(Object.entries(v).map(([key,port])=>[key,resolved(port,context)]));
  else if(boundaries.has(k))result[k]=resolved(v,context);
  else result[k]=resolved(v,context,chosen);
 }
 if(chosen&&chosen.state!=='default')for(const [k,v] of Object.entries(value)){
  const m=alternate.exec(k);if(m&&context?.groups.get(`${m[1]}_${m[2]}`)===chosen&&m[3]===chosen.state)result[m[4]]=resolved(v,context,chosen);
 }
 return result;
}
export function contextFor(node){if(!node.pstContext){node.pstContext=new PSTContext();node.ownsPST=true;}return node.pstContext;}
export function releasePST(node){node.stopPST?.();if(node.ownsPST){node.pstContext=null;node.ownsPST=false;}}
export function watchPST(node,callback){const context=contextFor(node);node.stopPST?.();context.addEventListener('change',callback);node.stopPST=()=>context.removeEventListener('change',callback);}
export function mountPanel(parent,placement,owner){
 const node=document.createElement('rackcardstudio-panel');node.pstContext=contextFor(owner);node.className='nested-panel';node.dataset.panelId=placement.panel_id;
 node.style.cssText=`position:absolute;left:${placement.x}px;top:${placement.y}px;width:max-content;max-width:none;display:block;`;
 node.setConfig({panel_id:placement.panel_id});node.setInheritedLanguage(owner.localeLanguage??'en');node.hass=owner._hass;parent.append(node);return node;
}
export async function scopedCSS(root,record){
 let css=record.css??'';
 if(record.css_file){const response=await fetch(record.css_file,{credentials:'same-origin'});if(!response.ok)throw Error('Cannot load custom CSS');css=(await response.text())+'\n'+css;}
 if(/@import|:host|::part|::slotted|\b(?:scale|zoom)\s*:|transform\s*:[^;{}]*\bscale(?:X|Y|3d)?\s*\(/i.test(css))throw Error('Custom CSS may not target the card boundary or import styles');
 const style=document.createElement('style');style.textContent=css;root.append(style);
}
// A Panel action can be activated via a DOM event, including user-defined triggers.
// Native gestures choose the innermost Panel with a matching action.
export function wireActions(panel,element,record){
 const actions=record.actions??[];if(!actions.length)return ()=>{};
 let tapTimer=null,holdTimer=null,held=false,start=null;
 const matching=trigger=>actions.find(a=>a.trigger===trigger);
 const owns=(event,trigger)=>{for(const node of event.composedPath()){if(node===panel)return true;if(node.localName==='rackcardstudio-panel'&&node.panel?.actions?.some(a=>a.trigger===trigger))return false;}return true;};
 const run=async action=>{if(!action||action.action==='none')return;
  try{if(action.action==='select_state')contextFor(panel).activate(record.panel_id,action);
   else if(action.action==='javascript'){const module=await import(action.script);if(typeof module.default!=='function')throw Error('Script requires a default function');await module.default({panel,action,hass:panel._hass});}
  }catch(error){console.error('RackCardStudio Panel action failed',error);}
 };
 const handlers=[];const listen=(target,type,fn,capture=false)=>{target.addEventListener(type,fn,capture);handlers.push(()=>target.removeEventListener(type,fn,capture));};
 const anyMatching=(event,trigger)=>event.composedPath().some(n=>n.localName==='rackcardstudio-panel'&&n.panel?.actions?.some(a=>a.trigger===trigger));
 const clearHold=()=>{clearTimeout(holdTimer);holdTimer=null;start=null;};
 const clearTap=()=>{clearTimeout(tapTimer);tapTimer=null;};
 listen(element,'pointerdown',e=>{held=false;if(!owns(e,'hold')||!matching('hold')||e.button!==0)return;start=[e.clientX,e.clientY];holdTimer=setTimeout(()=>{held=true;clearTap();run(matching('hold'));},550);});
 listen(element,'pointermove',e=>{if(start&&Math.hypot(e.clientX-start[0],e.clientY-start[1])>10)clearHold();});
 for(const name of ['pointerup','pointercancel','pointerleave','lostpointercapture'])listen(element,name,clearHold);
 listen(element,'click',e=>{if(held){held=false;clearTap();e.stopImmediatePropagation();e.preventDefault();}},true);
 listen(element,'click',e=>{const tap=matching('tap'),dbl=anyMatching(e,'double_tap');if(!tap||!owns(e,'tap'))return;e.stopPropagation();if(dbl){if(tapTimer!==null){clearTap();return;}tapTimer=setTimeout(()=>{tapTimer=null;run(tap);},280);}else run(tap);});
 listen(element,'dblclick',e=>{const action=matching('double_tap');if(held||!action)return;e.stopPropagation();clearTap();run(action);});
 listen(panel,'rcs-action',e=>{if(e.target!==panel)return;const action=actions.find(a=>a.id===(e.detail?.action_id??record.default_action_id));if(action){e.stopPropagation();run(action);}});
 if(matching('tap')){element.tabIndex=0;element.setAttribute('role','button');listen(element,'keydown',e=>{if(e.target===element&&(e.key==='Enter'||e.key===' ')){e.preventDefault();run(matching('tap'));}});}
 return ()=>{clearTap();clearHold();handlers.forEach(fn=>fn());};
}

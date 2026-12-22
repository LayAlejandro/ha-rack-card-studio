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
const boundaries=new Set(['components','panels','actions','units','clusters']);
const literalMaps=new Set(['config','colors','status_maps','default_colors','entities','entity_units']);
const structuredMaps=new Set(['bindings','ports','zone_overrides','pill_labels']);
function latest(value,context){
 let chosen=null;
 function visit(v){if(!v||typeof v!=='object')return;if(Array.isArray(v)){v.forEach(visit);return;}
  for(const [k,item] of Object.entries(v)){const m=alternate.exec(k);if(m){const g=context?.groups.get(`${m[1]}_${m[2]}`);if(g&&(!chosen||g.serial>chosen.serial))chosen=g;}
   else if(structuredMaps.has(k)&&k!=='ports')Object.values(item).forEach(visit);
   else if(!boundaries.has(k)&&!literalMaps.has(k)&&k!=='ports')visit(item);}
 }visit(value);return chosen;
}
export function resolved(value,context,selected=undefined){
 if(Array.isArray(value))return value.map(v=>resolved(v,context,selected));
 if(!value||typeof value!=='object')return value;
 const chosen=selected===undefined?latest(value,context):selected,result=Object.create(null);
 function field(k,v){if(literalMaps.has(k))return v;if(structuredMaps.has(k))return Object.fromEntries(Object.entries(v).map(([key,item])=>[key,resolved(item,context,k==='ports'?undefined:chosen)]));return resolved(v,context,boundaries.has(k)?undefined:chosen);}
 for(const [k,v] of Object.entries(value)){if(!alternate.test(k))result[k]=field(k,v);}
 if(chosen&&chosen.state!=='default')for(const [k,v] of Object.entries(value)){
  const m=alternate.exec(k);if(m&&context?.groups.get(`${m[1]}_${m[2]}`)===chosen&&m[3]===chosen.state)result[m[4]]=field(m[4],v);
 }
 return result;
}
export function contextFor(node){if(!node.pstContext){node.pstContext=new PSTContext();node.ownsPST=true;}return node.pstContext;}
export function releasePST(node){node.stopPST?.();if(node.ownsPST){node.pstContext=null;node.ownsPST=false;}}
export function watchPST(node,callback){const context=contextFor(node);node.stopPST?.();context.addEventListener('change',callback);node.stopPST=()=>context.removeEventListener('change',callback);}
export function mountPanel(parent,placement,owner){
 const node=document.createElement('rackcardstudio-panel');node.pstContext=contextFor(owner);node.registrySwitch=owner.registrySwitch;node.className='nested-panel';node.dataset.panelId=placement.panel_id;
 node.style.cssText=`position:absolute;left:${placement.x}px;top:${placement.y}px;width:max-content;max-width:none;display:block;`;
 node.setConfig({panel_id:placement.panel_id});node.setInheritedLanguage(owner.localeLanguage??'en');node.hass=owner._hass;parent.append(node);return node;
}
export async function scopedCSS(root,record,isCurrent=()=>true){
 let css=record.css??'';
 if(record.css_file){try{const response=await fetch(record.css_file,{credentials:'same-origin'});if(!response.ok)throw Error('Cannot load custom CSS');css=(await response.text())+'\n'+css;}catch(error){if(!isCurrent())return;throw error;}}
 if(!isCurrent())return;
 if(/@import|:host|::part|::slotted|\b(?:scale|zoom)\s*:|transform\s*:[^;{}]*\bscale(?:X|Y|3d)?\s*\(/i.test(css))throw Error('Custom CSS may not target the card boundary or import styles');
 if(!isCurrent())return;const style=document.createElement('style');style.textContent=css;root.append(style);
}
// A Panel action can be activated via a DOM event, including user-defined triggers.
// Native gestures choose the innermost Panel with a matching action.
const gestureEvents=new WeakSet();
const DOUBLE_TAP_MS=500;
function cancelPending(context){if(context.pendingGesture){clearTimeout(context.pendingGesture.timer);context.pendingGesture=null;}}
export function wireActions(panel,element,record){
 const actions=record.actions??[];if(!actions.length)return ()=>{};
 const context=contextFor(panel);let holdTimer=null,start=null,active=true;
 const matching=trigger=>actions.find(a=>a.trigger===trigger);
 const owner=(event,trigger)=>event.composedPath().find(node=>node.localName==='rackcardstudio-panel'&&node.panel?.actions?.some(a=>a.trigger===trigger));
 const run=async action=>{if(!active||!action||action.action==='none')return;
  try{if(action.action==='select_state')context.activate(record.panel_id,action);
   else if(action.action==='javascript'){const module=await import(action.script);if(active&&typeof module.default==='function')await module.default({panel,action,hass:panel._hass});else if(active)throw Error('Script requires a default function');}
  }catch(error){console.error('RackCardStudio Panel action failed',error);}
 };
 panel.runPanelAction=trigger=>run(matching(trigger));
 const handlers=[];const listen=(target,type,fn,capture=false)=>{target.addEventListener(type,fn,capture);handlers.push(()=>target.removeEventListener(type,fn,capture));};
 const clearHold=()=>{clearTimeout(holdTimer);holdTimer=null;start=null;};
 listen(element,'pointerdown',e=>{if(e.button!==0)return;context.suppressGestureClick=false;if(owner(e,'hold')!==panel)return;clearHold();start=[e.clientX,e.clientY];holdTimer=setTimeout(()=>{context.suppressGestureClick=true;cancelPending(context);run(matching('hold'));},550);});
 listen(element,'pointermove',e=>{if(start&&Math.hypot(e.clientX-start[0],e.clientY-start[1])>10)clearHold();});
 for(const name of ['pointerup','pointercancel','pointerleave','lostpointercapture'])listen(element,name,clearHold);
 listen(element,'click',e=>{
  if(gestureEvents.has(e))return;gestureEvents.add(e);
  if(context.suppressGestureClick){context.suppressGestureClick=false;cancelPending(context);e.stopPropagation();e.preventDefault();return;}
  const tap=owner(e,'tap'),dbl=owner(e,'double_tap');if(!tap&&!dbl)return;e.stopPropagation();
  const pending=context.pendingGesture;
  if(pending&&pending.tap===tap&&pending.dbl===dbl&&dbl&&performance.now()-pending.time<=DOUBLE_TAP_MS){cancelPending(context);dbl.runPanelAction?.('double_tap');return;}
  if(pending){cancelPending(context);pending.tap?.runPanelAction?.('tap');}
  if(!dbl){tap?.runPanelAction?.('tap');return;}
  const gesture={tap,dbl,time:performance.now(),timer:null};context.pendingGesture=gesture;
  gesture.timer=setTimeout(()=>{if(context.pendingGesture!==gesture)return;context.pendingGesture=null;tap?.runPanelAction?.('tap');},DOUBLE_TAP_MS);
 });
 // Native dblclick timing is platform-dependent. Only our bounded click pair executes an action.
 listen(element,'dblclick',e=>{if(owner(e,'double_tap'))e.stopPropagation();});
 listen(panel,'rcs-action',e=>{if(e.target!==panel)return;const action=actions.find(a=>a.id===(e.detail?.action_id??record.default_action_id));if(action){e.stopPropagation();run(action);}});
 if(matching('tap')){element.tabIndex=0;element.setAttribute('role','button');listen(element,'keydown',e=>{if(e.target===element&&(e.key==='Enter'||e.key===' ')){e.preventDefault();cancelPending(context);run(matching('tap'));}});}
 return ()=>{active=false;clearHold();if(context.pendingGesture?.tap===panel||context.pendingGesture?.dbl===panel)cancelPending(context);panel.runPanelAction=null;handlers.forEach(fn=>fn());};
}

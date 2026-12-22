import './rackcardstudio-translations.js';
// RackCardStudio Unit Card v0.10.0. Fixed-size equipment composition.
import { registryClient, contrastColor } from './rackcardstudio-registry.js';
import { RackCardStudioIcons } from './rackcardstudio-icons.js';
import './ethernet-port-popup.js';
import './ethernet-port.js';
import './ethernet-network-cluster.js';
import './rackcardstudio-panel.js';
import {PSTContext,contextFor,releasePST,resolved} from './pst-controls.js';

const UNIT_WIDTH=1632, U_HEIGHT=168, POST_WIDTH=96, EAR_WIDTH=84, RACK_WIDTH=1824;
const px=n=>`${n}px`;
const unitId=id=>typeof id==='string'&&/^unit_(equip|shelf|blank|cable|kvm|drawer)_[1-9][0-9]*$/.test(id);
const svgCache=new Map();
const earTypes={1:'1u-2hole',2:'2u-4hole',3:'3u-6hole',4:'4u-8hole'};
const effectiveEars=unit=>unit.rack_ears==='auto'?earTypes[unit.unit_size]:unit.rack_ears;
const earMetalColor=unit=>['blank','cable','kvm','drawer'].includes(unit.unit_type)?unit.face_color:unit.ear_color;
const visibleEars=unit=>!['none','invisible'].includes(effectiveEars(unit));
const earHoles=ears=>['none','invisible'].includes(ears)?[]:ears==='1u-3hole'?[24,84,144]:Array.from({length:Number(ears[0])},(_,i)=>[i*168+24,i*168+144]).flat();

// All source SVGs are trusted bundled artwork. Substitute only validated color
// variables, then render as isolated images (no CSS or SVG ID collisions).
function graphicUrl(name,colors={}){
 const entries=Object.entries(colors).sort(([a],[b])=>a.localeCompare(b));
 for(const [key,value] of entries)if(!/^--[a-z-]+$/.test(key)||!/^#[0-9a-f]{6}$/i.test(value))throw Error('Invalid SVG color');
 const key=JSON.stringify([name,entries]);if(svgCache.has(key))return svgCache.get(key);
 const source=RackCardStudioIcons.svg(`rackcardstudio:${name}`);if(!source)throw Error(`Missing graphic: ${name}`);
 const svg=source.replace(/var\(\s*(--[a-z-]+)\s*,\s*(#[0-9a-f]{6})\s*\)/gi,(_,variable,fallback)=>colors[variable]??fallback);
 const url=`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
 if(svgCache.size>=256)svgCache.clear();svgCache.set(key,url);return url;
}
function positioned(tag,x,y,w,h,cls){const node=document.createElement(tag);if(cls)node.className=cls;Object.assign(node.style,{position:'absolute',left:px(x),top:px(y),width:px(w),height:px(h),margin:'0',boxSizing:'border-box'});return node;}
function boxAt(x,y,w,h,color,cls){const n=positioned('div',x,y,w,h,cls);if(color)n.style.backgroundColor=color;return n;}
function graphic(name,x,y,w,h,colors,cls){const img=positioned('img',x,y,w,h,cls);img.src=graphicUrl(name,colors);img.alt='';img.draggable=false;img.style.pointerEvents='none';img.style.display='block';return img;}

// Build a complete Unit face. Mounted Units occupy the 1824 px rack opening;
// standalone units include only the ears they actually have. No screw is drawn
// unless rack settings are explicitly supplied by the Rack renderer.
function renderUnit(unit,{rack=null,hass,language='en',pstContext=new PSTContext()}={}){
 const ears=effectiveEars(unit),mounted=!!rack,hasEars=visibleEars(unit),height=U_HEIGHT*unit.unit_size;
 const bodyX=mounted?POST_WIDTH:hasEars?EAR_WIDTH:0,width=UNIT_WIDTH+bodyX*2;
 const bg=rack?.bg_color??unit.bg_color;
 const earColor=earMetalColor(unit);
 const root=boxAt(0,0,width,height,mounted?null:bg,'rcs-unit');root.style.position='relative';root.dataset.unitId=unit.unit_id;root.dataset.unitType=unit.unit_type;root.setAttribute('aria-label',unit.unit_name);root.title=[unit.unit_name,unit.description].filter(Boolean).join('\n');
 if(mounted){root.style.setProperty('--rcs-rack-bg',bg);root.style.setProperty('--rcs-rack-text',contrastColor(bg));}
 const body=boxAt(bodyX,0,UNIT_WIDTH,height,bg,'rcs-unit-body');root.append(body);
 const childCards=[];
 if(unit.unit_type==='equip'||unit.unit_type==='shelf'){
  let origin=body;
  if(unit.unit_type==='equip'){
   const perimeter=unit.perimeter!==false,outside=perimeter?unit.padding_outside:0,border=perimeter&&unit.show_border?unit.border_width:0;
   const sideOutside=hasEars?0:outside;
   const frame=boxAt(sideOutside,outside,UNIT_WIDTH-2*sideOutside,height-2*outside,unit.face_color,'rcs-unit-face');
   frame.style.border=`${border}px solid ${unit.border_color}`;
   if(hasEars){frame.style.borderLeftWidth='0';frame.style.borderRightWidth='0';}
   frame.style.borderRadius=perimeter&&unit.show_border&&!hasEars?px(unit.border_radius):'0';body.append(frame);const update=()=>{const current=resolved(unit,pstContext);frame.style.borderColor=current.border_color;};pstContext.addEventListener('change',update);update();root.rcsCleanup=()=>pstContext.removeEventListener('change',update);
   const inset=perimeter?5:0;origin=boxAt(inset,inset,UNIT_WIDTH-2*inset,height-2*inset,null,'rcs-unit-content');body.append(origin);
  }else{
   origin=boxAt(0,0,UNIT_WIDTH,height-unit.shelf_thickness,bg,'rcs-unit-content');body.append(origin);
   const shelfX=hasEars?bodyX-EAR_WIDTH:bodyX;
   root.append(boxAt(shelfX,height-unit.shelf_thickness,UNIT_WIDTH+(hasEars?2*EAR_WIDTH:0),unit.shelf_thickness,earColor,'rcs-shelf-bottom'));
  }
  for(const [category,tag,key] of [['clusters','rackcardstudio-cluster','cluster_id']]){
   for(const placement of unit[category]??[]){
    const node=document.createElement(tag);node.style.cssText=`display:block;position:absolute;left:${px(placement.horizontal_offset)};top:${px(placement.vertical_offset)};width:max-content;max-width:none;min-width:0;margin:0;`;
    node.pstContext=pstContext;node.setConfig({[key]:placement[key]});node.setInheritedLanguage(language);node.hass=hass;origin.append(node);childCards.push(node);
   }
  }
 }else if(unit.unit_type==='blank'){
  body.style.backgroundColor=unit.face_color;
  if(unit.blank_style==='solid'){
   body.append(boxAt(0,0,UNIT_WIDTH,unit.ridge_thickness,bg,'rcs-blank-ridge'),boxAt(0,height-unit.ridge_thickness,UNIT_WIDTH,unit.ridge_thickness,bg,'rcs-blank-ridge'));
  }else{
   const variant=unit.blank_style==='small_vent'?'small':'normal';
   body.style.backgroundImage=`url("${graphicUrl(`vented-panel-tile-${variant}-1u`,{'--vent-panel-bg':unit.face_color,'--vent-panel-hole':bg})}")`;
   body.style.backgroundSize='96px 168px';body.style.backgroundRepeat='repeat';
  }
 }else if(unit.unit_type==='cable'){
  const style=unit.cable_manager_style;
  if(style.startsWith('dring_')){
   const variant={dring_4:'',dring_4_solid:'-solid',dring_5:'-5ring',dring_5_solid:'-5ring-solid'}[style];
   body.append(graphic(`d-ring-velcro${variant}-${unit.unit_size}u`,0,0,UNIT_WIDTH,height,{'--d-ring-bg-color':unit.face_color,'--d-ring-strap-color':unit.strap_color,'--d-ring-hole-color':bg},'rcs-cable-face'));
  }else{
  const source=style==='brush'?`brush-panel-${unit.unit_size}u`:`slot-manager-${style==='slot_simple'?'simple':'dense'}-${unit.unit_size}u`;
  body.append(graphic(source,0,0,UNIT_WIDTH,height,{'--brush-border-color':unit.face_color,'--cable-manager-bg':unit.face_color,'--cable-manager-highlight':unit.highlight_color,'--cable-manager-notch':unit.notch_color},'rcs-cable-face'));
  }
 }else if(unit.unit_type==='kvm'){
  body.append(graphic('kvm-panel',0,0,UNIT_WIDTH,height,{'--kvm-bg-color':unit.face_color,'--kvm-handle-color':unit.handle_color,'--kvm-eject-color':unit.eject_color},'rcs-kvm-face'));
 }else if(unit.unit_type==='drawer'){
  body.append(graphic(`storage-drawer-${unit.unit_size}u`,0,0,UNIT_WIDTH,height,{'--drawer-bg-color':unit.face_color,'--drawer-lock-color':unit.lock_color},'rcs-drawer-face'));
 }
 if(hasEars){
  const colors={'--rack-metal-color':earColor,'--rack-hole-color':bg};
  root.append(graphic(`rack-ear-left-${ears}`,bodyX-EAR_WIDTH,0,EAR_WIDTH,height,colors,'rcs-ear'),graphic(`rack-ear-right-${ears}`,bodyX+UNIT_WIDTH,0,EAR_WIDTH,height,colors,'rcs-ear'));
  if(mounted){
   const steel={'--bolt-head-color':rack.steel_color};
   earHoles(ears).forEach((cy,index)=>{if(unit.screw_pairs[index]){
    const left=bodyX-EAR_WIDTH+58,right=bodyX+UNIT_WIDTH+26;
    for(const cx of [left,right]){const screw=graphic(`rack-screw-${rack.screw_type}`,cx-18,cy-18,36,36,steel,'rcs-screw');screw.dataset.pair=String(index+1);root.append(screw);}
   }});
  }
 }
 return {root,childCards};
}

class RegistryDisplay extends HTMLElement{
 constructor(){super();this.attachShadow({mode:'open'});this.viewport=document.createElement('div');this.viewport.style.cssText='display:block;max-width:100%;overflow-x:auto;box-sizing:border-box';this.shadowRoot.append(this.viewport);this.generation=0;this.signature=null;this.childCards=[];}
 configure(config,key,valid){if(!valid(config?.[key]))throw Error(`A canonical ${key} is required`);if(globalThis.RackCardStudioTranslations?.validate(config.language)===false)throw Error('Language must be a BCP 47 tag or auto.');if(this.config?.[key]!==config[key]&&this.ownsPST)releasePST(this);this.config={...config};this.localeRequest=null;this.key=key;this.stop?.();this.stop=null;this.client=null;this.generation++;this.clear();this.updateLanguage();this.connect();}
 set hass(hass){this._hass=hass;this.updateLanguage();this.connect();for(const child of this.childCards)child.hass=hass;}
 setInheritedLanguage(language){this.inheritedLanguage=language;this.updateLanguage();}
 updateLanguage(){globalThis.RackCardStudioTranslations?.watch(this,this._hass,language=>{for(const child of this.childCards)child.setInheritedLanguage(language);if(this.lastError&&this.lastError.node.isConnected)this.showError(this.lastError.error);});}
 connectedCallback(){this.updateLanguage();this.connect();}
 disconnectedCallback(){this.generation++;this.stop?.();this.stop=null;this.client=null;releasePST(this);this.clear();}
 clear(){for(const node of this.viewport.querySelectorAll('.rcs-unit'))node.rcsCleanup?.();this.signature=null;this.childCards=[];this.viewport.replaceChildren();}
 connect(){if(!this.isConnected||!this.config||!this._hass?.connection)return;const client=registryClient(this._hass);if(this.client===client)return;this.stop?.();this.client=client;this.stop=client.watch(()=>this.refresh());this.refresh();}
 async refresh(){const client=this.client,generation=++this.generation;if(!client)return;try{
   const snapshot=await client.view(this.config[this.key]);if(!this.isConnected||generation!==this.generation)return;
   const signature=JSON.stringify(this.signatureData(snapshot));if(signature===this.signature)return;
   for(const node of this.viewport.querySelectorAll('.rcs-unit'))node.rcsCleanup?.();const rendered=this.render(snapshot);this.signature=signature;this.childCards=rendered.childCards;this.viewport.replaceChildren(rendered.root);
  }catch(error){if(this.isConnected&&generation===this.generation){this.clear();this.showError(error);}}}
 showError(error){const alert=document.createElement('div');alert.setAttribute('role','alert');alert.style.color='var(--error-color,#f00)';const label=globalThis.RackCardStudioTranslations?.translate(this.errorLabel,this.localeLanguage??'en')??this.errorLabel;globalThis.RackCardStudioTranslations.showError(alert,error,this.localeLanguage,this._hass,undefined,`${label}: `);this.viewport.replaceChildren(alert);this.lastError={node:alert,error};}
}
class RackCardStudioUnit extends RegistryDisplay{
 get errorLabel(){return 'Unit Error';}
 setConfig(config){this.configure(config,'unit_id',unitId);}
 signatureData(snapshot){return snapshot.unit;}
 render(snapshot){this.unit=snapshot.unit;return renderUnit(this.unit,{hass:this._hass,language:this.localeLanguage??'en',pstContext:contextFor(this)});}
 getCardSize(){return this.unit?.unit_size??1;}
}
if(!customElements.get('rackcardstudio-unit'))customElements.define('rackcardstudio-unit',RackCardStudioUnit);
export {RackCardStudioUnit,RegistryDisplay,renderUnit,graphic,graphicUrl,boxAt,earHoles,effectiveEars,visibleEars,earMetalColor,UNIT_WIDTH,U_HEIGHT,POST_WIDTH,EAR_WIDTH,RACK_WIDTH};

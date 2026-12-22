import './rackcardstudio-translations.js';
// RackCardStudio Panel Card v0.10.0. YAML registry definitions only.
import { registryClient, contrastColor } from './rackcardstudio-registry.js';
import {contextFor,releasePST,watchPST,resolved,mountPanel,scopedCSS,wireActions} from './pst-controls.js';
import { RackCardStudioIcons } from './rackcardstudio-icons.js';
import {readEntity,selectVisualRule,visualPercentage} from './visual-rules.js';
import {blink,stopAll} from './ethernet-port.js';

const panelId=id=>typeof id==='string'&&/^panel_(table|card|media|custom)_[1-9][0-9]*$/.test(id);
const panelDimensions=p=>({width:p.layout_width,height:p.layout_height,contentWidth:p.layout_width,contentHeight:p.layout_height});
const mediaFit=fit=>fit==='stretch'?'fill':fit;
const tr=(s,language)=>globalThis.RackCardStudioTranslations?.translate(s,language)??s;
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o??{},k);
const pixel=n=>`${n}px`;
const bindingPattern=/\{\{\s*([a-z][a-z0-9_]{0,63})\s*\}\}/g;
const allowedTags=new Set('table caption colgroup col thead tbody tfoot tr th td div span p br b strong i em small sub sup u s code ha-icon rcs-icon'.split(' '));
const allowedStyles=new Set('color background-color border border-top border-right border-bottom border-left border-color border-width border-style border-radius border-collapse border-spacing padding padding-top padding-right padding-bottom padding-left margin margin-top margin-right margin-bottom margin-left font-family font-size font-weight font-style line-height letter-spacing text-align vertical-align text-decoration text-overflow white-space overflow overflow-wrap word-break width min-width max-width height min-height max-height table-layout display box-sizing opacity box-shadow text-transform font-variant-numeric font-variant font-stretch'.split(' '));
function rawBinding(binding,hass){const v=readEntity(hass,binding?.entity).value;return v==null?undefined:typeof v==='object'?JSON.stringify(v):String(v);}
function readBinding(binding,hass,language){const v=rawBinding(binding,hass);return v===undefined?tr('Unavailable',language):/^(unknown|unavailable)$/i.test(v)?tr(v,language):v;}
function bindingColor(binding,value,hass){return selectVisualRule(hass,binding?.rules)?.color??(binding&&value!==undefined&&own(binding.colors,value)?binding.colors[value]:binding?.fallback_color??'#999999');}
// Reconstruct a strictly limited HTML table tree. Never insert user-authored markup
// into the live DOM, never evaluate code, and never substitute entity values as HTML.
let tableSerial=0;
function safeDeclarations(source,target){
 for(const property of Array.from(source)){const value=source.getPropertyValue(property);if(allowedStyles.has(property)&&!/[\\@]|url\s*\(|image\s*\(|expression\s*\(/i.test(value))target.setProperty(property,value);}
}
function tableContent(component,language){
 const template=document.createElement('template');template.innerHTML=component.html;
 const root=document.createElement('div');root.style.cssText='width:100%;height:100%;overflow:hidden;box-sizing:border-box';
 const scope=`rcs-table-${++tableSerial}`;root.setAttribute('data-rcs-table',scope);
 if(component.css){
  const sheet=new CSSStyleSheet();sheet.replaceSync(component.css);const output=[];
  for(const rule of sheet.cssRules){if(rule.type!==CSSRule.STYLE_RULE)continue;const clean=document.createElement('div').style;safeDeclarations(rule.style,clean);if(clean.cssText)output.push(`[data-rcs-table="${scope}"] :is(${rule.selectorText}) { ${clean.cssText} }`);}
  const style=document.createElement('style');style.textContent=output.join('\n');root.append(style);
 }
 const textBindings=[],colorBindings=[];
 function clone(source,parent){
  if(source.nodeType===3){const value=source.textContent,node=document.createTextNode(value);parent.append(node);if(/\{\{\s*[a-z][a-z0-9_]{0,63}\s*\}\}/.test(value))textBindings.push({node,value});return;}
  if(source.nodeType!==1||source.namespaceURI!=='http://www.w3.org/1999/xhtml')return;
  const tag=source.localName;if(!allowedTags.has(tag))return;
  let node;
  if(tag==='rcs-icon'){
   const name=source.getAttribute('icon')??'';const svg=RackCardStudioIcons.svg(name);if(!svg)return;
   node=document.createElement('span');node.innerHTML=svg;const graphic=node.firstElementChild;if(graphic){graphic.style.width='100%';graphic.style.height='100%';graphic.style.display='block';}node.style.display='inline-block';node.style.width=graphic.getAttribute('width')+'px';node.style.height=graphic.getAttribute('height')+'px';
  }else{node=document.createElement(tag);if(tag==='ha-icon'){const icon=source.getAttribute('icon')??'';if(!/^mdi:[a-z0-9-]+$/.test(icon))return;node.setAttribute('icon',icon);}}
  for(const attr of ['colspan','rowspan','span']){const value=source.getAttribute(attr);if(value&&/^[1-9][0-9]{0,2}$/.test(value))node.setAttribute(attr,value);}
  for(const attr of ['title','aria-label','class','id']){const value=source.getAttribute(attr);if(value!==null)node.setAttribute(attr,value);}
  const scope=source.getAttribute('scope');if(['row','col','rowgroup','colgroup'].includes(scope))node.setAttribute('scope',scope);
  safeDeclarations(source.style,node.style);
  if(tag==='rcs-icon'){const svg=node.firstElementChild;for(const dimension of ['width','height']){const pixels=svg.getAttribute(dimension)+'px';node.style.setProperty(dimension,pixels,'important');svg.style.setProperty(dimension,pixels,'important');}}
  for(const [attr,property] of [['data-color','color'],['data-background','background-color']]){const key=source.getAttribute(attr);if(key&&/^[a-z][a-z0-9_]{0,63}$/.test(key))colorBindings.push({node,key,property});}
  parent.append(node);if(tag!=='rcs-icon'&&tag!=='ha-icon')for(const child of source.childNodes)clone(child,node);
 }
 for(const child of template.content.childNodes)clone(child,root);
 const update=(hass,currentLanguage=language)=>{
  const values=new Map();const value=key=>{if(!values.has(key))values.set(key,readBinding(own(component.bindings,key)?component.bindings[key]:null,hass,currentLanguage));return values.get(key);};
  for(const entry of textBindings){const next=entry.value.replace(bindingPattern,(_,key)=>value(key));if(entry.node.textContent!==next)entry.node.textContent=next;}
  for(const {node,key,property} of colorBindings){const binding=own(component.bindings,key)?component.bindings[key]:null;const next=bindingColor(binding,rawBinding(binding,hass),hass);if(node.style.getPropertyValue(property)!==next)node.style.setProperty(property,next);}
 };
 return {root,update};
}
function mediaContent(component){
 const node=document.createElement(component.media_type==='video'?'video':'img');
 node.style.cssText='display:block;width:100%;height:100%;max-width:100%;max-height:100%';node.style.objectFit=mediaFit(component.fit);node.style.objectPosition=`${component.horizontal_alignment} ${component.vertical_alignment}`;
 if(component.media_type==='video'){node.autoplay=component.autoplay;node.loop=component.loop;node.muted=component.muted;node.defaultMuted=component.muted;node.controls=component.controls;node.playsInline=true;node.preload=component.autoplay?'auto':'metadata';if(component.alt)node.setAttribute('aria-label',component.alt);}
 else node.alt=component.alt;
 // Images support an explicit no-referrer policy; videos use browser policy.
 if(component.media_type==='image')node.referrerPolicy='no-referrer';node.src=component.source;return node;
}
class RackCardStudioPanel extends HTMLElement{
 constructor(){super();this.attachShadow({mode:'open'});this.viewport=document.createElement('div');this.viewport.style.cssText='display:block;max-width:100%;overflow:auto';this.shadowRoot.append(this.viewport);this.generation=0;this.renderGeneration=0;this.childrenCards=[];this.tableUpdates=[];this.signature=null;this.motion=window.matchMedia('(prefers-reduced-motion: reduce)');this.motionChanged=()=>{for(const update of this.tableUpdates)update(this._hass,this.localeLanguage??'en');};}
 setConfig(config){if(!panelId(config?.panel_id))throw Error('A canonical panel_id is required (panel_table_N, panel_card_N, panel_media_N or panel_custom_N).');if(globalThis.RackCardStudioTranslations?.validate(config.language)===false)throw Error('Language must be a BCP 47 tag or auto.');if(this.config?.panel_id!==config.panel_id&&this.ownsPST)releasePST(this);this.invalidateSource();this.config={...config};this.localeRequest=null;this.stop?.();this.stop=null;this.client=null;this.generation++;this.clear();this.updateLanguage();this.connect();}
 set hass(hass){this._hass=hass;this.updateLanguage();this.connect();for(const card of this.childrenCards)card.hass=hass;for(const update of this.tableUpdates)update(hass,this.localeLanguage??'en');}
 setInheritedLanguage(language){this.inheritedLanguage=language;this.updateLanguage();for(const child of this.childrenCards)child.setInheritedLanguage?.(language);}
 updateLanguage(){globalThis.RackCardStudioTranslations?.watch(this,this._hass,language=>{for(const update of this.tableUpdates)update(this._hass,language);if(this.errors)for(const [parent,error] of this.errors)if(parent.isConnected)this.error(parent,error);});}
 connectedCallback(){this.motion.addEventListener('change',this.motionChanged);this.updateLanguage();this.connect();}
 disconnectedCallback(){this.motion.removeEventListener('change',this.motionChanged);this.generation++;this.stop?.();this.stop=null;this.client=null;releasePST(this);this.invalidateSource();this.clear();}
 getCardSize(){return Math.max(1,Math.ceil((this.panel?.layout_height??1)/168));}
 connect(){if(!this.isConnected||!this.config||!this._hass?.connection)return;const client=registryClient(this._hass);if(client===this.client)return;this.stop?.();this.client=client;this.invalidateSource();this.clear();this.stop=client.watch(()=>this.refresh());this.refresh();}
 async refresh(){const client=this.client,generation=++this.generation;if(!client)return;try{const snapshot=await client.view(this.config.panel_id);if(generation!==this.generation||!this.isConnected)return;const panel=snapshot.panel;if(panel?.panel_id!==this.config.panel_id)throw Error('Invalid panel view');this.sourcePanel=panel;this.sourceDefinitions=snapshot.definitions??[];watchPST(this,()=>{const task=this.renderResolved(),renderGeneration=this.renderGeneration;task.catch(error=>{if(renderGeneration===this.renderGeneration&&this.isConnected){this.invalidateSource();this.clear();this.error(this.viewport,error);}});});await this.renderResolved();}catch(error){if(generation===this.generation&&this.isConnected){this.invalidateSource();this.clear();this.error(this.viewport,error);}}}
 invalidateSource(){this.stopPST?.();this.sourcePanel=null;this.sourceDefinitions=[];}
 async renderResolved(){if(!this.sourcePanel)return;const panel=resolved(this.sourcePanel,contextFor(this)),definitions=resolved(this.sourceDefinitions,contextFor(this));const signature=JSON.stringify([panel,definitions]);if(signature!==this.signature){this.clear();this.signature=signature;await this.renderPanel(panel,definitions);}}
 clear(){for(const svg of this.indicatorGraphics??[])stopAll(svg);this.indicatorGraphics=[];this.clearActions?.();this.renderGeneration++;this.signature=null;this.panel=null;this.childrenCards=[];this.tableUpdates=[];this.errors=new Map();this.viewport.replaceChildren();}
 error(parent,error){(this.errors??=new Map()).set(parent,error);const node=document.createElement('div');node.setAttribute('role','alert');node.style.cssText='color:var(--error-color,#f00);font-size:11px;overflow-wrap:anywhere';globalThis.RackCardStudioTranslations.showError(node,error,this.localeLanguage,this._hass,undefined,`${tr('Panel Error',this.localeLanguage??'en')}: `);parent.replaceChildren(node);}
 async renderPanel(panel,definitions=[]){
  this.panel=panel;const generation=++this.renderGeneration,language=this.localeLanguage??'en',size=panelDimensions(panel);
  const content=document.createElement('div');content.className='panel-content';content.style.cssText=`position:relative;width:${pixel(size.width)};height:${pixel(size.height)};overflow:hidden;box-sizing:border-box;background-color:${panel.background_color==='transparent'?'var(--rcs-rack-bg,transparent)':panel.background_color};color:${panel.background_color==='transparent'?'var(--rcs-rack-text,inherit)':contrastColor(panel.background_color)}`;
  content.style.setProperty('width',pixel(size.width),'important');content.style.setProperty('height',pixel(size.height),'important');this.viewport.replaceChildren(content);this.dataset.panelId=panel.panel_id;this.clearActions=wireActions(this,content,panel);
  const tasks=panel.components.map(async (component,index)=>{
   const kind=component.kind??panel.panel_type,slot=document.createElement('div');slot.className=`panel-component component-${kind}`;slot.dataset.component=String(index+1);
   slot.style.cssText=`position:absolute;left:${pixel(component.x)};top:${pixel(component.y)};width:${pixel(component.width)};height:${pixel(component.height)};overflow:hidden;box-sizing:border-box;`;
   if(component.visible===false)slot.style.visibility='hidden';if(component.opacity!==undefined)slot.style.opacity=String(component.opacity);if(component.color)slot.style.color=component.color;if(component.background_color)slot.style.backgroundColor=component.background_color;if(component.border_color&&kind!=='indicator')slot.style.outline=`1px solid ${component.border_color}`;
   content.append(slot);
   try{
    if(kind==='table'){const table=tableContent(component,language);slot.append(table.root);this.tableUpdates.push(table.update);table.update(this._hass);}
    else if(kind==='media'){
     // An alternate may replace only a Panel image with the same intrinsic size.
     // Keep the primary visible until both files have decoded; never show a mismatched image.
     const primary=this.sourcePanel?.components[index]?.source??component.source;
     const media=mediaContent({...component,source:primary});
     media.addEventListener('error',()=>{if(generation===this.renderGeneration&&media.parentNode===slot)this.error(slot,'Media could not be loaded');});slot.append(media);
     if(component.media_type==='image'&&component.source!==primary){
      const candidate=mediaContent(component);
      Promise.all([media.decode(),candidate.decode()]).then(()=>{
       if(generation!==this.renderGeneration||media.parentNode!==slot)return;
       if(media.naturalWidth>0&&media.naturalHeight>0&&media.naturalWidth===candidate.naturalWidth&&media.naturalHeight===candidate.naturalHeight)media.replaceWith(candidate);
       else console.warn('RackCardStudio alternate Panel image has different dimensions');
      }).catch(()=>{if(generation===this.renderGeneration)console.warn('RackCardStudio alternate Panel image could not be verified');});
     }
    }
    else if(kind==='graphic'||kind==='indicator'){
     const wrapper=document.createElement('span');wrapper.style.cssText='display:block;width:max-content;height:max-content';const shadow=wrapper.attachShadow({mode:'open'});shadow.innerHTML=RackCardStudioIcons.svg(component.icon.includes(':')?component.icon:`rackcardstudio:${component.icon}`);const svg=shadow.querySelector('svg');if(!svg)throw Error('Unknown standardized graphic');svg.style.display='block';svg.style.width=`${component.width}px`;svg.style.height=`${component.height}px`;
     for(const [name,color] of Object.entries(kind==='graphic'?component.colors??{}:{}))if(/^--[a-z0-9-]+$/.test(name))svg.style.setProperty(name,color);
     if(kind==='indicator'){
      (this.indicatorGraphics??=[]).push(svg);
      const update=hass=>{const value=rawBinding(component,hass),rule=selectVisualRule(hass,component.rules);const color=rule?.color??(value!==undefined&&own(component.colors,value)?component.colors[value]:component.color??'#999999');
       const pct=rule&&!this.motion.matches?visualPercentage(hass,rule):0;
       if(/^#[0-9a-f]{6}$/i.test(color)){blink({svg,name:'generic-status-color'},pct,color,rule?.background??'#303538',null,1,0,1,0,rule?.rate??2500);}
       else{stopAll(svg);svg.style.setProperty('--generic-status-color',color);}
       if(component.border_color)svg.style.setProperty('--generic-status-border-color',component.border_color);
      };this.tableUpdates.push(update);update(this._hass);
     }slot.append(wrapper);
    }else if(kind==='text'){const update=hass=>{slot.textContent=component.entity?readBinding({entity:component.entity},hass,language):component.text??'';};this.tableUpdates.push(update);update(this._hass);}
    else if(kind==='port'){const definition=definitions.find(d=>d.port_id===component.port_id);if(!definition)throw Error('Port definition not found');const port=document.createElement(definition.port_type==='sfp'?'sfp-port-graphic':'rj45-port-graphic');port.setConfig({...globalThis.RackCardStudioEthernetPorts.options(definition,{port:component.port_number??1,orientation:component.orientation??'above',language,popup:true,registry_switch:this.registrySwitch}),graphic_style:component.graphic_style??'integrated'});port.hass=this._hass;slot.append(port);this.childrenCards.push(port);}
    else{const helpers=await globalThis.loadCardHelpers();if(generation!==this.renderGeneration||!this.isConnected)return;const card=await helpers.createCardElement(structuredClone(component.config));if(generation!==this.renderGeneration||!this.isConnected)return;card.hass=this._hass;card.style.display='block';card.style.width='100%';slot.append(card);this.childrenCards.push(card);}
   }catch(error){if(generation===this.renderGeneration&&this.isConnected)this.error(slot,error);}
  });
  for(const placement of panel.panels??[])this.childrenCards.push(mountPanel(content,placement,this));
  await Promise.all(tasks);if(generation===this.renderGeneration)await scopedCSS(this.viewport,panel,()=>generation===this.renderGeneration&&this.isConnected);
 }

}
if(!customElements.get('rackcardstudio-panel'))customElements.define('rackcardstudio-panel',RackCardStudioPanel);
export {RackCardStudioPanel,panelDimensions,mediaFit,readBinding,bindingColor,tableContent,mediaContent};

import './rackcardstudio-translations.js?v=2.0.0';
// RackCardStudio Panel Card v0.3.0. YAML registry definitions only.
import { registryClient, contrastColor } from './rackcardstudio-registry.js?v=0.3.0';
import { RackCardStudioIcons } from './rackcardstudio-icons.js?v=0.4.0';

const panelId=id=>typeof id==='string'&&/^panel_(table|card|media)_[1-9][0-9]*$/.test(id);
const panelDimensions=p=>({width:p.width,height:168*p.unit_size-10,contentWidth:p.width-10,contentHeight:168*p.unit_size-20});
const mediaFit=fit=>fit==='stretch'?'fill':fit;
const tr=(s,language)=>globalThis.RackCardStudioTranslations?.translate(s,language)??s;
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o??{},k);
const pixel=n=>`${n}px`;
const bindingPattern=/\{\{\s*([a-z][a-z0-9_]{0,63})\s*\}\}/g;
const allowedTags=new Set('table caption colgroup col thead tbody tfoot tr th td div span p br b strong i em small sub sup u s code ha-icon rcs-icon'.split(' '));
const allowedStyles=new Set('color background-color border border-top border-right border-bottom border-left border-color border-width border-style border-radius border-collapse border-spacing padding padding-top padding-right padding-bottom padding-left margin margin-top margin-right margin-bottom margin-left font-family font-size font-weight font-style line-height letter-spacing text-align vertical-align text-decoration text-overflow white-space overflow overflow-wrap word-break width min-width max-width height min-height max-height table-layout display box-sizing opacity box-shadow text-transform font-variant-numeric font-variant font-stretch'.split(' '));
function readBinding(binding,hass,language){
 if(!binding)return tr('Unavailable',language);
 const index=binding.entity.indexOf(':'),entity=index<0?binding.entity:binding.entity.slice(0,index),attribute=index<0?null:binding.entity.slice(index+1);
 const state=own(hass?.states,entity)?hass.states[entity]:null;
 if(!state||state.state==='unavailable'||state.state==='unknown')return tr(state?.state??'Unavailable',language);
 const value=attribute===null?state.state:own(state.attributes,attribute)?state.attributes[attribute]:undefined;
 if(value===null||value===undefined)return tr('Unavailable',language);
 return typeof value==='object'?JSON.stringify(value):String(value);
}
function bindingColor(binding,value){return binding&&own(binding.colors,value)?binding.colors[value]:binding?.fallback_color??'#999999';}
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
   node=document.createElement('span');node.innerHTML=svg;const graphic=node.firstElementChild;if(graphic){graphic.style.width='100%';graphic.style.height='100%';graphic.style.display='block';}node.style.display='inline-block';node.style.width='16px';node.style.height='16px';
  }else{node=document.createElement(tag);if(tag==='ha-icon'){const icon=source.getAttribute('icon')??'';if(!/^mdi:[a-z0-9-]+$/.test(icon))return;node.setAttribute('icon',icon);}}
  for(const attr of ['colspan','rowspan','span']){const value=source.getAttribute(attr);if(value&&/^[1-9][0-9]{0,2}$/.test(value))node.setAttribute(attr,value);}
  for(const attr of ['title','aria-label','class','id']){const value=source.getAttribute(attr);if(value!==null)node.setAttribute(attr,value);}
  const scope=source.getAttribute('scope');if(['row','col','rowgroup','colgroup'].includes(scope))node.setAttribute('scope',scope);
  safeDeclarations(source.style,node.style);
  for(const [attr,property] of [['data-color','color'],['data-background','background-color']]){const key=source.getAttribute(attr);if(key&&/^[a-z][a-z0-9_]{0,63}$/.test(key))colorBindings.push({node,key,property});}
  parent.append(node);if(tag!=='rcs-icon'&&tag!=='ha-icon')for(const child of source.childNodes)clone(child,node);
 }
 for(const child of template.content.childNodes)clone(child,root);
 const update=(hass,currentLanguage=language)=>{
  const values=new Map();const value=key=>{if(!values.has(key))values.set(key,readBinding(own(component.bindings,key)?component.bindings[key]:null,hass,currentLanguage));return values.get(key);};
  for(const entry of textBindings){const next=entry.value.replace(bindingPattern,(_,key)=>value(key));if(entry.node.textContent!==next)entry.node.textContent=next;}
  for(const {node,key,property} of colorBindings){const next=bindingColor(own(component.bindings,key)?component.bindings[key]:null,value(key));if(node.style.getPropertyValue(property)!==next)node.style.setProperty(property,next);}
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
 constructor(){super();this.attachShadow({mode:'open'});this.viewport=document.createElement('div');this.viewport.style.cssText='display:block;max-width:100%;overflow:auto';this.shadowRoot.append(this.viewport);this.generation=0;this.renderGeneration=0;this.childrenCards=[];this.tableUpdates=[];this.signature=null;}
 setConfig(config){if(!panelId(config?.panel_id))throw Error('A canonical panel_id is required (panel_table_N, panel_card_N or panel_media_N).');if(globalThis.RackCardStudioTranslations?.validate(config.language)===false)throw Error('Language must be a BCP 47 tag or auto.');this.config={...config};this.localeRequest=null;this.stop?.();this.stop=null;this.client=null;this.generation++;this.clear();this.updateLanguage();this.connect();}
 set hass(hass){this._hass=hass;this.updateLanguage();this.connect();for(const card of this.childrenCards)card.hass=hass;for(const update of this.tableUpdates)update(hass,this.localeLanguage??'en');}
 setInheritedLanguage(language){this.inheritedLanguage=language;this.updateLanguage();}
 updateLanguage(){globalThis.RackCardStudioTranslations?.watch(this,this._hass,language=>{for(const update of this.tableUpdates)update(this._hass,language);if(this.errors)for(const [parent,error] of this.errors)if(parent.isConnected)this.error(parent,error);});}
 connectedCallback(){this.updateLanguage();this.connect();}
 disconnectedCallback(){this.generation++;this.stop?.();this.stop=null;this.client=null;this.clear();}
 getCardSize(){return this.panel?.unit_size??1;}
 connect(){if(!this.isConnected||!this.config||!this._hass?.connection)return;const client=registryClient(this._hass);if(client===this.client)return;this.stop?.();this.client=client;this.clear();this.stop=client.watch(()=>this.refresh());this.refresh();}
 async refresh(){const client=this.client,generation=++this.generation;if(!client)return;try{const snapshot=await client.view(this.config.panel_id);if(generation!==this.generation||!this.isConnected)return;const panel=snapshot.panel;if(panel?.panel_id!==this.config.panel_id)throw Error('Invalid panel view');this.panel=panel;const signature=JSON.stringify(panel);if(signature!==this.signature){this.clear();this.signature=signature;await this.renderPanel(panel);}}catch(error){if(generation===this.generation&&this.isConnected){this.clear();this.error(this.viewport,error);}}}
 clear(){this.renderGeneration++;this.signature=null;this.panel=null;this.childrenCards=[];this.tableUpdates=[];this.errors=new Map();this.viewport.replaceChildren();}
 error(parent,error){(this.errors??=new Map()).set(parent,error);const node=document.createElement('div');node.setAttribute('role','alert');node.style.cssText='color:var(--error-color,#f00);font-size:11px;overflow-wrap:anywhere';globalThis.RackCardStudioTranslations.showError(node,error,this.localeLanguage,this._hass,undefined,`${tr('Panel Error',this.localeLanguage??'en')}: `);parent.replaceChildren(node);}
 async renderPanel(panel){
  this.panel=panel;const generation=++this.renderGeneration,language=this.localeLanguage??'en',size=panelDimensions(panel);
  const outer=document.createElement('div');outer.style.cssText=`width:${pixel(size.width)};height:${pixel(size.height)};padding:${pixel(panel.padding_outside)};box-sizing:border-box;flex:none`;
  const frame=document.createElement('div'),border=panel.show_border?panel.border_width:0,padding=panel.padding_inside+(panel.show_border?0:panel.border_width);
  frame.style.cssText=`width:100%;height:100%;box-sizing:border-box;border:${pixel(border)} solid ${panel.border_color};border-radius:${pixel(panel.border_radius)};padding:${pixel(padding)};overflow:hidden;background-color:${panel.background_color==='transparent'?'var(--rcs-rack-bg, transparent)':(panel.background_color??'#000000')}`;
  const content=document.createElement('div');content.style.cssText=`position:relative;width:${pixel(size.contentWidth)};height:${pixel(size.contentHeight)};overflow:hidden;box-sizing:border-box`;
  frame.append(content);outer.append(frame);this.viewport.replaceChildren(outer);
  if(panel.panel_type==='table')content.style.color=panel.background_color==='transparent'?'var(--rcs-rack-text, inherit)':contrastColor(panel.background_color??'#000000');
  const tasks=panel.components.map(async component=>{
   const slot=document.createElement('div');slot.style.cssText=`position:absolute;left:${pixel(component.x)};top:${pixel(component.y)};width:${pixel(component.width)};height:${pixel(component.height)};overflow:hidden;box-sizing:border-box;contain:layout paint`;content.append(slot);
   try{
    if(panel.panel_type==='table'){const table=tableContent(component,language);slot.append(table.root);this.tableUpdates.push(table.update);table.update(this._hass);}
    else if(panel.panel_type==='media'){const media=mediaContent(component);media.addEventListener('error',()=>{if(generation===this.renderGeneration)this.error(slot,'Media could not be loaded');});slot.append(media);}
    else{const helpers=await globalThis.loadCardHelpers();if(generation!==this.renderGeneration||!this.isConnected)return;const card=await helpers.createCardElement(structuredClone(component.config));if(generation!==this.renderGeneration||!this.isConnected)return;card.hass=this._hass;card.style.display='block';card.style.width='100%';slot.append(card);this.childrenCards.push(card);}
   }catch(error){if(generation===this.renderGeneration&&this.isConnected)this.error(slot,error);}
  });await Promise.all(tasks);
 }
}
if(!customElements.get('rackcardstudio-panel'))customElements.define('rackcardstudio-panel',RackCardStudioPanel);
export {RackCardStudioPanel,panelDimensions,mediaFit,readBinding,bindingColor,tableContent,mediaContent};

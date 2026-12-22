import './rackcardstudio-translations.js';
// RackCardStudio Cluster Card v0.10.0. One independent physical cluster.
// Registry is authoritative; YAML supplies persistent cluster_id and language.
import { RackCardStudioIcons } from "./rackcardstudio-icons.js";
import { registryClient, contrastColor } from "./rackcardstudio-registry.js";
import { graphicDimensions } from './graphic-dimensions.js';
import {contextFor,releasePST,watchPST,resolved,mountPanel,scopedCSS} from './pst-controls.js';
import { ClusterConfiguration } from "./rackcardstudio-cluster-config.js";
const tr=(s,l)=>globalThis.RackCardStudioTranslations?.translate(s,l)??s;
const pad=(n,d=2)=>String(n).padStart(d,'0');
const coord=(r,c)=>`R${pad(r)}C${pad(c)}`;
function occupied(c,r,col){return !(c.empty_positions??[]).includes(coord(r,col))&&(!c.staggering||c.staggering==='none'||(r+col)%2===(c.staggering==='staggered_use'?0:1));}
function portNumber(c,r,col){const keys=[];if(c.rows===2&&c.numbering==='vertical'){for(let i=1;i<=c.columns;i++)for(let j=1;j<=c.rows;j++)if(occupied(c,j,i))keys.push(coord(j,i));}else{for(let j=1;j<=c.rows;j++)for(let i=1;i<=c.columns;i++)if(occupied(c,j,i))keys.push(coord(j,i));}return c.start_port+keys.indexOf(coord(r,col))*(c.rows===1?c.step:1);}
const passiveDefaults={outline:'#666666',bg:'#FFFFFF',information:''};
const connectorTypes=['rj45','sfp','db9','usb-a','usb-c','usb-mini-b','usb-micro-b','db9-with-screws'];
function passiveGraphic(type,orientation,properties){
 if(!connectorTypes.includes(type)||!['above','below'].includes(orientation))throw Error('Invalid connector');
 const ethernet=['rj45','sfp'].includes(type),[width,height]=connectorSize(type,true);
 const node=document.createElement('div');node.style.cssText=`display:block;width:${width}px!important;height:${height}px!important;flex:none`;node.style.setProperty('--connector-outline',properties.outline);node.style.setProperty('--connector-bg',properties.bg);
 const name=ethernet?`rackcardstudio:ethernet-${type==='sfp'?'sfp':'port'}-${orientation}-no-status`:`rackcardstudio:connector-${type}${type==='usb-c'?'':`-${orientation}`}`;
 const svg=RackCardStudioIcons.svg(name);if(!svg)throw Error(`Missing connector icon: ${name}`);
 node.innerHTML=svg;const art=node.firstElementChild;art.style.display='block';art.style.setProperty('width',`${width}px`,'important');art.style.setProperty('height',`${height}px`,'important');
 if(ethernet){art.style.setProperty('--ethernet-outer-outline',properties.outline);art.style.setProperty('--ethernet-jack-outline',properties.outline);art.style.setProperty('--ethernet-jack-bg',properties.bg);}
 return node;
}
function infoPopup(host,title,text,language){const body=document.createElement('div');body.style.cssText='font-size:11px;line-height:1.2;text-align:left;white-space:pre-wrap;overflow-wrap:anywhere;max-width:min(440px,80vw)';body.textContent=text;return globalThis.EthernetPortPopup.popup(host,title,body,language);}
globalThis.EthernetPassiveConnector=Object.freeze({graphic:passiveGraphic,defaults:passiveDefaults,occupied});
function descriptionText(value){return (value??'').split('\n')[0]||'\u00a0';}
const areaKinds=c=>new Set((c.information_areas??[]).flatMap(a=>a.type==='table'?a.rows.map(r=>r.kind):[]));
function connectorSize(kind,passive=false){return graphicDimensions[kind==='rj45'||kind==='sfp'?`ethernet-${kind==='rj45'?'port':'sfp'}-above${passive?'-no-status':''}`:`connector-${kind}${kind==='usb-c'?'':'-above'}`];}
function portSize(c,r,col){return connectorSize(c.cluster_type==='con'?(c.ports?.[coord(r,col)]?.connector??c.port_type):c.port_type??'rj45',c.cluster_type!=='swi'||c.graphic_style==='status_free');}
function columnWidths(c){return Array.from({length:c.columns},(_,i)=>Math.max(0,...Array.from({length:c.rows},(_,r)=>occupied(c,r+1,i+1)?portSize(c,r+1,i+1)[0]:0))||connectorSize(c.port_type??'rj45',true)[0]);}
function graphicHeight(c,r){return Math.max(0,...Array.from({length:c.columns},(_,i)=>occupied(c,r,i+1)?portSize(c,r,i+1)[1]:0));}
const informationHeight=a=>a.type==='image'?a.height:a.rows.reduce((n,r)=>n+(r.kind==='indicator'?graphicDimensions[r.icon][1]:10),0);
const hgap=c=>c.horizontal_padding_between_ports??2,vgap=c=>c.vertical_padding_between_ports??2;
const gridWidth=c=>columnWidths(c).reduce((a,b)=>a+b,0)+Math.max(0,c.columns-1)*hgap(c);
const columnsCSS=c=>columnWidths(c).map(n=>`${n}px`).join(' ');
function rowHeight(c,r,reserveNumber=false){const kinds=areaKinds(c),labels=Number((c.show_port_numbers||reserveNumber)&&!kinds.has('number'))+Number(c.show_description&&!kinds.has('description'));return graphicHeight(c,r)+10*labels;}
function tracks(c,reserve=[]){const out=[],areas=c.information_areas??[];const add=position=>{for(const area of areas.filter(a=>a.position===position))out.push({area,height:informationHeight(area)});};add('above');for(let r=1;r<=c.rows;r++){out.push({row:r,height:rowHeight(c,r,c.cluster_type==='con'&&reserve.includes(r))});if(r===1&&c.rows===2)add('between');}add('below');return out;}
function clusterDimensions(c,reserve=[]){const rows=c.cluster_type==='custom'?[]:tracks(c,reserve);const perimeter=c.perimeter===false?0:10;return {width:c.layout_width||gridWidth(c)+perimeter,height:c.layout_height|| (168*(c.unit_size??1)-10)};}
function informationArea(c,area,byPosition){const node=document.createElement('div');node.className='information-area';node.style.cssText=`width:${gridWidth(c)}px;height:${informationHeight(area)}px;overflow:hidden;box-sizing:border-box`;
 if(area.type==='image'){const image=document.createElement('img');image.src=area.source;image.alt='';image.style.cssText='display:block;width:100%;height:100%;object-fit:contain';node.append(image);return node;}
 for(const row of area.rows){const line=document.createElement('div');line.style.cssText=`display:grid;grid-template-columns:${columnsCSS(c)};column-gap:${hgap(c)}px;height:${row.kind==='indicator'?graphicDimensions[row.icon][1]:10}px;align-items:center`;
  for(let col=1;col<=c.columns;col++){const group=document.createElement('div');group.style.cssText=`display:grid;grid-template-columns:repeat(${c.rows},minmax(0,1fr));align-items:center;height:100%`;
   for(let r=1;r<=c.rows;r++){const cell=document.createElement('span');cell.style.cssText='display:flex;justify-content:center;align-items:center;min-width:0;overflow:hidden;white-space:nowrap;font-size:9px;line-height:10px;font-weight:bold';const key=coord(r,col),p=c.ports[key];
    if(p){const n=portNumber(c,r,col);if(row.kind==='number')cell.textContent=pad(n,c.port_number_digits);else if(row.kind==='description'){cell.textContent=descriptionText(p.description);cell.title=p.description;}else if(row.kind==='direction')cell.textContent=r===1?'▲':'▼';else if(row.kind==='indicator'){cell.innerHTML=RackCardStudioIcons.svg(`rackcardstudio:${row.icon}`);const svg=cell.firstElementChild;svg.style.setProperty('--generic-status-color',`var(--ethernet-${row.zone}, #999999)`);if(row.border_color)svg.style.setProperty('--generic-status-border-color',row.border_color);const graphic=byPosition.get(key);if(graphic)(graphic.externalIndicators??=[]).push({svg,zone:row.zone});}}
    group.append(cell);
   }line.append(group);
  }node.append(line);
 }return node;}

const genericDefinition=medium=>({port_id:`epc_${medium}_0`,port_type:medium,port_name:medium==='rj45'?'Generic RJ45':'Generic SFP'});
const clusterId=id=>typeof id==='string'&&/^cid_(swi|pp|con|custom)_[1-9][0-9]*$/.test(id);
function portHold(node,open){
 let timer=null,start=null,suppressUntil=0;
 const clear=()=>{if(timer!==null)clearTimeout(timer);timer=null;start=null;};
 node.addEventListener('pointerdown',e=>{
  if(!e.isPrimary||e.button!==0)return;clear();start={x:e.clientX,y:e.clientY};
  timer=setTimeout(()=>{timer=null;suppressUntil=Date.now()+1200;open();},550);
 });
 node.addEventListener('pointermove',e=>{if(start&&Math.hypot(e.clientX-start.x,e.clientY-start.y)>10)clear();});
 for(const event of ['pointerup','pointercancel','pointerleave','lostpointercapture'])node.addEventListener(event,clear);
 node.addEventListener('click',e=>{if(Date.now()<suppressUntil){e.preventDefault();e.stopImmediatePropagation();}},true);
 node.addEventListener('contextmenu',e=>{if(start||Date.now()<suppressUntil)e.preventDefault();});
 node.addEventListener('keydown',e=>{if(e.shiftKey&&e.key==='Enter'){e.preventDefault();e.stopImmediatePropagation();open();}},true);
 return clear;
}
class EthernetNetworkCluster extends HTMLElement{
 constructor(){super();this.attachShadow({mode:'open'});this.content=document.createElement('div');this.shadowRoot.append(this.content);this.graphics=[];this.holds=[];this.generation=0;this.signature=null;}
 setConfig(config){if(!clusterId(config?.cluster_id))throw Error('A canonical cluster_id is required (cid_swi_N, cid_pp_N or cid_con_N).');if(globalThis.RackCardStudioTranslations?.validate(config.language)===false)throw Error('Language must be a BCP 47 tag or auto.');if(config.reserve_number_rows!==undefined&&(!Array.isArray(config.reserve_number_rows)||config.reserve_number_rows.some(r=>r!==1&&r!==2)||new Set(config.reserve_number_rows).size!==config.reserve_number_rows.length))throw Error('Reserved number rows must contain unique row numbers 1 or 2');if(this.config?.cluster_id!==config.cluster_id&&this.ownsPST)releasePST(this);this.generation++;this.invalidateSnapshot();this.content.replaceChildren();this.config={...config};this.localeRequest=null;this.currentId=config.cluster_id;this.signature=null;this.stop?.();this.stop=null;this.client=null;this.editor?.close();this.updateLanguage();this.connect();}
 set hass(h){this._hass=h;this.updateLanguage();this.connect();for(const graphic of this.graphics)graphic.hass=h;for(const panel of this.nestedPanels??[])panel.hass=h;}
 setInheritedLanguage(language){this.inheritedLanguage=language;this.updateLanguage();for(const panel of this.nestedPanels??[])panel.setInheritedLanguage(language);}
 updateLanguage(){globalThis.RackCardStudioTranslations?.watch(this,this._hass,language=>{if(!this.isConnected)return;if(this.editor?.dialog?.open)this.editor.setLanguage(language);for(const entry of this.portPresentations??[]){const title=`${tr('Port',language)} ${entry.number}`;if(entry.passive)entry.graphic.setAttribute('aria-label',title);else entry.graphic.setLanguage(language,title);}if(this.passiveDialog?.open)this.passiveDialog.setLanguage(language,`${tr('Port',language)} ${this.passiveNumber}`);if(this.lastError?.node.isConnected)globalThis.RackCardStudioTranslations.showError(this.lastError.node,this.lastError.error,language,this._hass);});}
 connectedCallback(){this.updateLanguage();this.connect();}
 disconnectedCallback(){this.generation++;this.stop?.();this.stop=null;this.client=null;this.editor?.close();this.passiveDialog?.close();this.holds.forEach(clear=>clear());this.holds=[];this.graphics=[];this.signature=null;releasePST(this);this.invalidateSnapshot();this.content.replaceChildren();}
 getCardSize(){return this.cluster?.unit_size??1;}
 connect(){if(!this.isConnected||!this.config||!this._hass?.connection)return;const client=registryClient(this._hass);if(this.client===client)return;this.stop?.();this.client=client;this.invalidateSnapshot();this.content.replaceChildren();this.stop=client.watch(()=>this.refresh());this.refresh();}
 async refresh(){
  if(!this.client)return;const generation=++this.generation,client=this.client,id=this.currentId;
  try{
   if(this._hass?.user?.is_admin!==true){const snapshot=await client.view(id);if(generation===this.generation&&this.isConnected){this.snapshot=snapshot;this.renderSnapshot(snapshot);}return;}
   let cluster,definitions,revision,unit=null;
   // Keep the selected record, filtered catalog and parent unit on the same committed revision.
   for(let attempt=0;attempt<3;attempt++){
    const snapshot=await client.query({category:'clusters',id});cluster=snapshot.components.clusters[0];revision=snapshot.revision;if(!cluster)throw Error(`Unknown cluster: ${id}`);
    definitions=[];
    if(cluster.cluster_type==='swi'){const ports=await client.query({category:'ethernet_ports',type:cluster.port_type});if(ports.revision!==revision)continue;definitions=ports.components.ethernet_ports;}
    if(cluster.parent_unit_id){const parents=await client.query({category:'units',id:cluster.parent_unit_id});if(parents.revision!==revision)continue;unit=parents.components.units[0];}
    if(generation!==this.generation||!this.isConnected)return;
    this.snapshot={cluster,definitions,revision,unit};this.renderSnapshot(this.snapshot);return;
   }
   throw Error('Registry changed during loading. Reload the card.');
  }catch(e){if(generation===this.generation&&this.isConnected)this.showError(e);}
 }
 invalidateSnapshot(){this.stopPST?.();this.snapshot=null;this.cluster=null;this.registrySwitch=null;this.signature=null;this.renderGeneration=(this.renderGeneration??0)+1;this.editor?.close();this.passiveDialog?.close();this.graphics=[];this.nestedPanels=[];this.portPresentations=[];this.holds.forEach(clear=>clear());this.holds=[];}
 showError(message){this.invalidateSnapshot();const box=document.createElement('div');box.style.cssText='color:var(--error-color,#f00);font-size:12px;padding:4px;white-space:normal';box.setAttribute('role','alert');globalThis.RackCardStudioTranslations.showError(box,message,this.localeLanguage,this._hass);this.lastError={node:box,error:message};this.content.replaceChildren(box);}
 openConfiguration(position=null){
  if(this._hass?.user?.is_admin!==true||!this.snapshot)return;
  if(this.editor?.dialog?.open)return;
  this.editor=new ClusterConfiguration({host:this.shadowRoot,client:this.client,snapshot:this.snapshot,language:this.localeLanguage??'en',position,onSaved:id=>{this.currentId=id;this.refresh();}});
  this.editor.open();
 }
 renderSnapshot(snapshot){
  if(this.snapshot!==snapshot)return;const {cluster:c0,definitions:d0,unit}=snapshot;this.registrySwitch=unit;const context=contextFor(this),c=resolved(c0,context),definitions=resolved(d0,context);
  watchPST(this,()=>{try{this.renderSnapshot(snapshot);}catch(e){this.showError(e);}});
  const signature=JSON.stringify([c,definitions,unit,this.config]);if(signature===this.signature)return;
  const passive=c.cluster_type!=='swi',tag=c.port_type==='sfp'?'sfp-port-graphic':'rj45-port-graphic';
  if(!passive&&(!customElements.get(tag)||!globalThis.RackCardStudioEthernetPorts))throw Error('Ethernet port graphics module is not loaded.');
  const language=this.localeLanguage??'en',byId=new Map(definitions.map(p=>[p.port_id,p]));
  const style=document.createElement('style');style.textContent=`:host{display:block;width:100%;min-width:0;box-sizing:border-box}.viewport{max-width:100%;overflow-x:auto;box-sizing:border-box}.outer{width:max-content;margin-inline:auto;box-sizing:border-box}.cluster{width:max-content;box-sizing:border-box;display:grid;align-items:start;justify-items:stretch}.port-stack{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;min-width:0;justify-self:center;gap:1px;box-sizing:border-box}.label{font:inherit;font-size:9px;font-weight:bold;text-align:center;white-space:nowrap;line-height:9px;height:9px;flex:0 0 9px;width:100%;display:block;margin:0;padding:0;overflow:hidden;text-overflow:ellipsis;box-sizing:border-box}.port-stack:focus-visible{outline:2px solid var(--primary-color);outline-offset:1px}`;
  const reserved=this.config.reserve_number_rows??[],planned=c.cluster_type==='custom'?[]:tracks(c,reserved),perimeterSize=c.perimeter===false?0:10;
  if(reserved.length&&(c.cluster_type!=='con'||reserved.some(row=>row>c.rows)))throw Error('Reserved number rows require existing Console rows');
  const plannedHeight=planned.reduce((n,t)=>n+t.height,0)+Math.max(0,planned.length-1)*vgap(c);
  if(plannedHeight>clusterDimensions(c,reserved).height-perimeterSize)throw Error("Reserved number rows exceed Cluster height");
  if(c.cluster_type==='con'&&!c.css&&!c.css_file&&reserved.length&&plannedHeight>tracks(c,[]).reduce((n,t)=>n+t.height,0)+Math.max(0,planned.length-1)*vgap(c)&& (c.panels??[]).some(p=>p.x<gridWidth(c)&&p.y<plannedHeight))throw Error("Reserved number rows overlap a Panel placement");
  const viewport=document.createElement('div');viewport.className='viewport';const outer=document.createElement('div');outer.className='outer';outer.style.padding=`${c.perimeter===false?0:c.padding_outside}px`;const dimensions=clusterDimensions(c,this.config.reserve_number_rows??[]);outer.style.setProperty('width',`${dimensions.width}px`,'important');outer.style.setProperty('height',`${dimensions.height}px`,'important');
  const grid=document.createElement('div');grid.className='cluster';grid.style.gridTemplateColumns=columnsCSS(c);grid.style.gridTemplateRows=(c.cluster_type==='custom'?[]:tracks(c,this.config.reserve_number_rows??[])).map(entry=>`${entry.height}px`).join(' ');grid.style.gap=`${vgap(c)}px ${hgap(c)}px`;grid.style.padding=`${c.perimeter===false?0:c.padding_inside+(c.show_border?0:c.border_width)}px`;grid.style.border=c.perimeter!==false&&c.show_border?`${c.border_width}px solid ${c.border_color}`:'none';grid.style.borderRadius=c.perimeter!==false&&c.show_border?`${c.border_radius}px`:'0';grid.style.backgroundColor=(c.background_color??'#000000')==='transparent'?'var(--rcs-rack-bg, transparent)':(c.background_color??'#000000');grid.style.color=c.background_color==='transparent'?'var(--rcs-rack-text, inherit)':contrastColor(c.background_color??'#000000');
  this.passiveDialog?.close();this.holds.forEach(clear=>clear());this.holds=[];
  const graphics=[],presentations=[],byPosition=new Map(),layout=c.cluster_type==='custom'?[]:tracks(c,this.config.reserve_number_rows??[]),kinds=areaKinds(c);
  const track=r=>layout.findIndex(entry=>entry.row===r)+1;
  for(let r=1;r<=c.rows;r++)for(let col=1;col<=c.columns;col++){
   const key=coord(r,col);if(!occupied(c,r,col)){const blank=document.createElement('div');blank.style.cssText='min-height:0';blank.style.gridRow=String(track(r));blank.style.gridColumn=String(col);grid.append(blank);continue;}
   const port=c.ports[key];if(!port)throw Error(`Missing cluster position: ${key}`);
   const number=portNumber(c,r,col),stack=document.createElement('div');stack.className='port-stack';stack.dataset.portKey=key;stack.style.width=`${columnWidths(c)[col-1]}px`;stack.style.gridRow=String(track(r));stack.style.gridColumn=String(col);
   const orientation=c.cluster_type==='con'?(port.orientation??(r===1?c.top_graphic:c.bottom_graphic)):(r===1?c.top_graphic:c.bottom_graphic);
   let graphic;
   if(passive){
    graphic=passiveGraphic(c.cluster_type==='con'?port.connector:c.port_type,orientation,port);
    if(port.information){graphic.tabIndex=0;graphic.setAttribute('role','button');graphic.setAttribute('aria-label',`${tr('Port',language)} ${pad(number,c.port_number_digits)}`);graphic.style.cursor='pointer';const open=()=>{if(!this.passiveDialog?.open&&!this.editor?.dialog?.open){const l=this.localeLanguage??'en';this.passiveNumber=pad(number,c.port_number_digits);this.passiveDialog=infoPopup(this.shadowRoot,`${tr('Port',l)} ${this.passiveNumber}`,port.information,l);}};graphic.onclick=open;graphic.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open();}};}
   }else{
    const definition=byId.get(port.port_id)??genericDefinition(c.port_type);graphic=document.createElement(tag);
    const options=globalThis.RackCardStudioEthernetPorts.options(definition,{port:number,orientation,language,registry_switch:unit,popup:true,title:`${tr('Port',language)} ${pad(number,c.port_number_digits)}`});
    graphic.setConfig({...options,graphic_style:c.graphic_style??'integrated'});graphic.hass=this._hass;graphics.push(graphic);byPosition.set(key,graphic);
   }
   if(!passive||port.information)presentations.push({graphic,passive,number:pad(number,c.port_number_digits)});
   if(this._hass?.user?.is_admin===true&&c.cluster_type!=='custom'){stack.tabIndex=0;this.holds.push(portHold(stack,()=>this.openConfiguration(key)));}
   for(const element of (r===1?c.top_row_order:c.bottom_row_order)){
    if(element==='graphic'){const holder=document.createElement('div');holder.style.cssText=`width:100%;height:${graphicHeight(c,r)}px;display:flex;align-items:center;justify-content:center;flex:none`;holder.append(graphic);stack.append(holder);continue;}
    if(kinds.has(element))continue;
    if(element==='number'&&!c.show_port_numbers&&!(c.cluster_type==='con'&&(this.config.reserve_number_rows??[]).includes(r))||element==='description'&&!c.show_description)continue;
    const label=document.createElement('span');label.className='label';label.textContent=element==='number'?(c.show_port_numbers?pad(number,c.port_number_digits):'\u00a0'):descriptionText(port.description);
    if(element==='description'){label.title=port.description;}
    stack.append(label);
   }
   grid.append(stack);
  }
  layout.forEach((entry,i)=>{if(entry.area){const area=informationArea(c,entry.area,byPosition);area.style.gridRow=String(i+1);area.style.gridColumn=`1 / span ${c.columns}`;grid.append(area);}});
  const perimeter=c.perimeter===false?0:10, contentWidth=dimensions.width-perimeter,contentHeight=dimensions.height-perimeter;

  // The frame keeps the agreed envelope; the layout lives in an isolated shadow root.
  grid.style.setProperty('width',`${dimensions.width-(c.perimeter===false?0:2*c.padding_outside)}px`,'important');
  grid.style.setProperty('height',`${dimensions.height-(c.perimeter===false?0:2*c.padding_outside)}px`,'important');
  grid.style.position='relative';grid.style.overflow='hidden';grid.style.alignContent='start';
  const panelLayer=document.createElement('div');panelLayer.className='panel-layer';panelLayer.style.cssText=`position:absolute;left:${c.perimeter===false?0:c.padding_inside+(c.show_border?0:c.border_width)}px;top:${c.perimeter===false?0:c.padding_inside+(c.show_border?0:c.border_width)}px;width:${contentWidth}px;height:${contentHeight}px;pointer-events:none;`;
  this.nestedPanels=(c.panels??[]).map(p=>{const panel=mountPanel(panelLayer,p,this);panel.style.pointerEvents='auto';return panel;});grid.append(panelLayer);
  outer.append(grid);viewport.append(outer);this.cluster=c;this.graphics=graphics;this.portPresentations=presentations;this.lastError=null;this.signature=signature;this.content.replaceChildren(style,viewport);const renderGeneration=this.renderGeneration=(this.renderGeneration??0)+1;scopedCSS(this.content,c,()=>this.isConnected&&this.renderGeneration===renderGeneration&&this.snapshot===snapshot).catch(e=>console.error(e));
 }
}
if(!customElements.get('rackcardstudio-cluster'))customElements.define('rackcardstudio-cluster',EthernetNetworkCluster);
if(!customElements.get('ethernet-network-cluster'))customElements.define('ethernet-network-cluster',class extends EthernetNetworkCluster{});
export {EthernetNetworkCluster,portNumber,coord,descriptionText,occupied,passiveGraphic,portHold,clusterDimensions};

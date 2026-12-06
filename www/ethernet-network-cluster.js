// Network Cluster Card v1.3. One rectangular cluster per instance.
// Registry is authoritative; YAML supplies persistent cluster_id and language.
import { RackCardStudioIcons } from "./rackcardstudio-icons.js?v=0.2.0";
const tr=(s,l)=>globalThis.EthernetPortTranslations?.translate(s,l)??s;
const pad=(n,d=2)=>String(n).padStart(d,'0');
const coord=(r,c)=>`R${pad(r)}C${pad(c)}`;
function occupied(c,r,col){return !(c.empty_positions??[]).includes(coord(r,col))&&(!c.staggering||c.staggering==='none'||(r+col)%2===(c.staggering==='staggered_use'?0:1));}
function portNumber(c,r,col){const keys=[];if(c.rows===2&&c.numbering==='vertical'){for(let i=1;i<=c.columns;i++)for(let j=1;j<=c.rows;j++)if(occupied(c,j,i))keys.push(coord(j,i));}else{for(let j=1;j<=c.rows;j++)for(let i=1;i<=c.columns;i++)if(occupied(c,j,i))keys.push(coord(j,i));}return c.start_port+keys.indexOf(coord(r,col))*(c.rows===1?c.step:1);}
const passiveDefaults={outline:'#666666',bg:'#FFFFFF',information:''};
const connectorTypes=['rj45','sfp','db9','usb-a','usb-c','usb-mini-b','usb-micro-b'];
function passiveGraphic(type,orientation,properties){
 if(!connectorTypes.includes(type)||!['above','below'].includes(orientation))throw Error('Invalid connector');
 const node=document.createElement('div');node.style.cssText='display:block;width:64px;height:64px;flex:none';node.style.setProperty('--connector-outline',properties.outline);node.style.setProperty('--connector-bg',properties.bg);
 const name=`rackcardstudio:connector-${type}${type==='usb-c'?'':`-${orientation}`}`;
 const svg=RackCardStudioIcons.svg(name);if(!svg)throw Error(`Missing connector icon: ${name}`);
 node.innerHTML=svg;node.firstElementChild.style.display='block';return node;
}
function infoPopup(host,title,text,language){const body=document.createElement('div');body.style.cssText='font-size:11px;line-height:1.2;text-align:left;white-space:pre-wrap;overflow-wrap:anywhere;max-width:min(440px,80vw)';body.textContent=text;return globalThis.EthernetPortPopup.popup(host,title,body,language);}
globalThis.EthernetPassiveConnector=Object.freeze({graphic:passiveGraphic,defaults:passiveDefaults,occupied});
function descriptionText(value,max){const chars=Array.from(value??'');return (chars.length>max?chars.slice(0,max-3).join('')+'...':chars.join(''))||'\u00a0';}
function bindingRow(row,binding){const [entity,attribute]=String(binding??'').split(':',2);return {...row,field:row.key,explicit:true,entity,...(attribute!==undefined?{attribute}:{})};}
function popupConfig(schema,c,port,number,language,labels={a:'A',b:'B',c:'C',d:'D'}){
  const sensors=port.sensors??{},seen=new Set();
  function rows(definitions){return definitions.flatMap(row=>{
    if(c.port_type==='sfp'&&['cable_status','cable_distance','eee'].includes(row.key))return [];
    if(seen.has(row.key))return [];seen.add(row.key);
    if(['cable_status','cable_distance'].includes(row.key)){
      const suffix=row.key.slice(6),pairs=Object.entries(labels).map(([k,label])=>({key:`cable_${k}_${suffix}`,label}));
      if(pairs.some(p=>sensors[p.key]))return [{...bindingRow(row,sensors[row.key]),pairs:pairs.filter(p=>c.show_unconfigured_fields||sensors[p.key]).map(p=>bindingRow(p,sensors[p.key]))}];
    }
    return c.show_unconfigured_fields||sensors[row.key]?[bindingRow(row,sensors[row.key])]:[];
  });}
  const groups=[];
  for(const [name,defs] of Object.entries(schema.groups)){
    if(name==='PoE'&&c.port_type==='sfp'){
      const nested=schema.optical.map(g=>({name:g.name,sensors:rows(g.sensors)})).filter(g=>g.sensors.length);
      if(nested.length)groups.push(nested.length===1?{name:'Optical',sensors:nested[0].sensors}:{name:'Optical',sensors:[],groups:nested});
      continue;
    }
    const fields=rows(defs);if(fields.length)groups.push({name,sensors:fields});
  }
  return {registry_mode:true,tabs:true,title:`${tr('Port',language)} ${pad(number,c.port_number_digits)}`,groups};
}
class EthernetNetworkCluster extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this.graphics=[];this.signature=null;this.switchSignature=null;this.stop=null;this.connection=null;}
  setConfig(config){
    if(typeof config.cluster_id!=='string'||!/^[a-z0-9][a-z0-9_]{4,30}[a-z0-9]$/.test(config.cluster_id))throw Error('A persistent cluster_id (6–32 characters) is required. Create the cluster in the registry first.');
    this.config={...config};this.signature=null;this.switchSignature=null;this.stop?.();this.stop=null;this.connection=null;this.connect();
  }
  set hass(h){this._hass=h;this.connect();for(const graphic of this.graphics)graphic.hass=h;}
  connectedCallback(){this.connect();}
  disconnectedCallback(){this.stop?.();this.stop=null;this.connection=null;this.signature=null;this.passiveDialog?.close();this.graphics=[];this.shadowRoot.replaceChildren();}
  getCardSize(){return this.cluster?.rows??1;}
  connect(){
    if(!this.isConnected||!this.config||!this._hass?.connection)return;
    if(this.connection===this._hass.connection)return;
    this.stop?.();this.connection=this._hass.connection;
    const api=globalThis.EthernetRegistryClient;
    if(!api){this.showError('Ethernet port graphics module is not loaded.');this.connection=null;return;}
    this.stop=api.get(this._hass).watch((snapshot,error)=>{
      if(!this.isConnected)return;
      if(error){this.showError(error.message??String(error));return;}
      if(!snapshot?.schema)return;
      try{this.renderSnapshot(snapshot);}catch(e){this.showError(e.message??String(e));}
    });
  }
  showError(message){this.signature=null;this.graphics=[];const box=document.createElement('div');box.style.cssText='color:var(--error-color,#f00);font-size:12px;padding:4px;white-space:normal';box.setAttribute('role','alert');box.textContent=message;this.shadowRoot.replaceChildren(box);}
  renderSnapshot(snapshot){
    const c=snapshot.registry.clusters[this.config.cluster_id];if(!c)throw Error(`Unknown cluster: ${this.config.cluster_id}`);
    const sw=c.switch_id?snapshot.registry.switches[c.switch_id]:null;
    if(c.switch_id&&!sw)throw Error(`Unknown switch: ${c.switch_id}`);
    const passive=(c.used_for??'switch')!=='switch';
    const signature=JSON.stringify([c,this.config,snapshot.schema.groups,snapshot.schema.optical,passive?sw?.passive_ports?.[this.config.cluster_id]:null]);
    const switchSignature=JSON.stringify(sw?.vlans??null)+String(sw?.assign_vlan_colors);
    if(signature===this.signature){if(switchSignature!==this.switchSignature){for(const g of this.graphics)g.setRegistrySwitch(sw);this.switchSignature=switchSignature;}return;}
    const tag=c.port_type==='sfp'?'sfp-port-graphic':'rj45-port-graphic';if(!passive&&!customElements.get(tag))throw Error('Ethernet port graphics module is not loaded.');
    const language=this.config.language??'en',labels=this.config.cable_pair_labels??{a:'A',b:'B',c:'C',d:'D'};
    const style=document.createElement('style');style.textContent=`:host{display:block;width:100%;min-width:0;box-sizing:border-box}.viewport{max-width:100%;overflow-x:auto;box-sizing:border-box}.outer{width:max-content;margin-inline:auto;box-sizing:border-box}.cluster{width:max-content;box-sizing:border-box;display:grid;align-items:start;justify-items:stretch}.port-stack{display:flex;flex-direction:column;align-items:center;justify-content:flex-start;min-width:64px;width:max-content;justify-self:center;gap:0}.label{font:inherit;font-weight:bold;text-align:center;white-space:nowrap;line-height:1.2;height:1.2em;min-height:1.2em;display:block;margin:0;padding:0}`;
    const viewport=document.createElement('div');viewport.className='viewport';const outer=document.createElement('div');outer.className='outer';outer.style.padding=`${c.padding_outside}px`;
    const grid=document.createElement('div');grid.className='cluster';grid.style.gridTemplateColumns=`repeat(${c.columns},max-content)`;grid.style.gridTemplateRows=`repeat(${c.rows},max-content)`;grid.style.gap=`${c.padding_between_ports}px`;grid.style.padding=`${c.padding_inside}px`;grid.style.border=`${c.show_border?c.border_width:0}px solid ${c.border_color}`;grid.style.borderRadius=`${c.border_radius}px`;
    this.passiveDialog?.close();
    const graphics=[];
    for(let r=1;r<=c.rows;r++)for(let col=1;col<=c.columns;col++){
      const key=coord(r,col);if(!occupied(c,r,col)){const blank=document.createElement('div');blank.style.cssText='width:64px;min-height:64px';blank.style.gridRow=String(r);blank.style.gridColumn=String(col);grid.append(blank);continue;}const port=c.ports[key];if(!port)throw Error(`Missing registry port: ${this.config.cluster_id}:${key}`);
      const number=portNumber(c,r,col),stack=document.createElement('div');stack.className='port-stack';stack.dataset.portKey=`${this.config.cluster_id}:${key}`;stack.style.gridRow=String(r);stack.style.gridColumn=String(col);
      let graphic;
      if(passive){const properties={...passiveDefaults,...sw?.passive_ports?.[this.config.cluster_id]?.[key]};const orientation=port.orientation??(r===1?c.top_graphic:c.bottom_graphic);graphic=passiveGraphic(c.used_for==='console'?(port.connector??c.port_type):'rj45',orientation,properties);if(properties.information.trim()){graphic.tabIndex=0;graphic.setAttribute('role','button');graphic.setAttribute('aria-label',`${tr('Port',language)} ${pad(number,c.port_number_digits)}`);graphic.style.cursor='pointer';const open=()=>{if(!this.passiveDialog?.open)this.passiveDialog=infoPopup(this.shadowRoot,`${tr('Port',language)} ${pad(number,c.port_number_digits)}`,properties.information,language);};graphic.onclick=open;graphic.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open();}};}}
      else {graphic=document.createElement(tag);graphic.setConfig({port:number,orientation:r===1?c.top_graphic:c.bottom_graphic,language,registry_mode:true,registry_managed:true,switch_id:c.switch_id,registry_switch:sw,entities:port.sensors,jack_mode:'flow',alternate_mode:c.port_type==='sfp'?'optical':'poe',cable_pair_labels:labels,popup:popupConfig(snapshot.schema,c,port,number,language,labels),...(this.config.backend===true?{backend:true,backend_prefix:this.config.backend_prefix}: {})});
      graphic.hass=this._hass;graphics.push(graphic);}
      for(const element of (r===1?c.top_row_order:c.bottom_row_order)){
        if(element==='graphic'){stack.append(graphic);continue;}
        if(element==='number'&&!c.show_port_numbers&&!(c.used_for==='console'&&(this.config.reserve_number_rows??[]).includes(r))||element==='description'&&!c.show_description)continue;
        const label=document.createElement('span');label.className='label';label.textContent=element==='number'?(c.show_port_numbers?pad(number,c.port_number_digits):'\u00a0'):descriptionText(port.description,c.description_max_length);if(element==='description')label.title=port.description;stack.append(label);
      }
      grid.append(stack);
    }
    outer.append(grid);viewport.append(outer);this.cluster=c;this.graphics=graphics;this.signature=signature;this.switchSignature=switchSignature;this.shadowRoot.replaceChildren(style,viewport);
  }
}
if(!customElements.get('ethernet-network-cluster'))customElements.define('ethernet-network-cluster',EthernetNetworkCluster);
export {EthernetNetworkCluster,portNumber,coord,descriptionText,popupConfig,occupied,passiveGraphic};

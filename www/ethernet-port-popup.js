// Ethernet port popup v1.6: explicit registry bindings, optional fields and nested tabs.
const i18n=()=>globalThis.EthernetPortTranslations;
const tr=(s,l='en')=>i18n()?.translate(s,l)??s;
const graphics=()=>globalThis.EthernetPortGraphics;
const jetstreamBackend=c=>graphics()?.isBackend(c)??false;
const jetstreamLease=(...args)=>graphics().lease(...args);
const jetstreamService=(...args)=>graphics().service(...args);
const jetstreamAttach=card=>graphics()?.attach(card);
const jetstreamDetach=card=>graphics()?.detach(card);
const entityFor=(c,k)=>c.entities?.[k]??(c.entity_patterns?.[k]??c.entity_pattern??'').replaceAll('{port}',String(c.port)).replaceAll('{field}',k);
const checkPrefix=c=>{if(!/^[a-z][a-z0-9_]*$/.test(c.helper_prefix??''))throw Error('helper_prefix required');};
const ui = h => h?.states?.['sensor.ethernet_port_interface_configuration']?.attributes;

const unknown = v => /^(unknown|unavailable)(?:\b|$)/i.test(String(v)) || v === '';
function hasPort(s,p){if(Array.isArray(s))return s.map(String).includes(String(p));return String(s??'').split(',').some(t=>{const m=t.trim().match(/^1\/0\/(\d+)(?:-(?:1\/0\/)?(\d+))?$/);return m&&p>=Number(m[1])&&p<=Number(m[2]??m[1]);});}
function resolvePopup(config,options){
  const resolve=row=>({...row,...(typeof row.entity==='string'?{entity:row.entity.replaceAll('{port}',String(options.port)).replaceAll('{prefix}',options.backend_prefix??'jetstream')}: {})});
  const group=g=>({...g,sensors:(g.sensors??[]).map(resolve),...(g.groups?{groups:g.groups.map(group)}:{})});
  return config.tabs===true?{...config,groups:config.groups.map(group)}:{...config,sensors:config.sensors.map(resolve)};
}
function jetstreamPopupRead(hass,options,rows){
  if(!jetstreamBackend(options)||document.visibilityState!=='visible')return;
  const prefix=options.backend_prefix??'jetstream',physicalPort=options.backend_port??options.port,base=`sensor.${prefix}_port_${physicalPort}_`;
  const fields=[...new Set(rows.flatMap(row=>[row,...(row.pairs??[])]).flatMap(row=>typeof row.entity==='string'&&row.entity.startsWith(base)?[row.entity.slice(base.length)]:[]))];
  if(fields.length)jetstreamLease(true).then(active=>active?jetstreamService(hass,'request',{scope:'port',port:physicalPort,fields}):null).catch(err=>console.warn('JetStream popup request failed',err?.message??''));
}

function popup(host,title,content,language='en'){
  const d=document.createElement('dialog');
  d.style.cssText='box-sizing:border-box;width:max-content;max-width:calc(100% - 16px);max-height:calc(100dvh - 16px);min-width:0;overflow:auto;border:1px solid var(--divider-color,#888);border-radius:12px;padding:8px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#222);margin:auto';
  const header=document.createElement('div');header.style.cssText='display:flex;width:100%;box-sizing:border-box;align-items:center;justify-content:space-between;gap:6px;margin:0 0 2px;padding:0;border:0;line-height:1.15';
  const heading=document.createElement('strong');heading.textContent=title;heading.style.cssText='font-size:15px;line-height:1.15;margin:0;padding:0;min-width:0;overflow-wrap:anywhere;flex:1;text-align:left';
  const close=document.createElement('button');close.type='button';close.textContent='×';close.setAttribute('aria-label',tr('Close',language));close.style.cssText='border:0;background:transparent;color:var(--primary-color,#03a9f4);font-size:24px;line-height:1;cursor:pointer;margin:0 0 0 auto;padding:0;flex:none;width:auto;height:auto;min-width:0;min-height:0;max-width:none;max-height:none;display:block;box-sizing:border-box';close.className='ethernet-popup-close';close.onclick=()=>d.close();const controlStyle=document.createElement('style');controlStyle.textContent='.ethernet-popup-close:hover,.ethernet-popup-close:focus-visible{color:var(--accent-color,#ff9800)!important}.ethernet-popup-close:focus-visible{outline:2px solid var(--accent-color,#ff9800);outline-offset:2px;border-radius:3px}';header.append(heading,close);d.append(controlStyle,header,content);
  // A modal dialog retargets backdrop clicks to itself. Check geometry as well.
  const outside=e=>{const r=d.getBoundingClientRect();return e.target===d&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom);};
  let backdropDown=false;d.addEventListener('pointerdown',e=>{backdropDown=outside(e);});
  d.addEventListener('click',e=>{if(backdropDown&&outside(e))d.close();backdropDown=false;});
  d.addEventListener('close',()=>d.remove(),{once:true});host.append(d);d.showModal();d.style.display='flex';d.style.flexDirection='column';header.style.flex='0 0 auto';content.style.minHeight='0';return d;
}
function tabs(groups,render,onSelect=null,language='en'){
  const root=document.createElement('div'),bar=document.createElement('div'),body=document.createElement('div');
  root.style.cssText='display:flex;flex-direction:column;width:100%;min-width:0;max-width:100%;min-height:0;flex:0 1 auto';bar.style.cssText='display:flex;flex-wrap:nowrap;justify-content:flex-start;align-items:center;gap:8px;margin:0 0 2px;padding:0;min-width:0;overflow-x:auto;white-space:nowrap;scrollbar-width:thin';bar.setAttribute('role','tablist');bar.style.flex='0 0 auto';
  // All panels occupy the same grid cell. Invisible panels still contribute
  // their intrinsic height, so selecting a tab never changes the dialog height.
  body.style.cssText='display:grid;grid-template-columns:minmax(0,1fr);align-items:start;align-content:start;min-height:0;min-width:0;flex:0 1 auto;overflow-y:auto';
  const panels=groups.map(g=>{const p=document.createElement('div');p.setAttribute('role','tabpanel');p.style.cssText='grid-area:1/1;align-self:start;min-width:0';p.append(render(g.sensors??[],g));body.append(p);return p;});
  const buttons=groups.map((g,i)=>{
    const b=document.createElement('button'),label=document.createElement('span'),reserve=document.createElement('span');
    b.type='button';b.setAttribute('role','tab');b.style.cssText='display:grid;grid-template-columns:max-content;flex:0 0 auto;width:auto;height:auto;min-width:0;min-height:0;max-width:none;max-height:none;box-sizing:border-box;white-space:nowrap;border:0;background:transparent;color:inherit;font:inherit;font-size:11px;line-height:1.15;padding:0;cursor:pointer;margin:0;text-align:left';
    label.textContent=reserve.textContent=tr(g.name,language);
    label.style.cssText='grid-area:1/1;justify-self:start;white-space:nowrap;padding:0 0 1px;margin:0;border-bottom:2px solid transparent';
    reserve.style.cssText='grid-area:1/1;visibility:hidden;pointer-events:none;font-weight:700;white-space:nowrap;padding:0 0 1px;border-bottom:2px solid transparent';reserve.setAttribute('aria-hidden','true');
    b.append(label,reserve);b.tabLabel=label;b.onclick=()=>select(i);bar.append(b);return b;
  });
  function select(i){buttons.forEach((b,k)=>{b.setAttribute('aria-selected',String(k===i));b.tabLabel.style.fontWeight=k===i?'700':'400';b.tabLabel.style.borderBottomColor=k===i?'var(--primary-color,#039be5)':'transparent';panels[k].style.visibility=k===i?'visible':'hidden';panels[k].inert=k!==i;panels[k].setAttribute('aria-hidden',String(k!==i));});body.scrollTop=0;onSelect?.(i);}
  root.append(bar,body);root.tabBar=bar;if(groups.length)select(0);return root;
}
const topologyFields=['tagged_vlans','untagged_vlans','lag_type','lacp_priority','lacp_status'];
function topologyValue(h,options,field){
  const t=h?.states?.[options.topology_entity]?.attributes,p=options.port;
  if(t?.ok!==true)return 'Unavailable';
  if(field==='tagged_vlans'||field==='untagged_vlans'){
    if(!Array.isArray(t.vlans))return 'Unavailable';
    const k=field==='tagged_vlans'?'tagged':'untagged';
    if(t.vlans.some(v=>v?.id==null||!(typeof v[k]==='string'||Array.isArray(v[k]))))return 'Unavailable';
    return t.vlans.filter(v=>hasPort(v[k],p)).map(v=>v.id).join(', ')||'None';
  }
  if(field==='lag_type'){
    if(!Array.isArray(t.lags))return 'Unavailable';
    const g=t.lags.find(g=>hasPort(g.members,p)||String(g.reported_members??'').split(',').map(Number).includes(p));
    return g?String(g.type??'Unknown'):'Not applicable';
  }
  if(!Array.isArray(t.lacp_ports))return 'Unavailable';
  const l=t.lacp_ports.find(l=>Number(l.port)===p);
  if(!l)return 'Not applicable';
  return String((field==='lacp_priority'?l.priority:l.status_raw)??'Unavailable');
}
const formatNumber=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:3}).format(n);
function scaleValue(n,units){let i=0;while(Math.abs(n)>=1000&&i<units.length-1){n/=1000;i++;}if(i<units.length-1&&Math.abs(n)>=999.9995){n/=1000;i++;}return formatNumber(n)+' '+units[i];}
function popupSensorValue(h,row){
  if(row.explicit&&!row.entity)return 'N/A';
  const st=h?.states?.[row.entity];let v=st?.state,u=st?.attributes?.unit_of_measurement;
  if(row.explicit&&(!st||st.state==='unavailable'))return 'Unavailable';
  if(row.explicit&&st.state==='unknown')return 'Unknown';
  if(row.attribute!==undefined){v=st?.attributes?.[row.attribute];u=undefined;}
  const match=String(row.entity??'').match(/^(sensor\.[a-z0-9_]+_port_\d+)_([a-z0-9_]+)$/);
  if(row.attribute===undefined&&st?.attributes?.value!=null)v=st.attributes.value;
  else if(!row.explicit&&row.attribute===undefined&&match&&(!st||unknown(v)))v=h?.states?.[match[1]]?.attributes?.[match[2]]??v;
  if(Array.isArray(v))return v.length?v.join(', '):'None';
  if(v&&typeof v==='object')return JSON.stringify(v);
  if(row.explicit&&(v===undefined||v===null))return 'Unavailable';if(row.explicit&&String(v).toLowerCase()==='unavailable')return 'Unavailable';if(row.explicit&&String(v).toLowerCase()==='unknown')return 'Unknown';if(v===undefined||v===null||unknown(v))return 'N/A';if(String(v).trim()==='')return '—';
  const text=String(v).trim(),m=text.match(/^([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:\s*([A-Za-z%/]+))?$/);
  if(!m)return u?text+' '+u:text;
  const unit=m[2]??u??'',n=Number(m[1]);if(!Number.isFinite(n))return text;
  if(row.format==='speed'){
    const units=['bps','kbps','Mbps','Gbps','Tbps','Pbps','Ebps','Zbps','Ybps'];const i=units.indexOf(unit);if(i>=0&&Number.isFinite(n*1000**i))return scaleValue(n*1000**i,units);
  }else if(row.format==='data'){
    const units=['B','KB','MB','GB','TB','PB','EB','ZB','YB'];const i=units.indexOf(unit);if(i>=0&&Number.isFinite(n*1000**i))return scaleValue(n*1000**i,units);
  }else if(row.format==='number'){if(row.scale==='packets'&&Math.abs(n)>=1000)return scaleValue(n,['','K','M','G','T','P','E','Z','Y']).trim();return formatNumber(n)+(unit?' '+unit:'');}
  return u&&!m[2]?text+' '+u:text;
}
function popupGroups(config){
  if(!config||typeof config!=='object')throw Error('Invalid popup configuration');
  const groups=config.tabs===true?config.groups:[{name:'',sensors:config.sensors}];
  const validGroup=g=>g&&Array.isArray(g.sensors)&&(g.sensors.length>0||Array.isArray(g.groups)&&g.groups.length>0&&g.groups.every(validGroup))&&(config.tabs!==true||typeof g.name==='string'&&g.name.trim());
  if(!Array.isArray(groups)||!groups.every(validGroup))throw Error('Invalid popup groups');
  const rows=groups.flatMap(g=>[...g.sensors,...(g.groups??[]).flatMap(x=>x.sensors)]);
  if(rows.some(r=>!r||(!r.explicit&&!['faults',...topologyFields].includes(r.field)&&(typeof r.entity!=='string'||!/^\w+\.\w+$/.test(r.entity)))||(r.name!==undefined&&typeof r.name!=='string')||(r.format!==undefined&&!['number','speed','data'].includes(r.format))))throw Error('Invalid popup entity or format');
  return {groups,tabbed:config.tabs===true&&groups.length>0&&(config.registry_mode?true:rows.length>2)};
}
const statusFields=new Set(['admin_status','health','status','configured_speed','duplex','flow_control','poe_enabled','poe_class','poe_status','poe_priority','poe_faults','eee','acceptable_frames','ingress_filtering','igmp_snooping','mld_snooping','loopback_enabled','loopback_state','loopback_block_state','dldp_enabled','dldp_protocol','dldp_link','dldp_neighbor','stp_enabled','stp_state','stp_role','stp_fault','lag_membership','lag_type','lacp_status','private_vlan_role','port_isolation','optical_module_status','optical_loss_signal','optical_tx_fault','tagged_vlans','untagged_vlans','secondary_vlans']);
function fieldKey(row){return row.field??row.attribute??String(row.entity??'').match(/_port_\d+_(.+)$/)?.[1]??String(row.entity??'').match(/_switch_(.+)$/)?.[1];}
function displayValue(h,row,options,text,language){
  const key=fieldKey(row),labels=options.cable_pair_labels??(row.explicit?{a:'A',b:'B',c:'C',d:'D'}:i18n()?.profileLabels(h,options.backend_prefix??'jetstream')?.cable_pair_labels??{a:'A',b:'B',c:'C',d:'D'});
  if(key==='cable_status'||key==='cable_distance'){
    if(row.pairs)return row.pairs.map(pair=>`${pair.label}: ${tr(popupSensorValue(h,pair),language)}`).join('\n');
    const attrs=row.explicit?{}:h?.states?.[`sensor.${options.backend_prefix??'jetstream'}_port_${options.port}`]?.attributes??{};
    const suffix=key==='cable_status'?'status':'distance';
    const values=Object.keys(labels).map(p=>[p,attrs[`cable_${p}_${suffix}`]]);
    if(values.some(([,v])=>v!==null&&v!==undefined&&v!==''))return values.map(([p,v])=>`${labels[p]}: ${tr(v==null||v===''?'N/A':String(v),language)}`).join('\n');
    // Compatibility with aggregate strings or cached data from older backend versions.
    if(/^[ABCD]:/i.test(text))return text.split(/;\s*/).map(line=>{const m=line.match(/^([ABCD]):\s*(.*)$/i);return m?`${labels[m[1].toLowerCase()]}: ${tr(m[2],language)}`:line;}).join('\n');
    return tr(text,language);
  }
  if(key==='faults'){
    const raw=h?.states?.[row.entity]?.attributes?.[row.attribute??'value'];
    const lines=Array.isArray(raw)?(raw.length?raw:['None']):String(text).split('\n');
    return lines.map(v=>i18n()?.fault(v,language,labels)??v).join('\n');
  }
  if(row.explicit&&['Unavailable','Unknown','N/A'].includes(text)&&(!row.entity||!h?.states?.[row.entity]||['unavailable','unknown'].includes(h.states[row.entity].state)))return tr(text,language);
  if(statusFields.has(key)||key?.endsWith('_alarm')||row.translate_value===true)return tr(text,language);
  // Translate actual missing-value placeholders, not user-entered aliases/names.
  const st=h?.states?.[row.entity],raw=row.attribute===undefined?(st?.attributes?.value??st?.state):st?.attributes?.[row.attribute];
  if(raw==null&&text==='N/A')return tr(text,language);
  return text;
}
function portPopup(host,config,hass,title,model,options){
  const language=options.language??config.language??'en';
  const {groups,tabbed}=popupGroups(resolvePopup(config,options)),tables=[];let hassLatest=hass,selected=0,dialog=null;
  let nestedSelected=0;const refresh=()=>{const g=groups[selected];if(g)jetstreamPopupRead(hassLatest,options,tabbed?(g.groups?g.groups[nestedSelected]?.sensors??[]:g.sensors):groups.flatMap(g=>g.sensors));};
  const wrapper=document.createElement('div');wrapper.style.cssText='display:flex;flex-direction:column;flex:0 1 auto;width:100%;min-width:0;max-width:100%;min-height:0;font-size:11px;line-height:1.15;color:var(--primary-text-color)';
  function render(rows){const el=document.createElement('div'),cells=[];el.style.cssText='display:grid;align-items:start;column-gap:8px;row-gap:0;width:100%;min-width:0;max-width:100%;box-sizing:border-box';for(const row of rows){const label=document.createElement('span'),value=document.createElement('span');for(const cell of [label,value])cell.style.cssText='min-width:0;white-space:pre-wrap;overflow-wrap:anywhere;align-self:start;text-align:left';value.style.textAlign='right';cells.push({label,value,row});el.append(label,value);}tables.push({el,cells});return el;}
  const nestedRoots=new Map();const tabRoot=tabbed?tabs(groups,(rows,g)=>{if(!g.groups)return render(rows);let index=0;const root=tabs(g.groups,render,i=>{index=i;if(groups[selected]===g){nestedSelected=i;if(dialog?.open)refresh();}},language);nestedRoots.set(g,()=>index);return root;},i=>{selected=i;nestedSelected=nestedRoots.get(groups[i])?.()??0;if(dialog?.open)refresh();},language):null;
  if(!groups.length){wrapper.textContent=tr('No Port Settings Available',language);}else wrapper.append(tabRoot??render(groups.flatMap(g=>g.sensors)));
  dialog=popup(host,config.title??`${tr('Port',language)} ${String(options.port).padStart(2,'0')}`,wrapper,language);refresh();
  const visibleRefresh=()=>{if(dialog.open&&document.visibilityState==='visible')refresh();};
  document.addEventListener('visibilitychange',visibleRefresh);
  dialog.addEventListener('close',()=>document.removeEventListener('visibilitychange',visibleRefresh),{once:true});
  const probe=document.createElement('span');probe.style.cssText='position:fixed;visibility:hidden;pointer-events:none;width:max-content;max-width:none;white-space:pre;font-size:11px;line-height:1.15;left:0;top:0';wrapper.append(probe);
  const measure=text=>{probe.textContent=text;return Math.ceil(probe.getBoundingClientRect().width);};
  let signature=null;
  function update(h){if(!dialog.open)return;let m;const values=[];for(const table of tables)for(const {label,value,row} of table.cells){const name=row.name??h?.states?.[row.entity]?.attributes?.friendly_name??row.entity??row.field;let text;if(row.explicit){if(row.pairs){text=row.pairs.map(pair=>`${pair.label}: ${popupSensorValue(h,pair)}`).join('\n');}else text=popupSensorValue(h,row);}else if(row.field==='faults'){m??=model(h);text=m?[m.faults.length?m.faults.join('\n'):'No reported faults',...m.notices].join('\n'):'Unavailable';}else if(topologyFields.includes(row.field))text=topologyValue(h,options,row.field);else text=popupSensorValue(h,row);const translatedName=row.name!==undefined?tr(name,language):name;const translatedValue=displayValue(h,row,options,text,language);label.textContent=translatedName;value.textContent=translatedValue;values.push(translatedName,translatedValue);}
    const next=JSON.stringify(values);if(signature===next||!tables.length)return;signature=next;
    let widest=0,labelWidth=1,valueWidth=1;
    for(const {cells} of tables){const a=Math.max(1,...cells.map(c=>measure(c.label.textContent))),b=Math.max(1,...cells.map(c=>measure(c.value.textContent)));labelWidth=Math.max(labelWidth,a);valueWidth=Math.max(valueWidth,b);widest=Math.max(widest,a+b+8);}
    const barWidth=bar=>Math.ceil([...bar.children].reduce((n,b)=>n+b.getBoundingClientRect().width,0)+Math.max(0,bar.children.length-1)*8);const tabWidth=tabRoot?Math.max(0,...[...tabRoot.querySelectorAll('[role=tablist]')].map(barWidth)):0;
    widest=Math.max(widest,tabWidth,labelWidth+valueWidth+8);
    for(const {el} of tables){el.style.width='100%';el.style.gridTemplateColumns=`minmax(0, ${labelWidth/(labelWidth+valueWidth)}fr) minmax(0, ${valueWidth/(labelWidth+valueWidth)}fr)`;}
    wrapper.style.width=`${widest}px`;dialog.style.width=`${widest+18}px`;

  }
  update(hass);document.fonts?.ready.then(()=>{signature=null;update(hassLatest);});
  return {dialog,update(h){hassLatest=h;update(h);}};
}

class EthernetPortDetails extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});}
  setConfig(c){if(!Number.isInteger(c.port)||c.port<1)throw Error('Positive port number required');checkPrefix(c);this.config=c;this.render();if(this.isConnected&&jetstreamBackend(c))jetstreamAttach(this);}
  set hass(h){this._hass=h;this.render();if(this.isConnected&&jetstreamBackend(this.config))jetstreamAttach(this);}
  connectedCallback(){if(jetstreamBackend(this.config))jetstreamAttach(this);}
  disconnectedCallback(){jetstreamDetach(this);}
  getCardSize(){return 8;}
  render(){if(!this.config||!this._hass)return;const p=this.config.port;const rows=ui(this._hass)?.detail_rows?.[this.config.medium==='sfp'?'sfp':'copper'];if(!Array.isArray(rows))return;this.shadowRoot.innerHTML='<style>ha-card{padding:0;margin:8px 4px;width:calc(100% - 8px);max-width:460px;border:none;box-shadow:none;cursor:default}h3{font-size:16px;font-weight:bold;margin:0 0 4px}.data{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0;padding:0;margin:0;line-height:1.2;font-size:13px}.data span{padding:0;margin:0;overflow-wrap:anywhere}.data span:nth-child(even){text-align:right}</style><ha-card><h3></h3><div class="data"></div></ha-card>';this.shadowRoot.querySelector('h3').textContent=this.config.title??`${tr('Ethernet Port',this.config.language)} #${p}`;const el=this.shadowRoot.querySelector('.data');for(const [label,id] of rows){const st=this._hass.states[entityFor(this.config,id)],v=st?.state,u=st?.attributes?.unit_of_measurement;for(const text of [tr(label,this.config.language),displayValue(this._hass,{entity:entityFor(this.config,id),field:id},this.config,v===undefined?'Unavailable':v.trim()===''?'—':u?v+' '+u:v,this.config.language??'en')]){const span=document.createElement('span');span.textContent=text;el.append(span);}}}
}

if(!customElements.get('ethernet-port-details'))customElements.define('ethernet-port-details',EthernetPortDetails);
globalThis.EthernetPortPopup=Object.freeze({open:portPopup,popup});
export {popup,tabs,popupSensorValue,topologyValue,popupGroups,resolvePopup,portPopup,displayValue};

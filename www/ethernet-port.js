// Ethernet port graphics v2.1: registry-aware, explicit sensor bindings; legacy adapter retained.
const tr=(s,l='en')=>globalThis.EthernetPortTranslations?.translate(s,l)??s;
const SVG = {"ethernet-port-above": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"64\" height=\"64\" viewBox=\"0 0 64 64\" fill=\"none\">\n  <title>Ethernet port above</title>\n  <style>\n    /* Defaults follow the configuration reference. */\n    svg {\n      --ethernet-port-bg-default: #CCCCCC;\n      --ethernet-pill-bg-default: var(--ethernet-jack-bg, #FFFFFF);\n      --ethernet-pill-text-default: var(--ethernet-jack-bg, #FFFFFF);\n    }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) {\n      --ethernet-pill-bg-default: #666666;\n      --ethernet-pill-text-default: #FFFFFF;\n    }\n    #ethernet-pill-overlay { display: none; }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) #ethernet-pill-overlay {\n      display: inline;\n    }\n  </style>\n\n  <rect id=\"ethernet-outer-housing\" x=\"3.8\" y=\"3.8\" width=\"56.4\" height=\"56.4\" rx=\"1\" fill=\"var(--ethernet-port-bg, var(--ethernet-port-bg-default))\" stroke=\"var(--ethernet-outer-outline, currentColor)\" stroke-width=\"2.2\"/>\n\n  <path id=\"ethernet-jack\" d=\"M11 27H21V22.5H25.5V18.5H38.5V22.5H43V27H53V53H11Z\" fill=\"var(--ethernet-jack-bg, #FFFFFF)\" stroke=\"var(--ethernet-jack-outline, #666666)\" stroke-width=\"2.1\" stroke-linejoin=\"round\"/>\n\n  <rect id=\"ethernet-alternate-light\" x=\"9.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-alternate-status, #999999)\"/>\n  <rect id=\"ethernet-link-light\" x=\"43.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-link-status, #999999)\"/>\n\n  <path id=\"ethernet-trunk-symbol\" d=\"M32 16.35 V10.1 M32 12.0 L29.1 10.1 M32 12.0 L34.9 10.1\" stroke=\"var(--ethernet-trunk-status, var(--ethernet-port-bg, var(--ethernet-port-bg-default)))\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><g id=\"ethernet-pill-overlay\">\n    <rect id=\"ethernet-pill-bg\" x=\"17.75\" y=\"32.9\" width=\"28.5\" height=\"16.2\" rx=\"6.3\" fill=\"var(--ethernet-pill-bg, var(--ethernet-pill-bg-default))\"/>\n    <g font-family=\"Arial, Arimo, sans-serif\" font-weight=\"800\" text-anchor=\"middle\" fill=\"var(--ethernet-pill-text, var(--ethernet-pill-text-default))\">\n      <text id=\"ethernet-pill-top\" x=\"21.52\" y=\"40\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-bottom\" x=\"21.52\" y=\"46.18\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-number\" x=\"34.728\" y=\"46.18\" font-size=\"14.2\"/>\n    </g>\n  </g>\n</svg>\n", "ethernet-port-below": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"64\" height=\"64\" viewBox=\"0 0 64 64\" fill=\"none\">\n  <title>Ethernet port below</title>\n  <style>\n    /* Defaults follow the configuration reference. */\n    svg {\n      --ethernet-port-bg-default: #CCCCCC;\n      --ethernet-pill-bg-default: var(--ethernet-jack-bg, #FFFFFF);\n      --ethernet-pill-text-default: var(--ethernet-jack-bg, #FFFFFF);\n    }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) {\n      --ethernet-pill-bg-default: #666666;\n      --ethernet-pill-text-default: #FFFFFF;\n    }\n    #ethernet-pill-overlay { display: none; }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) #ethernet-pill-overlay {\n      display: inline;\n    }\n  </style>\n\n  <g transform=\"translate(0 64) scale(1 -1)\">\n  <rect id=\"ethernet-outer-housing\" x=\"3.8\" y=\"3.8\" width=\"56.4\" height=\"56.4\" rx=\"1\" fill=\"var(--ethernet-port-bg, var(--ethernet-port-bg-default))\" stroke=\"var(--ethernet-outer-outline, currentColor)\" stroke-width=\"2.2\"/>\n\n  <path id=\"ethernet-jack\" d=\"M11 27H21V22.5H25.5V18.5H38.5V22.5H43V27H53V53H11Z\" fill=\"var(--ethernet-jack-bg, #FFFFFF)\" stroke=\"var(--ethernet-jack-outline, #666666)\" stroke-width=\"2.1\" stroke-linejoin=\"round\"/>\n\n  <rect id=\"ethernet-alternate-light\" x=\"9.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-alternate-status, #999999)\"/>\n  <rect id=\"ethernet-link-light\" x=\"43.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-link-status, #999999)\"/>\n\n  </g>\n\n  <path id=\"ethernet-trunk-symbol\" d=\"M32 53.9 V47.65 M32 49.55 L29.1 47.65 M32 49.55 L34.9 47.65\" stroke=\"var(--ethernet-trunk-status, var(--ethernet-port-bg, var(--ethernet-port-bg-default)))\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><g id=\"ethernet-pill-overlay\">\n    <rect id=\"ethernet-pill-bg\" x=\"17.75\" y=\"14.9\" width=\"28.5\" height=\"16.2\" rx=\"6.3\" fill=\"var(--ethernet-pill-bg, var(--ethernet-pill-bg-default))\"/>\n    <g font-family=\"Arial, Arimo, sans-serif\" font-weight=\"800\" text-anchor=\"middle\" fill=\"var(--ethernet-pill-text, var(--ethernet-pill-text-default))\">\n      <text id=\"ethernet-pill-top\" x=\"21.52\" y=\"22.2\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-bottom\" x=\"21.52\" y=\"28.38\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-number\" x=\"34.728\" y=\"28.38\" font-size=\"14.2\"/>\n    </g>\n  </g>\n</svg>\n", "ethernet-sfp-above": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"64\" height=\"64\" viewBox=\"0 0 64 64\" fill=\"none\">\n  <title>Ethernet SFP port above</title>\n  <style>\n    /* Defaults follow the configuration reference. */\n    svg {\n      --ethernet-port-bg-default: #CCCCCC;\n      --ethernet-pill-bg-default: var(--ethernet-jack-bg, #FFFFFF);\n      --ethernet-pill-text-default: var(--ethernet-jack-bg, #FFFFFF);\n    }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) {\n      --ethernet-pill-bg-default: #666666;\n      --ethernet-pill-text-default: #FFFFFF;\n    }\n    #ethernet-pill-overlay { display: none; }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) #ethernet-pill-overlay {\n      display: inline;\n    }\n  </style>\n\n  <rect id=\"ethernet-outer-housing\" x=\"3.8\" y=\"3.8\" width=\"56.4\" height=\"56.4\" rx=\"1\" fill=\"var(--ethernet-port-bg, var(--ethernet-port-bg-default))\" stroke=\"var(--ethernet-outer-outline, currentColor)\" stroke-width=\"2.2\"/>\n\n  <path id=\"ethernet-jack\" d=\"M12.5 24.5H51.5L53 26V51.5L51.5 53H38V51H26V53H12.5L11 51.5V26Z\" fill=\"var(--ethernet-jack-bg, #FFFFFF)\" stroke=\"var(--ethernet-jack-outline, #666666)\" stroke-width=\"2.1\" stroke-linejoin=\"round\"/>\n\n  <rect id=\"ethernet-alternate-light\" x=\"9.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-alternate-status, #999999)\"/>\n  <rect id=\"ethernet-link-light\" x=\"43.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-link-status, #999999)\"/>\n\n  <path id=\"ethernet-trunk-symbol\" d=\"M32 16.35 V10.1 M32 12.0 L29.1 10.1 M32 12.0 L34.9 10.1\" stroke=\"var(--ethernet-trunk-status, var(--ethernet-port-bg, var(--ethernet-port-bg-default)))\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><g id=\"ethernet-pill-overlay\">\n    <rect id=\"ethernet-pill-bg\" x=\"17.75\" y=\"30.65\" width=\"28.5\" height=\"16.2\" rx=\"6.3\" fill=\"var(--ethernet-pill-bg, var(--ethernet-pill-bg-default))\"/>\n    <g font-family=\"Arial, Arimo, sans-serif\" font-weight=\"800\" text-anchor=\"middle\" fill=\"var(--ethernet-pill-text, var(--ethernet-pill-text-default))\">\n      <text id=\"ethernet-pill-top\" x=\"21.52\" y=\"37.75\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-bottom\" x=\"21.52\" y=\"43.93\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-number\" x=\"34.728\" y=\"43.93\" font-size=\"14.2\"/>\n    </g>\n  </g>\n</svg>\n", "ethernet-sfp-below": "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"64\" height=\"64\" viewBox=\"0 0 64 64\" fill=\"none\">\n  <title>Ethernet SFP port below</title>\n  <style>\n    /* Defaults follow the configuration reference. */\n    svg {\n      --ethernet-port-bg-default: #CCCCCC;\n      --ethernet-pill-bg-default: var(--ethernet-jack-bg, #FFFFFF);\n      --ethernet-pill-text-default: var(--ethernet-jack-bg, #FFFFFF);\n    }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) {\n      --ethernet-pill-bg-default: #666666;\n      --ethernet-pill-text-default: #FFFFFF;\n    }\n    #ethernet-pill-overlay { display: none; }\n    svg:has(#ethernet-pill-top:not(:empty), #ethernet-pill-bottom:not(:empty), #ethernet-pill-number:not(:empty)) #ethernet-pill-overlay {\n      display: inline;\n    }\n  </style>\n\n  <g transform=\"translate(0 64) scale(1 -1)\">\n  <rect id=\"ethernet-outer-housing\" x=\"3.8\" y=\"3.8\" width=\"56.4\" height=\"56.4\" rx=\"1\" fill=\"var(--ethernet-port-bg, var(--ethernet-port-bg-default))\" stroke=\"var(--ethernet-outer-outline, currentColor)\" stroke-width=\"2.2\"/>\n\n  <path id=\"ethernet-jack\" d=\"M12.5 24.5H51.5L53 26V51.5L51.5 53H38V51H26V53H12.5L11 51.5V26Z\" fill=\"var(--ethernet-jack-bg, #FFFFFF)\" stroke=\"var(--ethernet-jack-outline, #666666)\" stroke-width=\"2.1\" stroke-linejoin=\"round\"/>\n\n  <rect id=\"ethernet-alternate-light\" x=\"9.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-alternate-status, #999999)\"/>\n  <rect id=\"ethernet-link-light\" x=\"43.1\" y=\"9.3\" width=\"11.8\" height=\"9.6\" rx=\"0.8\" fill=\"var(--ethernet-link-status, #999999)\"/>\n\n  </g>\n\n  <path id=\"ethernet-trunk-symbol\" d=\"M32 53.9 V47.65 M32 49.55 L29.1 47.65 M32 49.55 L34.9 47.65\" stroke=\"var(--ethernet-trunk-status, var(--ethernet-port-bg, var(--ethernet-port-bg-default)))\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><g id=\"ethernet-pill-overlay\">\n    <rect id=\"ethernet-pill-bg\" x=\"17.75\" y=\"17.15\" width=\"28.5\" height=\"16.2\" rx=\"6.3\" fill=\"var(--ethernet-pill-bg, var(--ethernet-pill-bg-default))\"/>\n    <g font-family=\"Arial, Arimo, sans-serif\" font-weight=\"800\" text-anchor=\"middle\" fill=\"var(--ethernet-pill-text, var(--ethernet-pill-text-default))\">\n      <text id=\"ethernet-pill-top\" x=\"21.52\" y=\"24.45\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-bottom\" x=\"21.52\" y=\"30.63\" font-size=\"5.8\"/>\n      <text id=\"ethernet-pill-number\" x=\"34.728\" y=\"30.63\" font-size=\"14.2\"/>\n    </g>\n  </g>\n</svg>\n"};
const hex = v => typeof v === 'string' && /^#?[0-9a-f]{6}$/i.test(v);
const norm = v => '#' + v.replace(/^#/,'').toUpperCase();
function bindingState(h,binding){
  if(!binding)return {value:undefined,unit:undefined,configured:false};
  const [id,attribute]=binding.split(':',2),st=h?.states?.[id];
  if(!st||/^(unavailable|unknown)$/i.test(st.state))return {value:st?.state??'unavailable',configured:true};
  return {value:attribute===undefined?(st.attributes?.value??st.state):st.attributes?.[attribute],unit:attribute===undefined?st.attributes?.unit_of_measurement:undefined,configured:true};
}
const state = (h,id) => {const v=bindingState(h,id).value;return v??'unavailable';};
const unknown = v => /^(unknown|unavailable)(?:\b|$)/i.test(String(v)) || v === '';
const num = v => unknown(v) || !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:\s*(?:W|[kMGT]?bps|%))?$/i.test(String(v).trim()) ? NaN : parseFloat(v);
const clamp = p => Math.min(100,Math.max(0,p));
const key = (i,f,prefix) => `input_text.${prefix}_${String(i).padStart(2,'0')}_${f}`;
const entityFor=(c,k)=>c.entities?.[k]??(c.entity_patterns?.[k]??c.entity_pattern??'').replaceAll('{port}',String(c.port)).replaceAll('{field}',k);
const checkPrefix=c=>{if(!c.registry_mode&&!c.switch_id&&!c.entities&&!/^[a-z][a-z0-9_]*$/.test(c.helper_prefix??''))throw Error('helper_prefix or explicit sensor bindings required');};
const DEFAULT_PALETTE = {"defaults":{"outer-outline":"currentColor","jack-outline":"#666666","port-bg":"#CCCCCC","jack-bg":"#FFFFFF","alternate-status":"#999999","link-status":"#999999","pill-bg":"#666666","pill-text":"#FFFFFF"},"admin":{"unknown":"#999999","disabled":"#666666","enabled":"#00FF66","warning":"#FFCC00","fault":"#FF0000"},"flow":{"unknown":"#CCCCCC","disabled":"#FFFFFF","enabled":"#99CCFF"},"speed":{"10":"#FFFFFF","100":"#FF9900","1000":"#00FF66","2500":"#0033FF","5000":"#9900FF","10000":"#00CCCC","25000":"#FFFF00","40000":"#FF3399","100000":"#00FFFF","400000":"#3333CC"},"poe":{"unknown":"#999999","disabled":"#666666","idle":"#CCCC99","af":"#FFCC00","at":"#FF9900","bt3":"#FF6600","bt4":"#FF3300","fault":"#FF0000"},"watts":{"af":15.4,"at":30,"bt3":60,"bt4":90},"tagged":"#003366","health":{"unknown":"#999999","disabled":"#666666","idle":"#CCCC99","healthy":"#00FF66","warning":"#FFCC00","fault":"#FF0000"},"poe_classes":{"0":"#FFFF99","1":"#CCFFCC","2":"#FFFF00","3":"#CCFF33","4":"#FFCC00","5":"#FF9900","6":"#FF6600","7":"#FF0000","8":"#CC0033"}};
const cfg = (h,options={}) => options.registry_mode||options.switch_id||!options.helper_prefix ? DEFAULT_PALETTE : h?.states?.['sensor.ethernet_port_graphics_configuration']?.attributes?.palette??DEFAULT_PALETTE;
// Viewer-demand polling. One lease per browser document, not per port card.
const jetstreamViewers=new Map();
const jetstreamSession=globalThis.crypto?.randomUUID?.()??`js-${Date.now()}-${Math.random().toString(36).slice(2)}`;
let jetstreamSequence=0,jetstreamLastActive=false,jetstreamLastHass=null,jetstreamHeartbeat=null,jetstreamHidden=false,jetstreamScheduled=false;
const jetstreamPath=()=>location.pathname.replace(/\/$/,'');
const jetstreamBackend=c=>c?.backend===true||(!c?.registry_mode&&String(c?.entity_pattern??'').startsWith('sensor.jetstream_port_'));
function jetstreamVisible(card,path){
  if(!card.isConnected||path!==jetstreamPath()||!card.getClientRects().length)return false;
  for(let node=card;node instanceof Element;node=node.parentElement??node.getRootNode()?.host){
    const css=getComputedStyle(node);if(node.hidden||css.display==='none'||css.visibility==='hidden'||css.visibility==='collapse')return false;
  }
  return true;
}
function jetstreamService(hass,service,data){
  if(!hass?.callService)return Promise.reject(new Error('Home Assistant not connected'));
  try{return Promise.resolve(hass.callService('jetstream_backend',service,data));}catch(err){return Promise.reject(err);}
}
function jetstreamLease(heartbeat=false){
  let active=false;
  if(!jetstreamHidden&&document.visibilityState==='visible')for(const [card,path] of jetstreamViewers){
    if(jetstreamVisible(card,path)&&card._hass){jetstreamLastHass=card._hass;active=true;break;}
  }
  if(!jetstreamLastHass)return Promise.resolve(false);
  if(active===jetstreamLastActive&&!(active&&heartbeat))return Promise.resolve(active);
  const sequence=++jetstreamSequence;jetstreamLastActive=active;
  return jetstreamService(jetstreamLastHass,'viewer',{session:jetstreamSession,active,sequence}).then(()=>active).catch(()=>{if(sequence===jetstreamSequence)jetstreamLastActive=null;return false;});
}
function jetstreamAttach(card){
  const added=!jetstreamViewers.has(card);
  if(added)jetstreamViewers.set(card,jetstreamPath());
  if(card._hass)jetstreamLastHass=card._hass;
  if(jetstreamHeartbeat===null)jetstreamHeartbeat=setInterval(()=>jetstreamLease(true),30000);
  if((added||jetstreamLastActive!==true)&&!jetstreamScheduled){
    jetstreamScheduled=true;requestAnimationFrame(()=>{jetstreamScheduled=false;jetstreamLease();});
  }
}
function jetstreamDetach(card){
  jetstreamViewers.delete(card);jetstreamLease();
  if(!jetstreamViewers.size&&jetstreamHeartbeat!==null){clearInterval(jetstreamHeartbeat);jetstreamHeartbeat=null;}
}
function jetstreamRoute(){jetstreamLease();requestAnimationFrame(()=>jetstreamLease());}
document.addEventListener('visibilitychange',jetstreamRoute);
window.addEventListener('location-changed',jetstreamRoute);
window.addEventListener('popstate',jetstreamRoute);
window.addEventListener('pagehide',()=>{jetstreamHidden=true;jetstreamLease();});
window.addEventListener('pageshow',()=>{jetstreamHidden=false;jetstreamRoute();});


const registryClients=new WeakMap();
function registryClient(hass){
  const connection=hass?.connection;
  if(!connection||!hass?.callWS)throw Error('Home Assistant not connected');
  let client=registryClients.get(connection);
  if(client){client.hass=hass;return client;}
  client={hass,snapshot:null,listeners:new Set(),unsub:null,starting:null,pending:null,again:false};
  const emit=(error=null)=>{for(const fn of [...client.listeners]){try{fn(client.snapshot,error);}catch(e){console.error('Ethernet registry listener',e);}}};
  client.accept=data=>{if(!data?.registry)return;if(!client.snapshot||data.registry.revision>=client.snapshot.registry.revision){client.snapshot={registry:data.registry,schema:data.schema??client.snapshot?.schema};emit();}};
  client.refresh=()=>{if(client.pending){client.again=true;return client.pending;}client.pending=(async()=>{try{do{client.again=false;client.accept(await client.hass.callWS({type:'ethernet_registry/get'}));}while(client.again);}catch(e){emit(e);throw e;}finally{client.pending=null;}})();return client.pending;};
  client.start=()=>{if(!client.starting&&!client.unsub){client.starting=Promise.resolve(connection.subscribeMessage(()=>client.refresh().catch(()=>{}),{type:'ethernet_registry/subscribe'})).then(unsub=>{if(client.listeners.size)client.unsub=unsub;else unsub();}).catch(e=>emit(e)).finally(()=>{client.starting=null;});}return client.refresh();};
  client.watch=fn=>{client.listeners.add(fn);if(client.snapshot)fn(client.snapshot,null);client.start().catch(()=>{});return ()=>{client.listeners.delete(fn);if(!client.listeners.size&&client.unsub){client.unsub();client.unsub=null;}};};
  client.mutate=async(action,payload,revision)=>{const data=await client.hass.callWS({type:'ethernet_registry/mutate',action,payload,expected_revision:revision});if(action!=='preview_vlans')client.accept(data);return data;};
  registryClients.set(connection,client);return client;
}
function registryVlanColor(sw,pvid){if(!sw||sw.assign_vlan_colors===false)return '#CCCCCC';const row=sw.vlans?.find(v=>Number(v.id)===Number(pvid))??sw.vlans?.find(v=>v.id===1);return hex(row?.color)?norm(row.color):'#CCCCCC';}
globalThis.EthernetRegistryClient=Object.freeze({get:registryClient,read:bindingState,vlanColor:registryVlanColor});

const animations = new WeakMap();
function blinkSequence(percentage,color,defaultBGColor,alternateColor=null,steps=1,alternateSteps=0,cycles=1,alternateCycles=0,rate=2500){
  if(!hex(color)||!hex(defaultBGColor)||!Number.isFinite(percentage)||percentage<0||percentage>100) throw Error('Invalid blink colors or percentage');
  for(const [n,min,max] of [[steps,1,5],[alternateSteps,0,5],[cycles,1,5],[alternateCycles,0,5],[rate,2500,10000]])if(!Number.isInteger(n)||n<min||n>max)throw Error('Invalid blink timing');
  const enabled=Boolean(alternateColor)&&alternateSteps>0&&alternateCycles>0;
  if(enabled&&!hex(alternateColor))throw Error('Invalid alternate color');
  const seq=[];
  if(!percentage)return {seq:[norm(color)],duration:0};
  for(let i=0;i<cycles;i++)seq.push(...Array(steps).fill(norm(color)),norm(defaultBGColor));
  if(enabled)for(let i=0;i<alternateCycles;i++)seq.push(...Array(alternateSteps).fill(norm(alternateColor)),norm(defaultBGColor));
  return {seq,duration:rate*(11-Math.ceil(percentage/10))/10};
}
function blink(zone,percentage,color,defaultBGColor,alternateColor=null,steps=1,alternateSteps=0,cycles=1,alternateCycles=0,rate=2500){
  const {svg,name}=zone;
  if(!svg?.style||!['outer-outline','jack-outline','port-bg','jack-bg','alternate-status','link-status','trunk-status','pill-bg','pill-text'].includes(name))throw Error('Invalid zone');
  const {seq,duration}=blinkSequence(percentage,color,defaultBGColor,alternateColor,steps,alternateSteps,cycles,alternateCycles,rate);
  let map=animations.get(svg);if(!map){map=new Map();animations.set(svg,map);}
  const signature=JSON.stringify([seq,duration]);const previous=map.get(name);if(previous?.signature===signature)return;
  clearTimeout(previous?.timer);
  const now=performance.now(),sameSequence=duration>0&&previous?.duration>0&&JSON.stringify(previous.seq)===JSON.stringify(seq);
  const index=sameSequence?previous.index:0;
  const progress=sameSequence?Math.min(1,Math.max(0,(now-previous.phaseStart)/previous.duration)):0;
  const entry={signature,seq,duration,index,phaseStart:now-progress*duration,visibleSince:sameSequence?previous.visibleSince:now,timer:null};map.set(name,entry);
  const apply=()=>{svg.style.setProperty('--ethernet-'+name,seq[entry.index]);};apply();
  if(duration>0&&new Set(seq).size>1){
    const schedule=()=>{const t=performance.now();entry.timer=setTimeout(tick,Math.max(0,entry.phaseStart+duration-t,entry.visibleSince+250-t));};
    const tick=()=>{if(map.get(name)!==entry)return;entry.index=(entry.index+1)%seq.length;entry.phaseStart=entry.visibleSince=performance.now();apply();schedule();};schedule();
  }
}
function stopAll(svg){for(const a of animations.get(svg)?.values()??[])clearTimeout(a.timer);animations.delete(svg);}
function vlanColor(h,pvid,prefix){const v=state(h,key(1,'color',prefix));const fallback=hex(v)?norm(v):'#CCCCCC';for(let i=2;i<=10;i++){const id=state(h,key(i,'id',prefix)),c=state(h,key(i,'color',prefix));if(/^[0-9]+$/.test(id)&&Number(id)===Number(pvid)&&hex(c))return norm(c);}return fallback;}
function hasPort(s,p){if(Array.isArray(s))return s.map(String).includes(String(p));return String(s??'').split(',').some(t=>{const m=t.trim().match(/^1\/0\/(\d+)(?:-(?:1\/0\/)?(\d+))?$/);return m&&p>=Number(m[1])&&p<=Number(m[2]??m[1]);});}
const standardKeys=['af','at','bt3','bt4'];
const canonical=v=>String(v??'').trim().toLowerCase();
function mappedValue(map,value){return Object.entries(map??{}).find(([k])=>canonical(k)===canonical(value))?.[1];}
function poeProfile(h,options,c){
  const config=options.poe_detection??(options.poe_standard_entity?{method:'standard_sensor',entity:options.poe_standard_entity,map:{'802.3af':'af','poe':'af','802.3at':'at','poe+':'at','802.3bt type 3':'bt3','poe++ 60 w':'bt3','802.3bt type 4':'bt4','poe++ 90 w':'bt4'}}:{method:'unknown'});
  let k,watts;
  if(['standard_sensor','class_sensor'].includes(config.method))k=mappedValue(config.map,state(h,config.entity));
  else if(config.method==='fixed')k=config.standard;
  else if(config.method==='capacity'){watts=config.entity?num(state(h,config.entity)):config.watts;return {color:hex(config.color)?norm(config.color):null,watts:Number.isFinite(watts)&&watts>0?watts:NaN};}
  return standardKeys.includes(k)?{color:c.poe[k],watts:c.watts[k]}:{color:null,watts:NaN};
}
function portModel(h,p,c,options={}){
  const sfp=options.medium==='sfp',registry=options.registry_mode||Boolean(options.switch_id)||!options.helper_prefix;const get=s=>{const field=s==='optical_status'&&registry?'optical_module_status':s;const value=state(h,entityFor(options,field));return options.definition_record?mappedValue(options.status_maps?.[field],value)??value:value;};const statusFor=s=>canonical(options.definition_record?get(s):mappedValue(options.status_maps?.[s],get(s))??get(s));const faults=[];const notices=[];const addFault=(label,value)=>faults.push(`${label}: ${value}`);const d={...c.defaults,...options.default_colors};
  const a=statusFor('admin_status'),l=statusFor('status'),f=statusFor('flow_control');
  const fault=v=>/^(fault|error|hardware fault)$/.test(v);
  if(fault(a))addFault('Administrative status',get('admin_status'));if(fault(l))addFault('Link status',get('status'));
  const flow=c.flow[f]??c.flow.unknown;
  const colors={...d,'jack-outline':fault(a)?c.admin.fault:c.admin[a]??c.admin.unknown,'jack-bg':options.jack_mode==='flow'?flow:d['jack-bg'],'port-bg':registry?registryVlanColor(options.registry_switch,get('pvid')):vlanColor(h,get('pvid'),options.helper_prefix)};
  const topology=h?.states?.[options.topology_entity]?.attributes??{};
  const taggedValue=get('tagged_vlans');const tagged=registry?(Array.isArray(taggedValue)?taggedValue.length>0:/\b\d+\b/.test(String(taggedValue))):topology.ok===true&&Array.isArray(topology.vlans)&&topology.vlans.some(v=>hasPort(v.tagged,p));colors['trunk-status']=tagged?c.tagged:colors['port-bg'];
  const membership=String(get('lag_membership')).match(/^(?:LAG\s*)?(\d{1,2})$/i);const lag=registry?(membership&&Number(membership[1])>0?{id:Number(membership[1]),type:canonical(get('lag_type'))==='static'?'Static':['dynamic','lacp'].includes(canonical(get('lag_type')))?'Dynamic':null}:null):topology.ok===true&&Array.isArray(topology.lags)?topology.lags.find(g=>hasPort(g.members,p)||String(g.reported_members??'').split(',').map(Number).includes(p)):null;
  const pill=lag&&['Static','LACP','Dynamic'].includes(lag.type)&&/^\d{1,2}$/.test(String(lag.id))?[lag.type!=='Static'?'C':'G',lag.type!=='Static'?'P':'',String(lag.id)]:['','',''];
  if(!pill.some(Boolean)){colors['pill-bg']=colors['jack-bg'];colors['pill-text']=colors['jack-bg'];}
  const animations={};const linkBG=d['link-status'],altBG=d['alternate-status'];
  const speedRaw=num(get('speed')),speedUnit=bindingState(h,entityFor(options,'speed')).unit??String(get('speed')).match(/(?:[kMGT]?bps)$/i)?.[0];const speed=speedRaw*({bps:1e-6,kbps:1e-3,mbps:1,gbps:1000,tbps:1e6}[String(speedUnit).toLowerCase()]??1);const speedColor=c.speed[String(speed)];
  colors['link-status']=fault(l)?'#FF0000':l==='connected'&&speedColor?speedColor:linkBG;
  if(l==='connected'&&speedColor){const u=[num(get('rx_utilization_calculated')),num(get('tx_utilization_calculated'))];if(u.every(Number.isFinite))animations['link-status']=[clamp(Math.max(...u)),speedColor,linkBG];}
  if(options.alternate_mode==='flow'){colors['alternate-status']=flow;}
  else if(options.alternate_mode==='poe'){
    const control=statusFor('poe_enabled'),status=statusFor('poe_status');const power=num(get('poe_power'));
    const errors=['overload','short','short circuit','nonstandard pd','high voltage','low voltage','hardware fault','overtemperature','budget denied','fault','error'];
    let col=c.poe.unknown;
    if(errors.includes(status)){col=c.poe.fault;addFault('PoE',get('poe_status'));}
    else if(unknown(control)||unknown(status))col=c.poe.unknown;
    else if(control==='disabled')col=c.poe.disabled;
    else if(['off','turning on'].includes(status))col=c.poe.idle;
    else if(status==='on'){
      const profile=poeProfile(h,options,c);
      if(profile.color){col=profile.color;if(Number.isFinite(power)&&Number.isFinite(profile.watts)&&profile.watts>0)animations['alternate-status']=[clamp(power/profile.watts*100),col,altBG];}
      else {col=c.poe.fault;notices.push('PoE standard unknown (not a reported fault)');}
    }
    colors['alternate-status']=col;
  }
  if(options.alternate_mode==='optical'){const o=statusFor('optical_status');if(['warning','critical','fault','error'].includes(o))addFault('Optical',get('optical_status'));colors['alternate-status']=({'normal':'#00FF66','no optical signal':'#CCCC99','warning':'#FF0000','critical':'#FF0000','fault':'#FF0000','error':'#FF0000'})[o]??altBG;}
  const applyFaultRules=()=>{for(const rule of options.fault_rules??[]){const value=state(h,rule.entity);if(Array.isArray(rule.values)&&rule.values.some(v=>canonical(v)===canonical(value))){addFault(rule.name??rule.entity,value);if(rule.zone&&Object.hasOwn(colors,rule.zone)){colors[rule.zone]='#FF0000';delete animations[rule.zone];}}}};
  if(!options.definition_record)applyFaultRules();
  if(registry||jetstreamBackend(options)){
    // Sensor provider owns health, class, and reference calculations; old cached data
    // is retained but cannot make a disabled/disconnected port blink.
    const statusPalette=c.health??{unknown:'#999999',disabled:'#666666',idle:'#CCCC99',healthy:'#00FF66',warning:'#FFCC00',fault:'#FF0000'};
    colors['outer-outline']=statusPalette[canonical(get('health'))]??statusPalette.unknown;
    const structured=registry?{faults:get('faults')}:h?.states?.[`sensor.${options.backend_prefix??'jetstream'}_port_${p}`]?.attributes;
    if(Array.isArray(structured?.faults)){faults.splice(0,faults.length,...structured.faults);notices.splice(0,notices.length);}
    if(a==='disabled'){colors['jack-outline']=statusPalette.disabled;colors['link-status']=statusPalette.disabled;colors['alternate-status']=statusPalette.disabled;delete animations['link-status'];delete animations['alternate-status'];}
    else if(a!=='enabled'||l!=='connected'){
      colors['link-status']=a==='enabled'&&['disconnected','not present','lower layer down','dormant'].includes(l)?statusPalette.idle:statusPalette.unknown;
      colors['alternate-status']=options.alternate_mode==='poe'&&statusFor('poe_enabled')==='disabled'?statusPalette.disabled:colors['link-status'];
      delete animations['link-status'];delete animations['alternate-status'];
    }else if(options.alternate_mode==='poe'){
      const status=statusFor('poe_status'),control=statusFor('poe_enabled');
      delete animations['alternate-status'];
      if(['overload','short','short circuit','nonstandard pd','high voltage','low voltage','hardware fault','overtemperature','budget denied','fault','error'].includes(status))colors['alternate-status']=statusPalette.fault;
      else if(control==='disabled')colors['alternate-status']=statusPalette.disabled;
      else if(status==='off'||status==='turning on')colors['alternate-status']=statusPalette.idle;
      else if(status==='on'){
        const classes=c.poe_classes??{'0':'#FFFF99','1':'#CCFFCC','2':'#FFFF00','3':'#CCFF33','4':'#FFCC00','5':'#FF9900','6':'#FF6600','7':'#FF0000','8':'#CC0033'};
        const color=classes[String(get('poe_class'))]??statusPalette.unknown,rawPercent=num(get('poe_blink_percentage'));
        const standard=canonical(get('poe_standard')),standardWatts=({'802.3af':15.4,'af':15.4,'802.3at':30,'at':30,'802.3bt type 3':60,'bt3':60,'802.3bt type 4':90,'bt4':90})[standard];
        const explicitCapacity=num(get('poe_capacity')),limit=num(get('poe_limit')),power=num(get('poe_power'));const capacity=explicitCapacity>0?explicitCapacity:standardWatts;const ref=capacity>0&&limit>0?Math.min(capacity,limit):capacity;const percent=Number.isFinite(rawPercent)?rawPercent:ref>0&&Number.isFinite(power)?power/ref*100:NaN;
        colors['alternate-status']=color;
        if(color!==statusPalette.unknown&&Number.isFinite(percent))animations['alternate-status']=[clamp(percent),color,altBG];
      }else colors['alternate-status']=statusPalette.unknown;
    }else if(options.alternate_mode==='optical'){
      const optical=canonical(get('optical_status')).replace(/[^a-z0-9]/g,''),tx=canonical(get('optical_tx_fault')).replace(/[^a-z0-9]/g,''),los=canonical(get('optical_loss_signal')).replace(/[^a-z0-9]/g,'');
      const alarms=['temperature','voltage','bias_current','rx_power','tx_power'].map(k=>canonical(get(`optical_${k}_alarm`)));
      colors['alternate-status']=alarms.some(v=>v.endsWith('alarm'))||['yes','true','fault','txfault','1','asserted'].includes(tx)||['notready','datanotready','fault','error'].includes(optical)?statusPalette.fault:alarms.some(v=>v.endsWith('warning'))?statusPalette.warning:['yes','true','loss','los','1','asserted','lossofsignal'].includes(los)?statusPalette.idle:['ready','dataready','normal'].includes(optical)?statusPalette.healthy:statusPalette.unknown;
    }
  }
  if(options.definition_record)applyFaultRules();
  if(options.blink_enabled===false)for(const k of Object.keys(animations))delete animations[k];
  else for(const [k,args] of Object.entries(animations)){const t=options.blink_timing?.[k]??{};animations[k]=[...args,t.alternate_color??null,t.steps??1,t.alternate_steps??0,t.cycles??1,t.alternate_cycles??0,t.rate??2500];}
  if(!options.definition_generic&&(options.zone_overrides||options.pill_labels))overrideZones(h,options,colors,animations,pill);
  if(options.definition_record&&!tagged&&!options.zone_overrides?.['trunk-status']){
    colors['trunk-status']=colors['port-bg'];
    if(animations['port-bg'])animations['trunk-status']=[...animations['port-bg']];else delete animations['trunk-status'];
  }
  return {colors,animations,pill,faults:[...new Set(faults)],notices,alias:unknown(get('alias'))?'':get('alias')};
}


// A definition supplies behavior only. The caller (cluster) owns placement and interaction.
const definitionGroups = {"General":[{"key":"alias","name":"Description/Alias"},{"key":"admin_status","name":"Administrative Status"},{"key":"health","name":"Overall Health"},{"key":"status","name":"Connection Status"},{"key":"speed","name":"Negotiated Speed","format":"speed"},{"key":"configured_speed","name":"Configured Speed","format":"speed"},{"key":"duplex","name":"Configured Duplex"},{"key":"cable_status","name":"Cable Status"},{"key":"faults","name":"Faults"}],"VLANs":[{"key":"pvid","name":"Default VLAN"},{"key":"tagged_vlans","name":"Tagged VLANs"},{"key":"untagged_vlans","name":"Untagged VLANs"},{"key":"acceptable_frames","name":"Acceptable Frames"},{"key":"ingress_filtering","name":"Ingress Filtering"},{"key":"vlan_priority","name":"VLAN Priority"},{"key":"private_vlan_role","name":"Private VLAN Role"},{"key":"primary_vlan","name":"Primary VLAN"},{"key":"secondary_vlans","name":"Secondary VLANs"}],"PoE":[{"key":"poe_enabled","name":"PoE Enabled"},{"key":"poe_class","name":"PoE Class"},{"key":"poe_status","name":"PoE Power Status"},{"key":"poe_limit","name":"PoE Limit","format":"number"},{"key":"poe_priority","name":"PoE Priority"},{"key":"poe_power","name":"PoE Power","format":"number"},{"key":"poe_current","name":"PoE Current","format":"number"},{"key":"poe_voltage","name":"PoE Voltage","format":"number"},{"key":"poe_faults","name":"PoE Faults"},{"key":"poe_blink_percentage","name":"PoE Blink Percentage","format":"number"},{"key":"poe_capacity","name":"PoE Capacity","format":"number"},{"key":"poe_standard","name":"PoE Standard"}],"Traffic":[{"key":"rx_speed","name":"RX Speed","format":"speed"},{"key":"tx_speed","name":"TX Speed","format":"speed"},{"key":"rx_utilization_calculated","name":"RX Utilization","format":"number"},{"key":"tx_utilization_calculated","name":"TX Utilization","format":"number"}],"Statistics":[{"key":"rx_bytes","name":"RX Total Data","format":"data"},{"key":"tx_bytes","name":"TX Total Data","format":"data"},{"key":"rx_total_packets","name":"RX Total Packets","format":"number","scale":"packets"},{"key":"tx_total_packets","name":"TX Total Packets","format":"number","scale":"packets"},{"key":"rx_errors","name":"RX Errors","format":"number"},{"key":"tx_errors","name":"TX Errors","format":"number"},{"key":"rx_discards","name":"RX Discards","format":"number"},{"key":"tx_discards","name":"TX Discards","format":"number"}],"Advanced":[{"key":"mac_address","name":"MAC Address"},{"key":"mtu","name":"MTU","format":"number"},{"key":"flow_control","name":"Flow Control"},{"key":"last_connection_change","name":"Last Connection Change","format":"number"},{"key":"port_isolation","name":"Port Isolation"},{"key":"eee","name":"Energy Efficiency (EEE)"},{"key":"igmp_snooping","name":"IGMP Snooping"},{"key":"mld_snooping","name":"MLD Snooping"},{"key":"loopback_state","name":"Loopback Detection"},{"key":"dldp_protocol","name":"DLDP Status"},{"key":"stp_state","name":"STP State"},{"key":"stp_role","name":"STP Role"},{"key":"lag_membership","name":"LAG"},{"key":"lag_type","name":"LAG Type"},{"key":"lacp_priority","name":"LACP Priority","format":"number"},{"key":"cable_status","name":"Cable Status"},{"key":"cable_distance","name":"Cable Distance"},{"key":"lacp_status","name":"LACP Status"},{"key":"cable_a_distance","name":"Cable A Distance","format":"number"},{"key":"cable_a_status","name":"Cable A Status"},{"key":"cable_b_distance","name":"Cable B Distance","format":"number"},{"key":"cable_b_status","name":"Cable B Status"},{"key":"cable_c_distance","name":"Cable C Distance","format":"number"},{"key":"cable_c_status","name":"Cable C Status"},{"key":"cable_d_distance","name":"Cable D Distance","format":"number"},{"key":"cable_d_status","name":"Cable D Status"}]};
const definitionOptical = [{"name":"Readings","sensors":[{"key":"optical_module_status","name":"Module Status"},{"key":"optical_loss_signal","name":"Loss of Signal"},{"key":"optical_tx_fault","name":"Transmitter Fault"},{"key":"optical_temperature","name":"Temperature","format":"number"},{"key":"optical_voltage","name":"Voltage","format":"number"},{"key":"optical_bias_current","name":"Bias Current","format":"number"},{"key":"optical_rx_power","name":"RX Optical Power","format":"number"},{"key":"optical_tx_power","name":"TX Optical Power","format":"number"}]},{"name":"Thresholds","sensors":[{"key":"optical_temperature_low_alarm","name":"Temperature — Low Alarm","format":"number"},{"key":"optical_temperature_low_warning","name":"Temperature — Low Warning","format":"number"},{"key":"optical_temperature_high_warning","name":"Temperature — High Warning","format":"number"},{"key":"optical_temperature_high_alarm","name":"Temperature — High Alarm","format":"number"},{"key":"optical_voltage_low_alarm","name":"Voltage — Low Alarm","format":"number"},{"key":"optical_voltage_low_warning","name":"Voltage — Low Warning","format":"number"},{"key":"optical_voltage_high_warning","name":"Voltage — High Warning","format":"number"},{"key":"optical_voltage_high_alarm","name":"Voltage — High Alarm","format":"number"},{"key":"optical_bias_current_low_alarm","name":"Bias Current — Low Alarm","format":"number"},{"key":"optical_bias_current_low_warning","name":"Bias Current — Low Warning","format":"number"},{"key":"optical_bias_current_high_warning","name":"Bias Current — High Warning","format":"number"},{"key":"optical_bias_current_high_alarm","name":"Bias Current — High Alarm","format":"number"},{"key":"optical_rx_power_low_alarm","name":"RX Optical Power — Low Alarm","format":"number"},{"key":"optical_rx_power_low_warning","name":"RX Optical Power — Low Warning","format":"number"},{"key":"optical_rx_power_high_warning","name":"RX Optical Power — High Warning","format":"number"},{"key":"optical_rx_power_high_alarm","name":"RX Optical Power — High Alarm","format":"number"},{"key":"optical_tx_power_low_alarm","name":"TX Optical Power — Low Alarm","format":"number"},{"key":"optical_tx_power_low_warning","name":"TX Optical Power — Low Warning","format":"number"},{"key":"optical_tx_power_high_warning","name":"TX Optical Power — High Warning","format":"number"},{"key":"optical_tx_power_high_alarm","name":"TX Optical Power — High Alarm","format":"number"}]},{"name":"Alarms","sensors":[{"key":"optical_temperature_alarm","name":"Temperature"},{"key":"optical_voltage_alarm","name":"Voltage"},{"key":"optical_bias_current_alarm","name":"Bias Current"},{"key":"optical_rx_power_alarm","name":"RX Optical Power"},{"key":"optical_tx_power_alarm","name":"TX Optical Power"}]}];
const definitionZones = ["outer-outline","jack-outline","port-bg","jack-bg","alternate-status","link-status","trunk-status","pill-bg","pill-text"];
const validDefinitionId=(id,type)=>typeof id==='string'&&['rj45','sfp'].includes(type)&&new RegExp(`^epc_${type}_(?:0|[1-9][0-9]*)$`).test(id);
function definitionPopup(definition,placement={}){
  const bindings=definition.entities??{},seen=new Set();
  const row=(d,b)=>{const [entity,attribute]=b.split(':',2);return {...d,field:d.key,explicit:true,entity,...(attribute!==undefined?{attribute}:{})};};
  const rows=defs=>defs.flatMap(d=>{if(seen.has(d.key)||!bindings[d.key])return [];seen.add(d.key);return [row(d,bindings[d.key])];});
  const groups=[];
  for(const [name,defs] of Object.entries(definitionGroups)){
    const sensors=rows(defs);if(sensors.length)groups.push({name,sensors});
  }
  const optical=definitionOptical.map(g=>({name:g.name,sensors:rows(g.sensors)})).filter(g=>g.sensors.length);
  if(optical.length)groups.push(optical.length===1?{name:'Optical',sensors:optical[0].sensors}:{name:'Optical',sensors:[],groups:optical});
  return groups.length?{registry_mode:true,tabs:true,groups,...(placement.title!==undefined?{title:placement.title}:{})}:null;
}
function definitionOptions(definition,placement={}){
  if(!validDefinitionId(definition?.port_id,definition?.port_type))throw Error('Invalid Ethernet Port Definition');
  const generic=definition.port_id.endsWith('_0');
  const {port,orientation='above',language='en',registry_switch,backend,backend_prefix,backend_port}=placement;
  if(!Number.isInteger(port)||port<1||!['above','below'].includes(orientation))throw Error('Invalid cluster placement');
  // No user-supplied HTML, position, interaction or registry identity is taken from the record.
  return {port,orientation,language,medium:definition.port_type==='sfp'?'sfp':'copper',registry_mode:true,registry_managed:true,
    registry_switch,entities:generic?{}:(definition.entities??{}),jack_mode:definition.jack_mode??'default',
    alternate_mode:definition.alternate_mode??(definition.port_type==='sfp'?'optical':'poe'),
    default_colors:definition.default_colors??{},blink_enabled:definition.blink_enabled??true,blink_timing:definition.blink_timing??{},
    status_maps:definition.status_maps??{},fault_rules:definition.fault_rules??[],zone_overrides:definition.zone_overrides??{},
    pill_labels:definition.pill_labels??{},definition_record:true,definition_generic:generic,...(backend===true&&Number.isInteger(backend_port)&&backend_port>0&&!generic?{backend:true,backend_prefix,backend_port}:{}),
    ...(placement.popup===true&&!generic?{popup:definitionPopup(definition,placement)}:{})};
}
function definitionModel(hass,definition,placement){const options=definitionOptions(definition,placement);return portModel(hass,options.port,cfg(hass,options),options);}
function overrideZones(h,options,colors,animations,pill){
  const hadPill=pill.some(Boolean);
  for(const [i,key,max] of [[0,'top',1],[1,'bottom',1],[2,'number',2]]){
    const r=options.pill_labels?.[key];if(!r)continue;
    const value=r.entity?state(h,r.entity):undefined;
    pill[i]=Array.from(value!==undefined&&!unknown(value)?String(value):r.text??'').slice(0,max).join('');
  }
  if(!hadPill&&pill.some(Boolean)){colors['pill-bg']=options.default_colors?.['pill-bg']??DEFAULT_PALETTE.defaults['pill-bg'];colors['pill-text']=options.default_colors?.['pill-text']??DEFAULT_PALETTE.defaults['pill-text'];}
  for(const name of definitionZones){
    const r=options.zone_overrides?.[name];if(!r)continue;
    const readColor=(key,entityKey,fallback)=>{const v=r[entityKey]?state(h,r[entityKey]):undefined;return hex(v)?norm(v):hex(r[key])?norm(r[key]):fallback;};
    const old=animations[name],base=colors[name];const color=readColor('color','color_entity',base);
    const fallbackBG=old?.[2]??options.default_colors?.[name]??DEFAULT_PALETTE.defaults[name]??base;
    const background=readColor('background','background_entity',hex(fallbackBG)?fallbackBG:'#666666');
    const alternate=readColor('alternate_color','alternate_color_entity',old?.[3]??null);
    const reading=r.percentage_entity?String(state(h,r.percentage_entity)).trim():'';
    const raw=/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:\s*%)?$/.test(reading)?parseFloat(reading):NaN;
    const pct=Number.isFinite(raw)?clamp(raw):r.percentage??old?.[0]??0;
    colors[name]=color;delete animations[name];
    if(options.blink_enabled!==false&&pct>0&&hex(color)&&hex(background))animations[name]=[pct,color,background,alternate,r.steps??old?.[4]??1,r.alternate_steps??old?.[5]??0,r.cycles??old?.[6]??1,r.alternate_cycles??old?.[7]??0,r.rate??old?.[8]??2500];
  }

}
// Read-only catalog access; the HA action enforces administrator permissions.
async function definitionCatalog(hass,type){
  if(!['rj45','sfp'].includes(type))throw Error('Invalid Ethernet port type');
  const reply=await hass.callWS({type:'call_service',domain:'rackcardstudio',service:'query',service_data:{category:'ethernet_ports',type},return_response:true});
  const result=reply?.response??reply;return result.components.ethernet_ports;
}
globalThis.RackCardStudioEthernetPorts=Object.freeze({catalog:definitionCatalog,options:definitionOptions,popup:definitionPopup,model:definitionModel});

class EthernetPortGraphic extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this.motion=window.matchMedia('(prefers-reduced-motion: reduce)');this.motionChanged=()=>this.update();}
  setConfig(c){this.stopRegistry?.();this.stopRegistry=null;this.registryConnection=null;if(!Number.isInteger(c.port)||c.port<1)throw Error('Positive port number required');checkPrefix(c);if(c.orientation&&!['above','below'].includes(c.orientation))throw Error('Invalid orientation');this.config={...c,medium:['sfp-port','sfp-port-graphic'].includes(this.localName)?'sfp':['rj45-port','rj45-port-graphic'].includes(this.localName)?'copper':c.medium??'copper'};if(this.isConnected){this.build();this.watchRegistry();if(jetstreamBackend(this.config))jetstreamAttach(this);else jetstreamDetach(this);}}
  set hass(h){this._hass=h;if(this.isConnected){this.watchRegistry();this.update();if(jetstreamBackend(this.config))jetstreamAttach(this);}this._popup?.update(h);}
  connectedCallback(){this.motion.addEventListener('change',this.motionChanged);if(this.config){this.build();this.watchRegistry();if(jetstreamBackend(this.config))jetstreamAttach(this);}}
  disconnectedCallback(){this.stopRegistry?.();this.stopRegistry=null;this.registryConnection=null;jetstreamDetach(this);this.motion.removeEventListener('change',this.motionChanged);if(this.svg)stopAll(this.svg);this._popup?.dialog.close();this._popup=null;}
  watchRegistry(){if(!this.config?.switch_id||this.config.registry_managed||!this._hass?.connection||this.registryConnection===this._hass.connection)return;this.stopRegistry?.();this.registryConnection=this._hass.connection;this.stopRegistry=registryClient(this._hass).watch(snapshot=>{if(snapshot)this.setRegistrySwitch(snapshot.registry.switches[this.config.switch_id]);});}
  setRegistrySwitch(sw){this.config.registry_switch=sw;this.update();}
  getCardSize(){return 1;}
  build(){
    this._popup?.dialog.close();this._popup=null;if(this.svg)stopAll(this.svg);
    const p=this.config.port,orientation=this.config.orientation??'above';
    this.shadowRoot.innerHTML=`<style>:host{display:block;width:64px;height:64px;min-width:64px;min-height:64px;box-sizing:border-box}button{background:transparent;border:0;padding:0;margin:0;width:64px;height:64px;box-sizing:border-box;color:var(--primary-text-color);font:inherit;display:block;cursor:pointer}svg{display:block;width:64px;height:64px}</style><button type="button" aria-label="Port ${p}">${SVG[`ethernet-${this.config.medium==='sfp'?'sfp':'port'}-${orientation}`]}</button>`;
    this.svg=this.shadowRoot.querySelector('svg');
    this.shadowRoot.querySelector('button').addEventListener('click',()=>{
      if(this.config.popup){
        if(this._popup?.dialog.open)return;
        const renderer=globalThis.EthernetPortPopup;
        if(!renderer?.open){console.error('Ethernet port popup module is not loaded');return;}
        this._popup=renderer.open(this.shadowRoot,this.config.popup,this._hass,this.config.popup.title??`Port ${String(p).padStart(2,'0')}`,h=>{const c=cfg(h,this.config);return c?portModel(h,p,c,this.config):null;},this.config);
        return;
      }
      const path=this.config.detail_path;if(path){history.pushState(null,'',path);window.dispatchEvent(new Event('location-changed'));}
    });this.update();
  }
  update(){if(!this.svg||!this._hass||!this.config)return;const c=cfg(this._hass,this.config);if(!c)return;const m=portModel(this._hass,this.config.port,c,this.config);['top','bottom','number'].forEach((k,i)=>{this.svg.querySelector('#ethernet-pill-'+k).textContent=m.pill[i];});for(const [name,color] of Object.entries(m.colors)){if(m.animations[name]&&!this.motion.matches)blink({svg:this.svg,name},...m.animations[name]);else if(hex(color))blink({svg:this.svg,name},0,color,color);else {const map=animations.get(this.svg);clearTimeout(map?.get(name)?.timer);map?.delete(name);this.svg.style.setProperty('--ethernet-'+name,color);}}}
}
class JetStreamPollingViewer extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this.busy=false;this.error='';}
  setConfig(c){this.config=c;this.render();if(this.isConnected)jetstreamAttach(this);}
  set hass(h){this._hass=h;if(this.isConnected)jetstreamAttach(this);this.update();}
  connectedCallback(){jetstreamAttach(this);this.render();}
  disconnectedCallback(){jetstreamDetach(this);}
  getCardSize(){return 2;}
  render(){
    const es=this.config?.language==='es';
    this.shadowRoot.innerHTML=`<style>:host{display:block}ha-card{padding:12px;font-size:12px;line-height:1.35}button{font:inherit;font-weight:600;padding:7px 10px;margin-top:8px;color:var(--primary-text-color);background:transparent;border:1px solid var(--divider-color,#888);border-radius:6px;cursor:pointer}button:disabled{opacity:.5;cursor:default}.status{margin-top:5px;color:var(--secondary-text-color);font-size:11px}</style><ha-card><div class="notice"></div><button type="button"></button><div class="status" role="status"></div></ha-card>`;
    this.shadowRoot.querySelector('.notice').textContent=tr('Changes Made to the Switch Configuration Will Only Be Reflected After a Manual Refresh. Operational Information Is Updated Automatically While This Dashboard Is Being Viewed.',this.config?.language);
    this.shadowRoot.querySelector('button').addEventListener('click',()=>this.refresh());this.update();
  }
  update(){
    const b=this.shadowRoot.querySelector('button');if(!b)return;
    const es=this.config?.language==='es',st=this._hass?.states?.[`sensor.${this.config?.backend_prefix??'jetstream'}_backend_status`];
    const groups=st?.attributes?.active_groups??[],running=groups.includes('configuration')||groups.includes('initialization');
    b.textContent=tr(running?'Refreshing Configuration':'Refresh Configuration',this.config?.language);b.disabled=this.busy||running||!this._hass;
    this.shadowRoot.querySelector('.status').textContent=this.error||(running?tr('Shared Refresh in Progress.',this.config?.language):tr(st?.state??'',this.config?.language));
  }
  async refresh(){
    if(this.busy)return;this.busy=true;this.error='';this.update();
    try{await jetstreamService(this._hass,'refresh',{group:'all'});}catch(err){this.error=tr('Unable to Request Configuration Refresh.',this.config?.language);}finally{this.busy=false;this.update();}
  }
}
if(!customElements.get('jetstream-polling-viewer'))customElements.define('jetstream-polling-viewer',JetStreamPollingViewer);

if(!customElements.get('ethernet-port'))customElements.define('ethernet-port',EthernetPortGraphic);
if(!customElements.get('rj45-port'))customElements.define('rj45-port',class extends EthernetPortGraphic{});
if(!customElements.get('sfp-port'))customElements.define('sfp-port',class extends EthernetPortGraphic{});
// Dedicated SVG-only tags avoid collisions with legacy label-rendering elements.
for(const tag of ['ethernet-port-graphic','rj45-port-graphic','sfp-port-graphic']){if(!customElements.get(tag))customElements.define(tag,class extends EthernetPortGraphic{});}

globalThis.EthernetPortGraphics=Object.freeze({isBackend:jetstreamBackend,lease:jetstreamLease,service:jetstreamService,attach:jetstreamAttach,detach:jetstreamDetach});
export {blink,blinkSequence,portModel,vlanColor,poeProfile};

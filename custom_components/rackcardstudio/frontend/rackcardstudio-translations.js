// RackCardStudio shared localization v0.10.0. Catalogs are independent UTF-8 JSON files.
const catalogs=new Map(), pending=new Map();
const catalogRoot=new URL('./translations/',import.meta.url);
function normalize(value){
 if(typeof value!=='string'||!value.trim()||value.trim().toLowerCase()==='auto')return null;
 try{return Intl.getCanonicalLocales(value.trim())[0]?.toLowerCase()??null;}catch{return null;}
}
function chain(tag){const out=[];let current=normalize(tag);while(current){out.push(current);const end=current.lastIndexOf('-');if(end<0)break;current=current.slice(0,end);if(current.split('-').at(-1).length===1)current=current.slice(0,current.lastIndexOf('-'));}return out;}
const missing=new Set(),retryAfter=new Map();
async function load(tag){
 if(catalogs.has(tag))return catalogs.get(tag);
 if(missing.has(tag)||Date.now()<(retryAfter.get(tag)??0))return null;
 if(!pending.has(tag))pending.set(tag,(async()=>{try{
  const response=await fetch(new URL(`${tag}.json`,catalogRoot),{credentials:'same-origin'});
  if(response.status===404){missing.add(tag);retryAfter.delete(tag);return null;}
  if(!response.ok)throw Error('Catalog request failed');
  const data=await response.json();
  if(!data||typeof data!=='object'||Array.isArray(data)||Object.values(data).some(v=>typeof v!=='string'))throw Error('Invalid catalog');
  catalogs.set(tag,Object.freeze(data));retryAfter.delete(tag);return data;
 }catch{retryAfter.set(tag,Date.now()+5000);return null;}})());
 const request=pending.get(tag);try{return await request;}finally{if(pending.get(tag)===request)pending.delete(tag);}
}
function candidates(hass,config={},inherited){
 const id=hass?.user?.id, helper=typeof id==='string'&&/^[a-z0-9_]+$/i.test(id)?hass?.states?.[`input_select.rackcardstudio_language_${id.toLowerCase()}`]?.state:null;
 return [...new Set([helper,inherited,config.language,hass?.locale?.language??hass?.language,'en'].map(normalize).filter(Boolean))];
}
async function resolve(hass,config={},inherited){
 const choices=candidates(hass,config,inherited);await load('en');
 for(const tag of choices){const variants=chain(tag);const results=await Promise.all(variants.map(load));if(results.some(Boolean)||tag==='en')return tag;}
 return 'en';
}
function watch(card,hass,onChange){
 const choices=candidates(hass,card.config,card.inheritedLanguage),key=JSON.stringify(choices);
 const retry=choices.flatMap(chain).some(tag=>retryAfter.has(tag)&&Date.now()>=retryAfter.get(tag));
 if(card.localeRequest===key&&!retry)return;card.localeRequest=key;
 if(card.localePending===key)return;card.localePending=key;
 resolve(hass,card.config,card.inheritedLanguage).then(language=>{
  if(card.localePending===key)card.localePending=null;
  if(card.localeRequest!==key)return;const previous=card.localeLanguage;card.localeLanguage=language;
  if(previous!==language||retry)onChange(language);
 });
}
function validate(value){return value===undefined||typeof value==='string'&&value.trim().toLowerCase()==='auto'||normalize(value)!==null;}
const aliases={'adver':'Advertisement','openshort':'Open/Short','shortopen':'Open/Short','shortcircuit':'Short','datanotready':'Data Not Ready','dataready':'Data Ready','notready':'Not Ready','los':'Loss of Signal','txfault':'Transmitter Fault','loop':'Loop Detected','loopdetected':'Loop Detected','loopbackdetected':'Loop Detected','n/a':'N/A'};
function translate(text,language='en',args={}){
 if(typeof text!=='string')return text;
 const en=catalogs.get('en')??{};const alias=Object.hasOwn(aliases,text.toLowerCase())?aliases[text.toLowerCase()]:undefined;
 const key=Object.hasOwn(en,text)?text:Object.keys(en).find(k=>k.toLowerCase()===text.toLowerCase())??alias??text;
 let value;for(const tag of [...chain(language),'en']){const data=catalogs.get(tag);if(data&&Object.hasOwn(data,key)&&data[key]){value=data[key];break;}}
 return (value??key).replace(/\{([a-z_][a-z_0-9]*)\}/gi,(match,name)=>Object.hasOwn(args,name)?String(args[name]):match);
}
function fault(text,language='en',labels={}){
 const s=String(text);let m=s.match(/^Cable pair ([ABCD]): (.*)$/i);
 if(m)return `${translate('Cable Pair',language)} ${labels[m[1].toLowerCase()]??m[1]}: ${translate(m[2],language)}`;
 m=s.match(/^(RX ERRORS|TX ERRORS|RX DISCARDS|TX DISCARDS): ([0-9,]+) new$/i);
 if(m)return `${translate(m[1],language)}: ${m[2]} ${translate('New',language)}`;
 m=s.match(/^([^:]+): (.*)$/);if(m)return `${translate(m[1],language)}: ${translate(m[2],language)}`;
 return translate(s,language);
}
function userError(error,language,fallback='Unable to load component.'){
 const message=error?.message??String(error);const en=catalogs.get('en')??{};
 if(Object.hasOwn(en,message))return translate(message,language);
 for(const key of Object.keys(en).filter(k=>k.includes('{id}'))){const [before,after]=key.split('{id}');if(message.startsWith(before)&&message.endsWith(after))return translate(key,language,{id:message.slice(before.length,after? -after.length:undefined)});}
 console.warn('RackCardStudio:',message);return translate(fallback,language);
}
const nativeCache=new WeakMap();
async function nativeResources(hass,tag){
 if(!hass?.connection||typeof hass.callWS!=='function')return {};
 let cache=nativeCache.get(hass.connection);if(!cache){cache=new Map();nativeCache.set(hass.connection,cache);}
 if(!cache.has(tag))cache.set(tag,Promise.resolve().then(()=>hass.callWS({type:'frontend/get_translations',language:Intl.getCanonicalLocales(tag)[0],category:'exceptions',integration:['rackcardstudio']})).then(r=>r?.resources??{}).catch(()=>{cache.delete(tag);return {};}));
 return cache.get(tag);
}
async function describeError(error,language,hass,fallback='Unable to load component.'){
 if(error?.translation_domain==='rackcardstudio'&&typeof error.translation_key==='string'){
  const key=`component.rackcardstudio.exceptions.${error.translation_key}.message`,tags=[...new Set([...chain(language),'en'])];
  const data=await Promise.all(tags.map(tag=>nativeResources(hass,tag))),english=data.at(-1)?.[key];
  const text=data.find(x=>x[key]&&x[key]!==english)?.[key]??english;
  if(text)return text.replace(/\{([a-z_][a-z_0-9]*)\}/gi,(m,k)=>Object.hasOwn(error.translation_placeholders??{},k)?String(error.translation_placeholders[k]):m);
 }
 return userError(error,language,fallback);
}
function showError(node,error,language,hass,fallback='Unable to load component.',prefix=''){
 const ticket=Symbol();node.rcsErrorTicket=ticket;node.textContent=prefix+userError(error,language,fallback);
 describeError(error,language,hass,fallback).then(text=>{if(node.rcsErrorTicket===ticket)node.textContent=prefix+text;});
}
const api=Object.freeze({translate,fault,resolve,watch,validate,userError,describeError,showError});
globalThis.RackCardStudioTranslations=api;
export {translate,fault,resolve,watch,validate,userError,normalize,chain,describeError,showError};

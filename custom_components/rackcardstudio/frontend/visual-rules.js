// Source-independent graphical interpretation. Never polls or validates a device.
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o??{},k);
export function readEntity(hass,reference,{preferValue=false,unit}={}){
 if(typeof reference!=='string'||!reference)return {value:undefined,unit,configured:false};
 const i=reference.indexOf(':'),id=i<0?reference:reference.slice(0,i),attribute=i<0?null:reference.slice(i+1);
 const s=own(hass?.states,id)?hass.states[id]:null;
 if(!s)return {value:undefined,unit,configured:true};
 const a=s.attributes;
 const value=attribute!==null?(own(a,attribute)?a[attribute]:undefined):preferValue&&own(a,'value')&&a.value!=null?a.value:s.state;
 return {value,unit:unit??(attribute===null?a?.unit_of_measurement:undefined),configured:true};
}
export function numeric(value){
 if(typeof value==='number')return Number.isFinite(value)?value:NaN;
 if(typeof value!=='string'||!/^\s*[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\s*$/.test(value))return NaN;
 const n=Number(value);return Number.isFinite(n)?n:NaN;
}
const missing=v=>v==null;
export function matchesCondition(hass,condition){
 // A removed/denied/unbound entity never matches, including negative conditions.
 if(!condition.entity)return false;
 const v=readEntity(hass,condition.entity).value;
 if(missing(v))return false;
 const {operator,value,threshold,upper}=condition;
 if(operator==='eq'||operator==='ne'){
  if(typeof v==='object')return false;
  const equal=String(v).trim().toLowerCase()===value.trim().toLowerCase();return operator==='eq'?equal:!equal;
 }
 const n=numeric(v);if(!Number.isFinite(n))return false;
 switch(operator){case 'number':return true;case 'lt':return n<threshold;case 'lte':return n<=threshold;case 'gt':return n>threshold;case 'gte':return n>=threshold;case 'between':return n>=threshold&&n<=upper;default:return false;}
}
export function selectVisualRule(hass,rules){return (rules??[]).find(rule=>rule.conditions?.length&&rule.conditions.every(c=>matchesCondition(hass,c)));}
export function visualPercentage(hass,rule,fallback=0){
 const readings=(rule?.percentage_sources??[]).map(s=>{const v=readEntity(hass,s.entity).value;return numeric(typeof v==='string'?v.replace(/\s*%\s*$/,''):v);}).filter(Number.isFinite);
 const n=readings.length?Math.max(...readings):rule?.percentage??fallback;
 return Math.max(0,Math.min(100,n));
}

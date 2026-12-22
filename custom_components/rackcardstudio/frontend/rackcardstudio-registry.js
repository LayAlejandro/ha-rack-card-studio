// Shared RackCardStudio registry transport v0.10.0.
const clients=new WeakMap();
const requestToken=()=>Array.from(globalThis.crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
const response=reply=>reply?.response??reply;
class RegistryClient {
  constructor(hass){this.hass=hass;this.listeners=new Set();this.unsubscribe=null;this.starting=null;this.retry=null;this.retryDelay=1000;}
  async query(filters={}){
    const result=response(await this.hass.callWS({type:'call_service',domain:'rackcardstudio',service:'query',service_data:filters,return_response:true}));
    if(!result?.components||!Number.isInteger(result.revision))throw Error('Invalid registry response');
    return result;
  }
  async view(component_id){
    const result=await this.hass.callWS({type:'rackcardstudio/view',component_id});
    const key=({panel:'panel',cid:'cluster',unit:'unit',rack:'rack'})[component_id.split('_')[0]];
    if(!result?.[key]||result[key][key+'_id']!==component_id||!Number.isInteger(result.revision))throw Error('Invalid component view');
    return result;
  }
  async mutate(operation,items,expected_revision,request_id=requestToken()){
    const result=response(await this.hass.callWS({type:'call_service',domain:'rackcardstudio',service:operation,service_data:{request_id,items,...(expected_revision===undefined?{}:{expected_revision})},return_response:true}));
    if(!Array.isArray(result?.results)||!Number.isInteger(result.revision))throw Error('Invalid registry operation response');
    return result;
  }
  notify(){for(const listener of [...this.listeners])listener();}
  watch(listener){
    this.listeners.add(listener);this.start();
    return ()=>{this.listeners.delete(listener);if(!this.listeners.size){if(this.unsubscribe){this.unsubscribe();this.unsubscribe=null;}if(this.retry){clearTimeout(this.retry);this.retry=null;}this.retryDelay=1000;}};
  }
  start(){
    if(this.unsubscribe||this.starting||this.retry||!this.listeners.size)return;
    const connection=this.hass.connection;
    const subscribe=typeof connection?.subscribeMessage==='function'?()=>connection.subscribeMessage(()=>this.notify(),{type:'rackcardstudio/subscribe'}):typeof connection?.subscribeEvents==='function'?()=>connection.subscribeEvents(()=>this.notify(),'rackcardstudio_registry_changed'):null;
    if(!subscribe)return;
    this.starting=Promise.resolve().then(subscribe).then(unsubscribe=>{
      this.retryDelay=1000;if(this.listeners.size){this.unsubscribe=unsubscribe;this.notify();}else unsubscribe();
    }).catch(()=>{if(this.listeners.size){this.retry=setTimeout(()=>{this.retry=null;this.start();},this.retryDelay);this.retryDelay=Math.min(this.retryDelay*2,30000);}}).finally(()=>{this.starting=null;});
  }
}
function registryClient(hass){
  if(!hass?.connection||typeof hass.callWS!=='function')throw Error('Home Assistant connection required');
  let client=clients.get(hass.connection);if(!client){client=new RegistryClient(hass);clients.set(hass.connection,client);}else client.hass=hass;
  return client;
}
function contrastColor(value){
 if(!/^#[0-9a-f]{6}$/i.test(value))return '#FFFFFF';
 const [r,g,b]=value.slice(1).match(/../g).map(x=>{const n=parseInt(x,16)/255;return n<=0.04045?n/12.92:((n+0.055)/1.055)**2.4;});
 return (0.2126*r+0.7152*g+0.0722*b)>0.179?'#000000':'#FFFFFF';
}
export {registryClient,RegistryClient,requestToken,contrastColor};

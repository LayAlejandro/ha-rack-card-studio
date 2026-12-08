// Shared RackCardStudio registry transport v0.2.0.
const clients=new WeakMap();
const requestToken=()=>Array.from(globalThis.crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
const response=reply=>reply?.response??reply;
class RegistryClient {
  constructor(hass){this.hass=hass;this.listeners=new Set();this.unsubscribe=null;this.starting=null;}
  async query(filters={}){
    const result=response(await this.hass.callWS({type:'call_service',domain:'rackcardstudio',service:'query',service_data:filters,return_response:true}));
    if(!result?.components||!Number.isInteger(result.revision))throw Error('Invalid registry response');
    return result;
  }
  async view(component_id){
    const result=await this.hass.callWS({type:'rackcardstudio/view',component_id});
    const key=component_id.startsWith('panel_')?'panel':'cluster';
    if(!result?.[key]||!Number.isInteger(result.revision))throw Error('Invalid component view');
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
    return ()=>{this.listeners.delete(listener);if(!this.listeners.size&&this.unsubscribe){this.unsubscribe();this.unsubscribe=null;}};
  }
  start(){
    if(this.unsubscribe||this.starting)return;
    const connection=this.hass.connection;
    const subscribe=typeof connection?.subscribeMessage==='function'?()=>connection.subscribeMessage(()=>this.notify(),{type:'rackcardstudio/subscribe'}):typeof connection?.subscribeEvents==='function'?()=>connection.subscribeEvents(()=>this.notify(),'rackcardstudio_registry_changed'):null;
    if(!subscribe)return;
    this.starting=Promise.resolve().then(subscribe).then(unsubscribe=>{
      if(this.listeners.size){this.unsubscribe=unsubscribe;this.notify();}else unsubscribe();
    }).catch(()=>{}).finally(()=>{this.starting=null;});
  }
}
function registryClient(hass){
  if(!hass?.connection||typeof hass.callWS!=='function')throw Error('Home Assistant connection required');
  let client=clients.get(hass.connection);if(!client){client=new RegistryClient(hass);clients.set(hass.connection,client);}else client.hass=hass;
  return client;
}
export {registryClient,RegistryClient,requestToken};

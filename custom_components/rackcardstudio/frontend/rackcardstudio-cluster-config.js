import './rackcardstudio-translations.js';
// Shared Cluster Configuration v0.10.0; uses the established Ethernet popup.
import { requestToken } from './rackcardstudio-registry.js';
const make=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
const copy=value=>JSON.parse(JSON.stringify(value));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const hex=value=>/^#[0-9a-f]{6}$/i.test(value);
const connectors=['rj45','sfp','db9','usb-a','usb-c','usb-mini-b','usb-micro-b','db9-with-screws'];
const connectorLabels=['RJ45','SFP','DB9','USB-A','USB-C','USB Mini-B','USB Micro-B','DB9 with screws'];
const types=[['swi','Switch'],['pp','Patch Panel'],['con','Console']];
const orders=[['number','description','graphic'],['description','number','graphic'],['graphic','number','description'],['graphic','description','number']];
const clusterFields=['cluster_name','port_type','graphic_style','rows','columns','staggering','start_port','step','numbering','top_graphic','bottom_graphic','show_port_numbers','port_number_digits','show_description','top_row_order','bottom_row_order','show_border','background_color','border_color','border_width','border_radius','padding_inside','padding_outside','perimeter','unit_size','horizontal_padding_between_ports','vertical_padding_between_ports','empty_positions'];
const range=(n)=>Array.from({length:n},(_,i)=>[i+1,String(i+1)]);
const maximum=c=>c.cluster_type==='con'?2:c.cluster_type==='pp'?24:c.port_type==='sfp'?8:16;
const media=type=>type==='con'?connectors:type==='pp'?['rj45']:['rj45','sfp'];
const coord=(r,c)=>`R${String(r).padStart(2,'0')}C${String(c).padStart(2,'0')}`;
const grid=c=>Array.from({length:c.rows*c.columns},(_,i)=>coord(Math.floor(i/c.columns)+1,i%c.columns+1));
const occupied=(c,key)=>grid(c).includes(key)&&!(c.empty_positions??[]).includes(key)&&(c.staggering==='none'||(Number(key.slice(1,3))+Number(key.slice(4)))%2===(c.staggering==='staggered_use'?0:1));
const positions=c=>grid(c).filter(k=>c.cluster_type==='con'||occupied(c,k));
const typeChanges=(old,next)=>old.cluster_type!==next.cluster_type||old.port_type!==next.port_type||next.rows<old.rows||next.columns<old.columns||Object.keys(old.ports).some(k=>!occupied(next,k));
const nameOK=s=>{const v=s.normalize('NFC');return Array.from(v).length>=3&&Array.from(v).length<=32&&v.trim()===v&&/^[\p{L}0-9 _.,():#&-]+$/u.test(v);};
const descriptionOK=s=>Array.from(s).length<=512&&s.trim()===s&&!/[\p{C}\p{Z}]/u.test(s.replace(/[ \n]/g,''));
const normalizedText=s=>s.replace(/\r\n?/g,'\n');
const compatiblePorts=(c,definitions,position)=>definitions.filter(p=>p.port_type===c.port_type&&(p.port_id.endsWith('_0')||!Object.entries(c.ports).some(([k,v])=>k!==position&&v.port_id===p.port_id)));
const styleText=`.rcs-config{font-size:11px;line-height:1.15;width:340px;max-width:100%;box-sizing:border-box;display:flex;flex-direction:column;gap:3px}.rcs-table{display:grid;grid-template-columns:minmax(0,max-content) minmax(0,1fr);gap:3px 8px;align-items:center}.rcs-table label{min-width:0;overflow-wrap:anywhere}.rcs-config input,.rcs-config select,.rcs-config textarea{box-sizing:border-box;font:inherit;border:1px solid var(--divider-color,#888);border-radius:3px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#222);padding:1px 3px;margin:0;min-width:0}.rcs-config input:not([type=checkbox]):not([type=range]),.rcs-config select{width:100%;height:20px}.rcs-config textarea{display:block;width:100%;min-height:46px;resize:vertical;text-align:left;white-space:pre-wrap}.rcs-config input[type=range]{width:100%;min-width:24px;accent-color:var(--primary-color);padding:0;border:0}.rcs-config input[type=checkbox]{appearance:auto;accent-color:var(--primary-color)}.rcs-line{display:flex;align-items:center;gap:3px;min-width:0}.rcs-swatch{display:inline-block;width:18px;height:18px;flex:none;box-sizing:border-box;border:1px solid var(--divider-color,#888)}.rcs-config button{font:inherit;font-weight:600;display:block;min-width:0;min-height:0;max-width:none;max-height:none;width:100%;height:auto;box-sizing:border-box;padding:3px 0;margin:0;text-align:center;cursor:pointer;border:1px solid transparent;border-radius:3px;color:var(--text-primary-color,#fff);background:var(--primary-color,#03a9f4)}.rcs-config button:hover:not(:disabled),.rcs-config button:focus-visible:not(:disabled){background:var(--accent-color,#ff9800)}.rcs-config button:disabled{opacity:.45;cursor:default}.rcs-footer{display:flex;gap:3px;margin-top:3px}.rcs-footer button{flex:1 1 0}.rcs-message{text-align:center;min-height:1.15em;margin-top:3px;white-space:pre-wrap;overflow-wrap:anywhere}.rcs-message.error{color:var(--error-color,#f00)}.rcs-id{overflow-wrap:anywhere;user-select:text}.rcs-toggle{justify-self:end}.rcs-span{grid-column:1/-1}.rcs-count{text-align:right;color:var(--secondary-text-color)}.rcs-config [aria-invalid=true]{border-color:var(--error-color,#f00)}`;
class ClusterConfiguration {
 constructor({host,client,snapshot,language='en',position=null,onSaved=()=>{}}){this.host=host;this.client=client;this.snapshot=copy(snapshot);this.language=language;this.mode=position?'port':'cluster';this.position=position??positions(snapshot.cluster)[0];this.onSaved=onSaved;this.saving=false;this.pending=false;this.retry=null;}
 setLanguage(language){this.language=language;this.dialog?.setLanguage(language,this.t('Cluster Configuration'));if(!this.saving&&!this.pending)this.draw();}
 t(s){return globalThis.RackCardStudioTranslations?.translate(s,this.language)??s;}
 open(){if(this.dialog?.open)return;this.body=make('div','rcs-config');this.dialog=globalThis.EthernetPortPopup.popup(this.host,this.t('Cluster Configuration'),this.body,this.language);this.dialog.addEventListener('close',()=>{this.child?.close();this.child=null;},{once:true});this.load(this.mode,this.position);return this.dialog;}
 close(){this.child?.close();this.dialog?.close();}
 get cluster(){return this.snapshot.cluster;}
 get dirty(){return !same(this.draft,this.original);}
 load(mode,position){this.mode=mode;this.position=positions(this.cluster).includes(position)?position:positions(this.cluster)[0];
  if(mode==='cluster'){this.original={cluster_type:this.cluster.cluster_type,...Object.fromEntries(clusterFields.filter(k=>k in this.cluster).map(k=>[k,copy(this.cluster[k])]))};}
  else{const empty=!this.cluster.ports[this.position];this.original={empty,...copy(this.cluster.ports[this.position]??{description:'',outline:'#666666',bg:'#FFFFFF',information:'',connector:this.cluster.port_type})};}
  this.draft=copy(this.original);this.retry=null;this.stale=false;this.draw();
 }
 note(text='',error=false){if(this.message){this.message.textContent=this.t(text);this.message.classList.toggle('error',error);}}
 set(key,value,redraw=false){if(this.saving||this.pending||this.stale)return;this.draft[key]=value;if(redraw)this.draw();else{this.note();this.buttons();}}
 button(text,fn){const n=make('button',null,this.t(text));n.type='button';n.onclick=fn;return n;}
 select(options,value,fn,raw=false){const n=make('select');for(const [v,label] of options){const o=make('option',null,raw?label:this.t(label));o.value=String(v);n.append(o);}n.value=String(value);n.onchange=()=>fn(n.value);return n;}
 field(table,label,node,target=node){const l=make('label',null,this.t(label));if(target.id)l.htmlFor=target.id;else{target.id=`rcs-field-${++this.fieldCount}`;l.htmlFor=target.id;}table.append(l,node);return node;}
 text(value,fn,number=false){const n=make('input');n.type=number?'number':'text';n.value=value??'';n.oninput=()=>fn(number?(n.value===''?'':Number(n.value)):n.value);return n;}
 dropdown(table,label,key,options,redraw=false,number=false){return this.field(table,label,this.select(options,this.draft[key],v=>this.set(key,number?Number(v):v,redraw)));}
 toggle(table,label,key,redraw=true){const n=customElements.get('ha-switch')?make('ha-switch'):make('input');if(n.tagName==='INPUT')n.type='checkbox';n.className='rcs-toggle';n.checked=Boolean(this.draft[key]);n.addEventListener('change',()=>this.set(key,Boolean(n.checked),redraw));this.field(table,label,n);}
 color(table,label,key,allowTransparent=false){const valid=v=>hex(v)||(allowTransparent&&v==='transparent');const line=make('div','rcs-line'),sw=make('span','rcs-swatch');sw.style.backgroundColor=valid(this.draft[key])?this.draft[key]:'transparent';const input=this.text(this.draft[key],v=>{const value=allowTransparent&&v.toLowerCase()==='transparent'?'transparent':v.toUpperCase();input.value=value;sw.style.backgroundColor=valid(value)?value:'transparent';input.setAttribute('aria-invalid',String(!valid(value)));this.set(key,value);});input.maxLength=allowTransparent?11:7;input.autocomplete='off';input.spellcheck=false;line.append(input,sw);this.field(table,label,line,input);}
 pixels(table,label,key,max){const line=make('div','rcs-line'),slider=make('input'),numeric=this.text(this.draft[key],v=>{this.set(key,v);if(Number.isInteger(v)&&v>=0&&v<=max)slider.value=String(v);},true);slider.type='range';slider.min='0';slider.max=String(max);slider.step='1';slider.value=String(this.draft[key]);slider.setAttribute('aria-label',this.t(label));numeric.min='0';numeric.max=String(max);numeric.step='1';numeric.style.flex='0 0 44px';numeric.setAttribute('aria-label',this.t(label)+' px');slider.oninput=()=>{numeric.value=slider.value;this.set(key,Number(slider.value));};line.append(slider,numeric,make('span',null,'px'));this.field(table,label,line,slider);}
 area(table,label,key){const wrapper=make('div','rcs-span'),l=make('label',null,this.t(label)),n=make('textarea'),count=make('div','rcs-count');n.rows=3;n.value=this.draft[key]??'';n.id=`rcs-field-${++this.fieldCount}`;l.htmlFor=n.id;const update=()=>{count.textContent=`${Array.from(n.value).length}/512`;n.setAttribute('aria-invalid',String(!descriptionOK(n.value)));};n.oninput=()=>{this.set(key,normalizedText(n.value));update();};update();wrapper.append(l,n,count);table.append(wrapper);}
 draw(){if(!this.dialog?.open)return;this.body.replaceChildren();this.fieldCount=0;const style=make('style');style.textContent=styleText;this.body.append(style);const table=make('div','rcs-table');this.body.append(table);
  this.field(table,'Cluster ID',make('span','rcs-id',this.cluster.cluster_id));
  const modes=this.select([['cluster','Per Cluster'],['port','Per Port']],this.mode,value=>{modes.value=this.mode;this.navigate(value,this.position);});this.field(table,'Configuration',modes);
  if(this.mode==='cluster')this.drawCluster(table);else this.drawPort(table);
  const footer=make('div','rcs-footer');this.discardButton=this.button('Discard',()=>{this.draft=copy(this.original);this.retry=null;this.draw();});this.saveButton=this.button('Save',()=>this.saveCurrent());footer.append(this.discardButton,this.saveButton);this.message=make('div','rcs-message');this.message.setAttribute('role','status');this.body.append(footer,this.message);this.buttons();
 }
 drawCluster(table){const d=this.draft;
  this.field(table,'Cluster Name',this.text(d.cluster_name,v=>this.set('cluster_name',v)));
  this.field(table,'Cluster Type',this.select(types,d.cluster_type,v=>{d.cluster_type=v;if(!media(v).includes(d.port_type))d.port_type=media(v)[0];d.columns=Math.min(d.columns,maximum(d));if(v==='con'){d.staggering='none';d.empty_positions??=[];}else delete d.empty_positions;this.draw();}));
  this.field(table,'Port Type',this.select(media(d.cluster_type).map(v=>[v,connectorLabels[connectors.indexOf(v)]]),d.port_type,v=>{d.port_type=v;d.columns=Math.min(d.columns,maximum(d));this.draw();}));
  if(d.cluster_type==='swi')this.field(table,'Port Graphic',this.select([['integrated','Integrated Indicators'],['status_free','Without Indicators']],d.graphic_style??'integrated',v=>this.set('graphic_style',v)));
  this.field(table,'Rows',this.select(range(2),d.rows,v=>{d.rows=Number(v);if(d.rows===2)d.step=1;this.draw();}));
  this.dropdown(table,'Columns','columns',range(maximum(d)),true,true);
  if(d.cluster_type!=='con')this.dropdown(table,'Staggering','staggering',[['none','None'],['staggered_use','Staggered Use'],['staggered_skip','Staggered Skip']],true);
  this.toggle(table,'Show Port Numbers','show_port_numbers');
  if(d.show_port_numbers){const n=this.text(d.start_port,v=>this.set('start_port',v),true);n.min='1';n.max='999';this.field(table,'Starting Port',n);this.dropdown(table,'Port Number Digits','port_number_digits',range(3),false,true);this.dropdown(table,'Numbering Direction','numbering',[['vertical','Vertical'],['horizontal','Horizontal']]);this.dropdown(table,'Number Increment','step',range(d.rows===1?2:1),false,true);}
  this.toggle(table,'Show Descriptions','show_description');
  const orientation=[['above','Above'],['below','Below']];this.dropdown(table,'Upper Row Graphic','top_graphic',orientation);if(d.rows===2)this.dropdown(table,'Lower Row Graphic','bottom_graphic',orientation);
  const visible=order=>order.filter(k=>k==='graphic'||k==='number'&&d.show_port_numbers||k==='description'&&d.show_description);
  for(const [key,label] of [['top_row_order','Upper Row Arrangement'],['bottom_row_order','Lower Row Arrangement']]){
   if(key==='bottom_row_order'&&d.rows===1||!d.show_port_numbers&&!d.show_description)continue;
   const choices=new Map();for(const order of [d[key],...orders]){const projection=visible(order).join(',');if(!choices.has(projection))choices.set(projection,order);}
   this.field(table,label,this.select([...choices].map(([value,order])=>[value,visible(order).map(x=>this.t(x[0].toUpperCase()+x.slice(1))).join(' · ')]),visible(d[key]).join(','),v=>this.set(key,copy(choices.get(v)))));
  }
  this.color(table,'Background Color','background_color',true);
  this.toggle(table,'Show Border','show_border');if(d.show_border){this.color(table,'Border Color','border_color');this.pixels(table,'Border Width','border_width',2);this.pixels(table,'Border Radius','border_radius',4);}
  this.pixels(table,'Outside Padding','padding_outside',5);this.pixels(table,'Inside Padding','padding_inside',5);this.pixels(table,'Horizontal Padding Between Ports','horizontal_padding_between_ports',4);this.pixels(table,'Vertical Padding Between Ports','vertical_padding_between_ports',4);
 }
 drawPort(table){const c=this.cluster,d=this.draft;
  const selector=this.select(positions(c).map(k=>[k,k]),this.position,v=>{selector.value=this.position;this.navigate('port',v);});this.field(table,'Position',selector);
  if(c.cluster_type==='con'){this.toggle(table,'Empty Position','empty');if(d.empty)return;}
  if(c.cluster_type==='swi'){
   const allowed=compatiblePorts(c,this.snapshot.definitions,this.position);const choices=allowed.map(p=>[p.port_id,`${p.port_name} (${p.port_id})`]);
   if(!choices.some(([id])=>id===d.port_id)&&d.port_id)choices.push([d.port_id,d.port_id]);
   const node=this.select(choices,d.port_id,v=>this.set('port_id',v),true);this.field(table,'Ethernet Port',node);
  }else{
   if(c.cluster_type==='con'){
    this.dropdown(table,'Connector','connector',connectors.map((v,i)=>[v,connectorLabels[i]]));
    this.field(table,'Orientation',this.select([['inherit','Inherit Row'],['above','Above'],['below','Below']],d.orientation??'inherit',v=>{if(v==='inherit')delete d.orientation;else d.orientation=v;this.buttons();}));
   }
   this.color(table,'Outline','outline');this.color(table,'BG','bg');
  }
  this.area(table,'Port Description','description');if(c.cluster_type!=='swi')this.area(table,'Extended Information','information');
 }
 validationError(){const d=this.draft;
  if(this.mode==='port'){
   if(d.empty)return Object.keys(this.cluster.ports).some(k=>k!==this.position)?'':'At least one occupied position is required.';
   if(!descriptionOK(d.description??''))return 'Invalid description.';
   if(this.cluster.cluster_type==='swi')return compatiblePorts(this.cluster,this.snapshot.definitions,this.position).some(p=>p.port_id===d.port_id)?'':'Select a compatible Ethernet port.';
   if(!hex(d.outline)||!hex(d.bg))return 'Invalid HEX color.';
   return descriptionOK(d.information??'')?'':'Invalid extended information.';
  }
  if(!nameOK(d.cluster_name))return 'Invalid component name.';
  if(!hex(d.border_color)||!(hex(d.background_color)||d.background_color==='transparent'))return 'Invalid HEX color.';
  const ints=[['start_port',1,999],['border_width',0,2],['border_radius',0,4],['padding_inside',0,5],['padding_outside',0,5],['horizontal_padding_between_ports',0,4],['vertical_padding_between_ports',0,4]];
  if(!ints.every(([key,min,max])=>Number.isInteger(d[key])&&d[key]>=min&&d[key]<=max))return 'Numeric value outside the permitted range.';
  if(d.border_width+d.padding_inside+d.padding_outside!==5)return 'Border width and padding must total 5 px per side.';
  const count=grid(d).filter(k=>occupied(d,k)).length;
  if(!count)return 'At least one occupied position is required.';
  if(d.start_port+(count-1)*(d.rows===1?d.step:1)>999)return 'Port numbering exceeds 999.';
  return '';
 }
 valid(){return !this.validationError();}
 buttons(){if(!this.saveButton)return;const error=this.validationError();this.discardButton.hidden=!this.dirty;this.discardButton.style.display=this.dirty?'block':'none';this.saveButton.disabled=!this.dirty||Boolean(error)||this.saving||this.pending||this.stale;this.discardButton.disabled=this.saving||this.pending||this.stale;if(error&&this.dirty&&!this.saving&&!this.pending)this.note(error,true);}
 warning(){return this.mode==='cluster'&&this.draft.cluster_type!==this.cluster.cluster_type?'Changing the cluster type changes its ID. Update external dashboard YAML references. Removed and incompatible port data will be deleted. Save changes?':'Changing the cluster layout or type deletes removed positions and incompatible port data. Save changes?';}
 destructive(){if(this.mode==='cluster')return typeChanges(this.cluster,{...this.cluster,...this.draft,empty_positions:this.draft.empty_positions??[]});return this.draft.empty&&!this.original.empty;}
 item(confirmed){const c=this.cluster,d=this.draft,item={id:c.cluster_id,record:{}};
  if(this.mode==='cluster'){
   if(d.cluster_type!==c.cluster_type)item.type=d.cluster_type;
   for(const k of clusterFields)if(k in d&&!same(d[k],this.original[k]))item.record[k]=copy(d[k]);
   if('empty_positions' in item.record)item.record.empty_positions=item.record.empty_positions.filter(k=>grid(d).includes(k));
  }else{
   const ports=copy(c.ports),position=this.position;
   if(d.empty){delete ports[position];item.record.empty_positions=[...new Set([...(c.empty_positions??[]),position])].sort();}
   else{const {empty,...port}=copy(d);ports[position]=port;if(this.original.empty)item.record.empty_positions=(c.empty_positions??[]).filter(k=>k!==position);}
   item.record.ports=ports;
  }
  if(confirmed)item.confirm_destructive=true;return item;
 }
 async reload(id){for(let i=0;i<3;i++){const result=await this.client.query({category:'clusters',id});const cluster=result.components.clusters[0];let definitions=[];if(cluster.cluster_type==='swi'){const ports=await this.client.query({category:'ethernet_ports',type:cluster.port_type});if(ports.revision!==result.revision)continue;definitions=ports.components.ethernet_ports;}this.snapshot={cluster,definitions,revision:result.revision};return;}throw Error('Registry changed during loading. Reload the card.');}
 async save(confirmed=false){if(this.saving||this.stale||!this.dialog?.open||!this.valid())return false;const item=this.item(confirmed);const signature=JSON.stringify([item,this.snapshot.revision]);if(this.retry?.signature!==signature)this.retry={signature,token:requestToken()};this.saving=true;this.buttons();const controls=[...this.body.querySelectorAll('input,select,textarea,ha-switch,button')];controls.forEach(n=>n.disabled=true);this.note('Saving');let committed=false;
  try{const result=await this.client.mutate('update',[item],this.snapshot.revision,this.retry.token);committed=true;const id=result.results[0].id;this.onSaved(id);this.client.notify();await this.reload(id);if(!this.dialog?.open)return false;this.load(this.mode,this.position);this.note('Configuration Saved.');return true;}
  catch(e){if(this.dialog?.open){if(committed)this.note('Configuration saved. Close and reopen to refresh.',true);else{this.note('Unable to save configuration.',true);const text=await globalThis.RackCardStudioTranslations?.describeError(e,this.language,this.client.hass,'Unable to save configuration.');if(text)this.note(text,true);}if(committed){this.original=copy(this.draft);this.retry=null;this.stale=true;}}return false;}
  finally{this.saving=false;if(this.dialog?.open){controls.forEach(n=>n.disabled=false);this.buttons();}}
 }
 confirm(message){return new Promise(resolve=>{const body=make('div','rcs-config'),style=make('style');style.textContent=styleText;body.append(style,make('div',null,this.t(message)));const footer=make('div','rcs-footer');body.append(footer);const dialog=globalThis.EthernetPortPopup.popup(this.host,this.t('Unsaved Changes'),body,this.language);this.child=dialog;let answer=null;for(const [label,value] of [['Discard','discard'],['Save','save']]){const b=this.button(label,()=>{answer=value;dialog.close();});if(value==='save')b.disabled=!this.valid();footer.append(b);}dialog.addEventListener('close',()=>{this.child=null;resolve(answer);},{once:true});});}
 async saveCurrent(){if(!this.dirty||!this.valid()||this.saving||this.pending)return;const destructive=this.destructive();if(destructive){this.pending=true;const answer=await this.confirm(this.warning());this.pending=false;if(answer==='discard'){this.draft=copy(this.original);this.draw();return;}if(answer!=='save')return;}await this.save(destructive);}
 async navigate(mode,position){if(this.saving||this.pending||this.stale||!this.dialog?.open)return;if(mode===this.mode&&position===this.position)return;this.pending=true;try{if(this.dirty){const destructive=this.destructive(),answer=await this.confirm(destructive?this.warning():'Save your changes before continuing?');if(answer===null)return;if(answer==='save'&&!await this.save(destructive))return;}if(this.dialog.open)this.load(mode,position);}finally{this.pending=false;this.buttons();}}
}
export {ClusterConfiguration,compatiblePorts,positions,occupied,typeChanges,descriptionOK,nameOK};

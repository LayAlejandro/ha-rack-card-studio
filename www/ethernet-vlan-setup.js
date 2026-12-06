// VLAN Setup v2.1. Shared registry, no HA helpers, no hardware writes.
const tr=(s,l='en')=>globalThis.EthernetPortTranslations?.translate(s,l)??s;
const hex=v=>typeof v==='string'&&/^#?[0-9a-f]{6}$/i.test(v);
const norm=v=>'#'+v.replace(/^#/,'').toUpperCase();
const validId=s=>/^[1-9][0-9]{0,3}$/.test(String(s))&&Number(s)>=2&&Number(s)<=4094;
const make=(tag,cls,text)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
const button=(text,fn)=>{const b=make('button',null,text);b.type='button';b.onclick=fn;return b;};
const input=(cls,value,label,max)=>{const e=make('input',cls);e.value=value??'';e.setAttribute('aria-label',label);e.maxLength=max;e.autocomplete='off';e.spellcheck=false;return e;};
const effective=(row,enabled)=>enabled&&hex(row.color)?norm(row.color):'#CCCCCC';
const errorText=e=>e?.message??String(e);
const CSS=".vlan-scroll{max-width:100%;overflow-x:auto}.vlan-table{display:grid;grid-template-columns:max-content max-content max-content max-content;column-gap:6px;row-gap:0;align-items:center;width:max-content}.vlan-table span{font:inherit;white-space:nowrap}.vlan-table .heading{font-weight:600}.vlan-table input{box-sizing:border-box;font:inherit;line-height:1.15;height:20px;padding:1px 3px;margin:0;border:1px solid var(--divider-color,#888);border-radius:3px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#222)}.vlan-table .heading:first-child{justify-self:start;text-align:left!important}.vlan-table input.id{width:5.5ch;text-align:left!important;text-align-last:left;direction:ltr;justify-self:start;padding-left:3px}.vlan-table input.color{width:calc(8ch + 8px);font-family:monospace}.vlan-table input[aria-invalid=true]{border-color:var(--error-color,#f00)}.vlan-table input:disabled{opacity:.65}.vlan-swatch{width:18px;height:18px;border:1px solid var(--divider-color,#888);border-radius:2px;box-sizing:border-box;justify-self:center}.vlan-footer{grid-column:1/-1;display:block;width:100%;box-sizing:border-box;margin:3px 0 0;padding:0}.vlan-footer button{display:block;width:100%;height:auto;min-width:0;min-height:0;max-width:none;max-height:none;box-sizing:border-box;margin:0;font:inherit;text-align:center;cursor:pointer;padding:3px 0;border:1px solid transparent;border-radius:3px;appearance:none;-webkit-appearance:none;color:var(--text-primary-color,#fff)!important;background-color:var(--primary-color,#03a9f4)!important;background-image:none!important;font-weight:600}.vlan-footer button:not(:disabled):hover,.vlan-footer button:not(:disabled):focus-visible{background-color:var(--accent-color,#ff9800)!important}.vlan-footer button:focus-visible{outline:2px solid var(--accent-color,#ff9800);outline-offset:2px}.vlan-footer button:disabled{opacity:.45;cursor:default}.vlan-message{text-align:center;margin-top:3px;max-width:100%;overflow-wrap:anywhere;white-space:normal}.vlan-message:empty{display:none}.vlan-message.error{color:var(--error-color,#f00)}";
class EthernetVlanSetupPopup extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'});this.saving=false;}
  setConfig(c){if(typeof c.switch_id!=='string'||!/^[a-z0-9][a-z0-9_]{4,30}[a-z0-9]$/.test(c.switch_id))throw Error('Persistent switch_id required');this.config={...c};if(this.isConnected)this.render();}
  set hass(h){this._hass=h;}
  connectedCallback(){if(this.config)this.render();}
  disconnectedCallback(){this.childDialog?.close();this.dialog?.close();}
  getCardSize(){return 1;}
  render(){this.childDialog?.close();this.dialog?.close();this.shadowRoot.innerHTML='<style>:host{display:block}button{display:block;width:32px;height:32px;padding:0;border:0;background:transparent;color:var(--primary-color,#03a9f4);margin:0 0 0 auto;cursor:pointer}button:hover,button:focus-visible{color:var(--accent-color,#ff9800)}ha-icon{--mdc-icon-size:22px}</style><button type="button"><ha-icon icon="mdi:palette"></ha-icon></button>';const b=this.shadowRoot.querySelector('button');b.setAttribute('aria-label',tr('VLAN Setup',this.config.language));b.onclick=()=>this.open();}
  async open(){
    if(this.dialog?.open||this.saving)return;
    const popup=globalThis.EthernetPortPopup?.popup,api=globalThis.EthernetRegistryClient;if(!popup||!api){console.error('Ethernet port graphics and popup modules are required');return;}
    this.language=this.config.language??'en';this.t=s=>tr(s,this.language);this.body=make('div');this.body.style.cssText='font-size:11px;line-height:1.15;width:max-content;max-width:100%;box-sizing:border-box';this.body.textContent=this.t('Loading');
    const dialog=popup(this.shadowRoot,this.t('VLAN Setup'),this.body,this.language);this.dialog=dialog;dialog.addEventListener('close',()=>this.childDialog?.close(),{once:true});
    try{this.client=api.get(this._hass);await this.client.refresh();if(!dialog.open||this.dialog!==dialog)return;this.load(this.client.snapshot);this.draw();}catch(e){if(dialog.open)this.body.textContent=errorText(e);}
  }
  load(snapshot){const sw=snapshot.registry.switches[this.config.switch_id];if(!sw)throw Error(`Unknown switch: ${this.config.switch_id}`);if(sw.used_for==='patch_panel')throw Error('VLAN Setup is available only for switches.');this.revision=snapshot.registry.revision;this.palette=snapshot.schema.palette;this.enabled=sw.assign_vlan_colors;this.rows=sw.vlans.map(v=>({...v,id:String(v.id),original_id:v.id}));}
  get writable(){return this._hass?.user?.is_admin===true;}
  draw(note='',error=false){
    if(!this.dialog?.open)return;const t=this.t;this.body.style.width='max-content';this.dialog.style.width='max-content';this.body.replaceChildren();
    const style=make('style');style.textContent=CSS+`.vlan-table input.name{width:24ch}.vlan-footer{display:flex;gap:4px}.vlan-footer button{flex:1 1 0;width:0;min-width:0}.vlan-form{display:grid;grid-template-columns:max-content max-content;column-gap:6px;row-gap:2px;align-items:center}.vlan-form input{box-sizing:border-box;font:inherit;height:20px;padding:1px 3px;margin:0;border:1px solid var(--divider-color,#888);border-radius:3px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#222)}.vlan-form input.id{width:5.5ch;text-align:left}.vlan-form input.name{width:24ch}.vlan-form input.color{width:calc(8ch + 8px);font-family:monospace}.vlan-confirm{white-space:pre-wrap;overflow-wrap:anywhere;max-width:440px}.vlan-footer button:disabled{opacity:.45}`;
    this.body.append(style);const scroll=make('div','vlan-scroll'),table=make('div','vlan-table');for(const label of ['VLAN ID','Name / Description','HEX Color','Color'])table.append(make('span','heading',t(label)));
    const controls=this.rows.map((row,i)=>{
      const id=input('id',row.id,`${t('VLAN ID')} ${i+1}`,4),name=input('name',row.name,`${t('Name / Description')} ${i+1}`,64),color=input('color',effective(row,this.enabled),`${t('HEX Color')} ${i+1}`,7),swatch=make('span','vlan-swatch');id.inputMode='numeric';id.disabled=row.original_id===1||!this.writable;name.disabled=!this.writable;color.disabled=!this.enabled||!this.writable;swatch.style.backgroundColor=effective(row,this.enabled);id.oninput=()=>{row.id=id.value.trim();this.validate();};name.oninput=()=>{row.name=name.value;this.validate();};color.oninput=()=>{row.color=color.value;this.validate();};table.append(id,name,color,swatch);return {id,name,color,swatch,row};
    });this.controls=controls;
    const footer=make('div','vlan-footer');this.createButton=this.rows.length<30?button(t('Create VLAN'),()=>this.create()):null;this.saveButton=button(t('Save'),()=>this.save());if(this.createButton)footer.append(this.createButton);footer.append(this.saveButton);table.append(footer);scroll.append(table);this.message=make('div','vlan-message');this.message.setAttribute('role','status');this.body.append(scroll,this.message);this.validate();if(note)this.setMessage(note,error);this.fit(table);
  }
  fit(table){const dialog=this.dialog,body=this.body;const fit=()=>{if(!dialog?.open||!table.isConnected)return;const width=Math.ceil(table.getBoundingClientRect().width);if(width>0){body.style.width=`${width}px`;dialog.style.width=`${width+18}px`;}};fit();document.fonts?.ready.then(fit);}
  setMessage(text,error=false){if(!this.message)return;this.message.textContent=text;this.message.classList.toggle('error',error);}
  validate(){
    const active=this.rows.filter(r=>r.id!=='');const ids=active.map(r=>Number(r.id)),colors=active.map(r=>hex(r.color)?norm(r.color):null);let valid=true;
    this.controls.forEach(({row,id,name,color,swatch})=>{
      const deleted=row.id==='',badId=row.original_id===1?row.id!=='1':!deleted&&(!validId(row.id)||ids.filter(n=>n===Number(row.id)).length>1);
      const badName=!deleted&&(Array.from(row.name).length>64||/[\r\n]/.test(row.name));
      const badColor=!deleted&&(!hex(row.color)||colors.filter(v=>v===norm(row.color)).length>1);
      for(const [e,bad] of [[id,badId],[name,badName],[color,badColor]])e.setAttribute('aria-invalid',String(bad));
      swatch.style.backgroundColor=deleted?'transparent':effective(row,this.enabled);valid=valid&&!badId&&!badColor&&!badName;
    });
    const locked=this.saving||!this.writable;for(const {row,id,name,color} of this.controls){id.disabled=locked||row.original_id===1;name.disabled=locked;color.disabled=locked||!this.enabled;}
    this.saveButton.disabled=locked||!valid;if(this.createButton)this.createButton.disabled=locked||!valid;
    this.setMessage(!this.writable?this.t('Administrator Access Required.'):valid?'':this.t('Invalid or Duplicate VLAN ID, Name, or HEX Color.'),!valid);return valid;
  }
  payload(rows=this.rows){return {switch_id:this.config.switch_id,assign_vlan_colors:this.enabled,vlans:rows.map(r=>({id:r.id===''?'':Number(r.id),name:r.name,color:hex(r.color)?norm(r.color):null,original_id:r.original_id??null}))};}
  async commit(rows){
    if(this.saving||!this.writable)return false;this.saving=true;this.validate();this.saveButton.textContent=this.t('Saving');
    try{
      const payload=this.payload(rows),preview=await this.client.mutate('preview_vlans',payload,this.revision);const info=preview.result;if(!this.dialog?.open)return false;
      if(info.confirmation_required){const ok=await this.confirm(info);if(!ok)return false;}
      if(!this.dialog?.open)return false;const saved=await this.client.mutate('save_vlans',{...payload,confirmed:!!info.confirmation_required},this.revision);this.load({registry:saved.registry,schema:{palette:this.palette}});this.saving=false;this.draw(this.t('Saved'));return true;
    }catch(e){this.setMessage(errorText(e),true);return false;}
    finally{this.saving=false;if(this.dialog?.open){const message=this.message?.textContent,err=this.message?.classList.contains('error');this.saveButton.textContent=this.t('Save');this.validate();if(message)this.setMessage(message,err);}}
  }
  save(){if(this.validate())return this.commit(this.rows);}
  confirm(info){
    return new Promise(resolve=>{const body=make('div');body.style.cssText='font-size:11px;line-height:1.15;max-width:440px';const style=make('style');style.textContent=CSS+`.vlan-footer{display:flex;gap:4px}.vlan-footer button{flex:1;width:0}.vlan-confirm{white-space:pre-wrap;overflow-wrap:anywhere;max-width:440px}`;body.append(style);
      const lines=[`${this.t('Remove VLANs')}: ${info.removed_ids.join(', ')}`,this.t('Deleting or renumbering these VLANs may change the names and colors displayed for sensor-reported VLANs. Unmapped VLANs use the VLAN 1 color. Physical VLANs and external sensors cannot be modified by this integration.')];
      if(info.sensor_dependencies?.length)lines.push(this.t('Potentially Affected Sensor Associations')+':',...info.sensor_dependencies.map(d=>`${d.port} · ${d.field}: ${d.binding}`));
      body.append(make('div','vlan-confirm',lines.join('\n')));const footer=make('div','vlan-footer');let answer=false;const dialog=globalThis.EthernetPortPopup.popup(this.shadowRoot,this.t('Confirm VLAN Deletion'),body,this.language);this.childDialog=dialog;footer.append(button(this.t('Cancel'),()=>dialog.close()),button(this.t('Confirm'),()=>{answer=true;dialog.close();}));body.append(footer);dialog.addEventListener('close',()=>{if(this.childDialog===dialog)this.childDialog=null;resolve(answer);},{once:true});
    });
  }
  create(){
    if(this.saving||!this.writable||this.rows.length>=30||!this.validate())return;
    const t=this.t,body=make('div');body.style.cssText='font-size:11px;line-height:1.15;width:max-content;max-width:100%';const style=make('style');style.textContent=CSS+`.vlan-form{display:grid;grid-template-columns:max-content max-content;column-gap:6px;row-gap:2px;align-items:center}.vlan-form input{box-sizing:border-box;font:inherit;height:20px;padding:1px 3px;margin:0;border:1px solid var(--divider-color,#888);border-radius:3px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#222)}.vlan-form input.id{width:5.5ch;text-align:left}.vlan-form input.name{width:24ch}.vlan-form input.color{width:calc(8ch + 8px);font-family:monospace}.vlan-footer{display:flex;gap:4px}.vlan-footer button{flex:1;width:0}`;body.append(style);
    const used=this.rows.filter(r=>r.id!=='').map(r=>norm(r.color));const suggested=this.palette.find(c=>!used.includes(c))??'';
    const id=input('id','',t('VLAN ID'),4),name=input('name','',t('Name / Description'),64),color=input('color',this.enabled?suggested:'#CCCCCC',t('HEX Color'),7);id.inputMode='numeric';color.disabled=!this.enabled;
    const form=make('div','vlan-form');for(const [label,e] of [['VLAN ID',id],['Name / Description',name],['HEX Color',color]])form.append(make('span',null,t(label)),e);const swatch=make('span','vlan-swatch');const colorLine=make('span');colorLine.style.cssText='display:flex;align-items:center;gap:4px';color.replaceWith(colorLine);colorLine.append(color,swatch);const message=make('div','vlan-message');message.setAttribute('role','status');const footer=make('div','vlan-footer');body.append(form,footer,message);
    const dialog=globalThis.EthernetPortPopup.popup(this.shadowRoot,t('Create VLAN'),body,this.language);this.childDialog=dialog;
    const cancel=button(t('Cancel'),()=>dialog.close()),save=button(t('Save'),()=>{});footer.append(cancel,save);
    const validate=()=>{const v=id.value.trim(),c=this.enabled?color.value:suggested;swatch.style.backgroundColor=hex(color.value)?norm(color.value):'#999999';const good=validId(v)&&!this.rows.some(r=>r.id!==''&&Number(r.id)===Number(v))&&hex(c)&&!used.includes(norm(c))&&Array.from(name.value).length<=64;save.disabled=!good||this.saving;message.textContent=good||v===''?'':t('Invalid or Duplicate VLAN ID, Name, or HEX Color.');return good;};
    id.oninput=name.oninput=color.oninput=validate;
    save.onclick=async()=>{if(!validate())return;const row={id:id.value.trim(),name:name.value,color:this.enabled?norm(color.value):suggested,original_id:null};dialog.close();const ok=await this.commit([...this.rows,row]);if(!ok&&this.dialog?.open){/* Parent keeps unsaved edits and error; creation was not committed. */}};
    dialog.addEventListener('close',()=>{if(this.childDialog===dialog)this.childDialog=null;},{once:true});validate();id.focus();
  }
}
if(!customElements.get('ethernet-vlan-setup-popup'))customElements.define('ethernet-vlan-setup-popup',EthernetVlanSetupPopup);
export {EthernetVlanSetupPopup,validId,effective};

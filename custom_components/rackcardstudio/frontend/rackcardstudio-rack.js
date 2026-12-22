import './rackcardstudio-translations.js';
// RackCardStudio Rack Card v0.10.0. Actual rack graphics and fixed slot geometry.
import { RegistryDisplay,renderUnit,graphic,boxAt,RACK_WIDTH,U_HEIGHT,POST_WIDTH,visibleEars,earMetalColor } from './rackcardstudio-unit.js';
import {PSTContext,contextFor} from './pst-controls.js';
import { contrastColor } from './rackcardstudio-registry.js';
const rackId=id=>typeof id==='string'&&/^rack_(open|bottom|both|wall|wheels|feet)_[1-9][0-9]*$/.test(id);
const rackGeometry=rack=>{const type=rack.rack_type,top=['both','wall','wheels','feet'].includes(type)?96:0,bottom=['bottom','both'].includes(type)?192:['wall','wheels','feet'].includes(type)?96:0,support=['wheels','feet'].includes(type)?96:0,opening=rack.rack_size*U_HEIGHT;return {width:RACK_WIDTH,top,bottom,support,opening,height:top+opening+bottom+support};};
const physicalRow=(rack,start,size)=>rack.numbering_direction==='bottom_to_top'?rack.rack_size-start-size+1:start-1;
function renderRack(rack,units,hass,language='en',pstContext=new PSTContext()){
 const g=rackGeometry(rack),root=boxAt(0,0,g.width,g.height,null,'rcs-rack');root.style.position='relative';root.dataset.rackId=rack.rack_id;root.setAttribute('aria-label',rack.rack_name);root.title=[rack.rack_name,rack.description].filter(Boolean).join('\n');
 root.style.setProperty('--rcs-rack-bg',rack.bg_color);root.style.setProperty('--rcs-rack-text',contrastColor(rack.bg_color));
 const opening=boxAt(0,g.top,RACK_WIDTH,g.opening,rack.bg_color,'rcs-rack-opening');root.append(opening);
 const colors={'--rack-metal-color':rack.frame_color,'--rack-hole-color':rack.bg_color},steel={'--bolt-head-color':rack.steel_color};
 for(const side of ['left','right']){
  const x=side==='left'?0:RACK_WIDTH-POST_WIDTH;
  opening.append(boxAt(x,0,POST_WIDTH,g.opening,rack.frame_color,'rcs-post-background'));
  for(let row=0;row<rack.rack_size;row++)opening.append(graphic(`rack-post-${side}-1u`,x,row*U_HEIGHT,POST_WIDTH,U_HEIGHT,colors,'rcs-rack-post'));
 }
 const childCards=[],rowColors=new Map(),byId=new Map(units.map(unit=>[unit.unit_id,unit]));
 for(const placement of rack.units){const unit=byId.get(placement.unit_id);if(!unit)throw Error(`Missing Unit ${placement.unit_id}`);
  const start=physicalRow(rack,placement.start_u,unit.unit_size);
  if(visibleEars(unit))for(let i=0;i<unit.unit_size;i++)rowColors.set(start+i,earMetalColor(unit));
  const rendered=renderUnit(unit,{rack,hass,language,pstContext});rendered.root.style.position='absolute';rendered.root.style.top=`${physicalRow(rack,placement.start_u,unit.unit_size)*U_HEIGHT}px`;opening.append(rendered.root);childCards.push(...rendered.childCards);
 }
 if(rack.show_u_numbers)for(let row=0;row<rack.rack_size;row++){
  for(const [side,x] of [['left',12],['right',RACK_WIDTH-52]]){const label=boxAt(x,row*U_HEIGHT+72,40,24,null,'rcs-u-number');label.dataset.side=side;label.style.cssText+=';display:flex;align-items:center;justify-content:center;pointer-events:none;font:bold 16px/1 Arial,sans-serif;';label.style.color=contrastColor(rowColors.get(row)??rack.frame_color);label.textContent=String(rack.numbering_direction==='bottom_to_top'?rack.rack_size-row:row+1);if(side==='right')label.setAttribute('aria-hidden','true');opening.append(label);}
 }
 if(g.top)root.append(boxAt(0,0,RACK_WIDTH,g.top,rack.frame_color,'rcs-top-frame'));
 if(g.bottom)root.append(boxAt(0,g.top+g.opening,RACK_WIDTH,g.bottom,rack.frame_color,'rcs-bottom-frame'));
 if(rack.rack_type==='wall'){
  const name={hex:'lag-bolt-hex',washer:'lag-bolt-washer',phillips:'lag-screw-phillips'}[rack.wall_bolt_type];
  for(const y of [(g.top-48)/2,g.top+g.opening+(g.bottom-48)/2])for(const cx of [96,640,1184,1728])root.append(graphic(name,cx-24,y,48,48,steel,'rcs-wall-bolt'));
 }
 if(g.support){const wheels=rack.rack_type==='wheels',name=wheels?'caster-wheel':'leveling-foot',supportColors={...steel,[wheels?'--caster-wheel-color':'--leveling-pad-color']:wheels?rack.caster_wheel_color:rack.leveling_pad_color};for(const x of [0,RACK_WIDTH-192])root.append(graphic(name,x,g.top+g.opening+g.bottom,192,96,supportColors,'rcs-support'));}
 return {root,childCards};
}
class RackCardStudioRack extends RegistryDisplay{
 get errorLabel(){return 'Rack Error';}
 setConfig(config){this.configure(config,'rack_id',rackId);}
 signatureData(snapshot){return [snapshot.rack,snapshot.units];}
 render(snapshot){this.rack=snapshot.rack;return renderRack(snapshot.rack,snapshot.units,this._hass,this.localeLanguage??'en',contextFor(this));}
 getCardSize(){return this.rack?.rack_size??6;}
}
if(!customElements.get('rackcardstudio-rack'))customElements.define('rackcardstudio-rack',RackCardStudioRack);
export {RackCardStudioRack,rackGeometry,physicalRow,renderRack};

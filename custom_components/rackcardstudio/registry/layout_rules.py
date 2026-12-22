"""Declared native geometry and interaction validation. CSS rendering stays client-side."""
from pathlib import Path
import json, re
from .validation import require
GRAPHICS=json.loads(Path(__file__).with_name('graphic_dimensions.json').read_text())
GRAPHIC_COLORS=json.loads(Path(__file__).with_name('graphic_colors.json').read_text())
ALTERNATE_FIELDS={'rules','entity_units','entity','entities','color_entity','percentage_entity','background_entity','alternate_color_entity','text','color','colors','background_color','border_color','face_color','bg_color','ear_color','opacity','visible','outline','bg','default_colors','zone_overrides','pill_labels','blink_enabled','blink_timing','fallback_color','percentage','background','steps','alternate_steps','cycles','alternate_cycles','rate','alternate_color'}

def graphic_size(kind, passive=False):
    if kind in ('rj45','sfp'):
        return GRAPHICS[f"ethernet-{'port' if kind=='rj45' else 'sfp'}-above"+('-no-status' if passive else '')]
    return GRAPHICS[f'connector-{kind}'+('' if kind=='usb-c' else '-above')]

def indicator_height(icon): return GRAPHICS[icon][1]

def validate_css(record):
    path=record.get('css_file','')
    require(not path or (path.startswith('/local/') and path.endswith('.css') and '..' not in path and not re.search(r'[\s?#\\]',path)), 'CSS file must be a local /local/ path ending in .css')
    css=record.get('css','')
    # Best effort: disallow imports and explicit shadow-boundary targeting, not a full parser.
    require(not re.search(r'@import|:host|::part|::slotted',css,re.I),'CSS cannot import or target the card boundary')
    require(not re.search(r'\b(?:scale|zoom)\s*:|transform\s*:[^;{}]*\bscale(?:X|Y|3d)?\s*\(',css,re.I),'Scaling card artwork is not permitted')

def normalize_actions(record):
    actions=record['actions']; ids=set(); counter=record.get('action_counter',0)
    for a in actions:
        if 'id' in a and re.fullmatch(r'action[0-9]+',a['id']):counter=max(counter,int(a['id'][6:]))
    for a in actions:
        if 'id' not in a:
            counter+=1;a['id']=f'action{counter:02}'
        require(a['id'] not in ids,'Duplicate Panel action ID');ids.add(a['id'])
        if a['action']=='select_state':
            require(all(k in a for k in ('primary','secondary','states')) and bool(a['states']),'State action requires primary, secondary and a nonempty states list')
        elif a['action']=='javascript':
            require(a.get('script','').startswith('/local/') and a['script'].endswith('.js') and '..' not in a['script'] and not re.search(r'[\s?#\\]',a['script']),'JavaScript action requires an explicit local /local/ script')
    record['action_counter']=counter
    if actions:
        record.setdefault('default_action_id',actions[0]['id'])
        require(record['default_action_id'] in ids,'Default action ID must reference an action on this Panel')
    else:
        require('default_action_id' not in record,'Default action ID requires an action')
    for trigger in ('tap','double_tap','hold'):
        require(sum(a['trigger']==trigger for a in actions)<=1,'Only one native action per trigger per Panel')

def panel_placements(record): return record.get('panels',[])

def resolve_layouts(state, schemas, explicit_parents=None):
    from .cluster_rules import content_dimensions
    from .unit_rules import bounds
    from .panel_rules import overlaps
    components=state['components']; panels=components['panels']; clusters=components['clusters']; units=components['units']
    active=set();done={};owners={}
    def claim(target,owner):
        require(target not in owners,f'{target} is already placed in {owners.get(target)}');owners[target]=owner
    def panel_size(identifier):
        require(identifier in panels,'Unknown Panel');require(identifier not in active,'Nested Panel cycle')
        if identifier in done:return done[identifier]
        active.add(identifier);p=panels[identifier];w=h=0
        for c in p['components']:
            w=max(w,c['x']+c['width']);h=max(h,c['y']+c['height'])
        rects=list(p['components'])
        for child in panel_placements(p):
            target=child['panel_id'];claim(target,identifier);cw,ch=panel_size(target);w=max(w,child['x']+cw);h=max(h,child['y']+ch)
            rect={**child,'width':cw,'height':ch}
            if not (p.get('css') or p.get('css_file')):
                require(not any(overlaps(rect,other) for other in rects),'Overlapping Panel placements')
            rects.append(rect)
        require(0<w<=1632 and 0<h<=672,'Panel requires content within the equipment size limits')
        p['layout_width'],p['layout_height']=w,h;active.remove(identifier);done[identifier]=(w,h);return w,h
    for identifier in panels:panel_size(identifier)
    cluster_owners={}
    for uid,u in units.items():
        for placement in u.get('clusters',[]):
            cid=placement['cluster_id'];require(cid in clusters,'Unknown Cluster');require(cid not in cluster_owners,'Cluster already placed');cluster_owners[cid]=uid
    for cid,c in clusters.items():
        uid=cluster_owners.get(cid);parent=units.get(uid);height=bounds(parent)[1] if parent else 168*c['unit_size']-10
        if parent:
            require(c['unit_size']==parent['unit_size'],'Cluster U height must match Equipment Unit')
        if explicit_parents and cid in explicit_parents:require(explicit_parents[cid]==uid,'Parent Unit must match placement')
        c['parent_unit_id']=uid
        perimeter=10 if c.get('perimeter',True) else 0
        if perimeter:require(c['border_width']+c['padding_inside']+c['padding_outside']==5,'Cluster perimeter must total five pixels per side')
        w,h=content_dimensions(c)
        rects=[{'x':0,'y':0,'width':w,'height':h}] if w and h else []
        for placement in panel_placements(c):
            target=placement['panel_id'];claim(target,cid);cw,ch=panel_size(target);w=max(w,placement['x']+cw);h=max(h,placement['y']+ch)
            rect={**placement,'width':cw,'height':ch}
            if not (c.get('css') or c.get('css_file')):
                require(not any(overlaps(rect,other) for other in rects),'Overlapping Cluster Panel placements')
            rects.append(rect)
        require(0<w+perimeter<=1632 and h+perimeter<=height,'Cluster content exceeds its U-height or maximum width')
        c['layout_width'],c['layout_height']=w+perimeter,height
    for uid,u in units.items():
        width,height=bounds(u);rects=[]
        for placement in u.get('clusters',[]):
            c=clusters[placement['cluster_id']];rect={'x':placement['horizontal_offset'],'y':placement['vertical_offset'],'width':c['layout_width'],'height':c['layout_height']}
            require(rect['y']==0 and rect['x']+rect['width']<=width and rect['height']==height,'Cluster must fit the Equipment Unit at full height')
            require(not any(overlaps(rect,other) for other in rects),'Overlapping Cluster placements');rects.append(rect)

def filter_entities(value,can_read):
    """Filter declared entity references without interpreting user-defined map keys."""
    if isinstance(value,list):return [filter_entities(v,can_read) for v in value]
    if not isinstance(value,dict):return value
    out={}
    for k,v in value.items():
        m=re.fullmatch(r'alternate_state_([a-z0-9]+)_([a-z0-9]+)_([a-z0-9]+)_(.+)',k)
        field=m[4] if m else k
        if field in ('config','colors','status_maps','default_colors','entity_units'):
            out[k]=v;continue
        if field in ('bindings','ports','zone_overrides','pill_labels') and isinstance(v,dict):
            out[k]={name:filter_entities(item,can_read) for name,item in v.items()}
            if field=='bindings':
                out[k]={name:item for name,item in out[k].items() if 'entity' in item or any(key.startswith('alternate_state_') and key.endswith('_entity') for key in item) or any(key=='rules' or key.startswith('alternate_state_') and key.endswith('_rules') for key in item)}
            continue
        if field=='fault_rules' and isinstance(v,list):
            out[k]=[filter_entities(a,can_read) for a in v if 'entity' in a and can_read(a['entity'].split(':',1)[0])];continue
        if field=='entities' and isinstance(v,dict):
            out[k]={n:e for n,e in v.items() if isinstance(e,str) and can_read(e.split(':',1)[0])};continue
        if (field=='entity' or field.endswith('_entity')) and isinstance(v,str) and not can_read(v.split(':',1)[0]):continue
        out[k]=filter_entities(v,can_read)
    if 'status_maps' in out:
        roles=set(out.get('entities',{}))
        for k,v in out.items():
            if k.startswith('alternate_state_') and k.endswith('_entities'):roles.update(v)
        out['status_maps']={k:v for k,v in out['status_maps'].items() if k in roles}
    return out

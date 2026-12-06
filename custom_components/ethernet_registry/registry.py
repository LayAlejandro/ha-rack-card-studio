"""Hardware-independent Ethernet configuration registry v1.2. No HA dependencies."""
from __future__ import annotations

import copy
import json
import os
import re
import secrets
import tempfile
from pathlib import Path

VERSION = 1
ID_RE = re.compile(r'[a-z0-9](?:[a-z0-9_]{4,30})[a-z0-9]')
ENTITY_RE = re.compile(r'[a-z0-9_]+\.[a-z0-9_]+(?::[a-zA-Z0-9_]+)?')
HEX_RE = re.compile(r'#?[0-9a-fA-F]{6}')
ORDERS = [['number', 'description', 'graphic'], ['description', 'number', 'graphic'],
          ['graphic', 'number', 'description'], ['graphic', 'description', 'number']]
CONNECTORS = ('rj45','sfp','db9','usb-a','usb-c','usb-mini-b','usb-micro-b')
PASSIVE_DEFAULTS = dict(outline='#666666', bg='#FFFFFF', information='')
DEVICE_DEFAULTS = dict(show_border=True, border_color='#999999', border_width=2,
    border_radius=3, padding_outside=4, padding_inside=4, padding_between_clusters=4)
ALIGNMENTS = ('top','center','bottom')
COLUMN_ALIGNMENTS = ('left','center','right')
CELL_TYPES = ('blank','text','value','light','icon','button','toggle')
CELL_ACTIONS = ('none','more_info','toggle','turn_on','turn_off')
ANIMATIONS = ('none','blink','pulse','spin')
DEFAULTS = dict(used_for='switch', staggering='none', empty_positions=[], port_type='rj45', rows=1, columns=1, start_port=1, step=1,
    numbering='vertical', top_graphic='above', bottom_graphic='below',
    show_port_numbers=False, port_number_digits=2, show_description=False,
    description_max_length=8, top_row_order=ORDERS[0], bottom_row_order=ORDERS[3],
    show_border=True, border_color='#999999', border_width=2, border_radius=3,
    padding_inside=4, padding_outside=4, padding_between_ports=2,
    show_unconfigured_fields=False)

class RegistryError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RegistryError(message)


def mapping(value, label):
    require(isinstance(value, dict), f'{label} must be an object')
    return value


def integer(value, low, high, label):
    require(type(value) is int and low <= value <= high, f'{label} must be an integer {low}..{high}')
    return value


def boolean(value, label):
    require(type(value) is bool, f'{label} must be true or false')
    return value


def text(value, limit, label):
    require(isinstance(value, str) and len(value) <= limit and not any(ord(c) < 32 or ord(c) == 127 for c in value),
            f'{label} must be single-line text, maximum {limit} characters')
    return value


def identifier(value):
    require(isinstance(value, str) and ID_RE.fullmatch(value), 'ID must be 6..32 lowercase letters, digits or underscores; no leading/trailing underscore')
    return value


def color(value):
    require(isinstance(value, str) and HEX_RE.fullmatch(value), 'Color must contain six hexadecimal digits')
    return '#' + value.lstrip('#').upper()


def only(value, allowed, label):
    mapping(value, label)
    unknown = set(value) - set(allowed)
    require(not unknown, f'{label}: unknown keys {sorted(unknown)}')


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path):
    with open(path, encoding='utf-8') as stream:
        return json.load(stream, object_pairs_hook=unique_json)


def atomic_write(path, data):
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name + '.', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
        # Replacement is the commit point. Directory sync is best effort.
        try:
            dfd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        except OSError:
            pass
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def occupied(config, row, column):
    if f'R{row:02}C{column:02}' in config.get('empty_positions',[]): return False
    mode = config.get('staggering','none')
    return mode == 'none' or (row+column)%2 == (0 if mode == 'staggered_use' else 1)


def coordinates(config):
    return [f'R{r:02}C{c:02}' for r in range(1,config['rows']+1) for c in range(1,config['columns']+1) if occupied(config,r,c)]


def port_number(config, row, column):
    keys = coordinates(config)
    if config['rows'] == 2 and config['numbering'] == 'vertical':
        keys.sort(key=lambda k:(k[4:],k[:3]))
    return config['start_port'] + keys.index(f'R{row:02}C{column:02}') * (config['step'] if config['rows']==1 else 1)


def max_columns(c):
    return 2 if c.get('used_for')=='console' else 32 if c.get('used_for')=='patch_panel' else 8 if c['port_type']=='sfp' else 16


def passive_properties(value):
    only(value,PASSIVE_DEFAULTS,'Passive port properties')
    result = {**PASSIVE_DEFAULTS,**value}
    result['outline']=color(result['outline']); result['bg']=color(result['bg'])
    v=result['information']
    require(isinstance(v,str) and len(v)<=512 and not any(ord(x)<32 and x not in '\n\r\t' or ord(x)==127 for x in v),'Information must be plain text, maximum 512 characters')
    result['information']=v.replace('\r\n','\n').replace('\r','\n')
    return result


def placement(value, indicator=False):
    allowed = ['row','column','alignment','alignment_offset'] + (['rows','columns'] if indicator else [])
    only(value,allowed,'Layout position')
    result = {'alignment':value.get('alignment','center' if indicator else 'top'),
              'alignment_offset':integer(value.get('alignment_offset',0),0,512,'Alignment offset')}
    require(result['alignment'] in ALIGNMENTS,'Invalid vertical alignment')
    require(('row' in value)==('column' in value),'Specify both row and column, or neither')
    if 'row' in value:
        result.update(row=integer(value['row'],1,2,'Layout row'),column=integer(value['column'],1,32,'Layout column'))
    if indicator:
        result.update(rows=integer(value.get('rows',2),1,2,'Indicator footprint rows'),
                      columns=integer(value.get('columns',1),1,32,'Indicator footprint columns'))
        if 'row' in result:
            require(result['row']+result['rows']-1<=2 and result['column']+result['columns']-1<=32,'Indicator footprint outside layout')
    return result


def indicator_text(value):
    if isinstance(value,dict):
        only(value,['en','es'],'Bilingual cell text')
        require(bool(value),'Bilingual text cannot be empty')
        return {k:indicator_text(v) for k,v in value.items()}
    require(isinstance(value,str) and len(value)<=512 and not any(ord(c)<32 and c not in '\r\n\t' or ord(c)==127 for c in value),'Cell text must be plain text, maximum 512 characters')
    return value


def css_text(value):
    require(isinstance(value,str) and len(value)<=4096 and '\x00' not in value,'CSS must be a declaration string, maximum 4096 characters')
    return value


def cell_visual(value):
    only(value,['text','color','icon','animation','animation_ms'],'Indicator visual settings')
    result={}
    if 'text' in value: result['text']=indicator_text(value['text'])
    if 'color' in value: result['color']=color(value['color'])
    if 'icon' in value:
        require(isinstance(value['icon'],str) and re.fullmatch(r'[a-zA-Z0-9_-]+:[a-zA-Z0-9_-]+',value['icon']), 'Invalid HA icon name')
        result['icon']=value['icon']
    if 'animation' in value:
        require(value['animation'] in ANIMATIONS,'Invalid indicator animation')
        result['animation']=value['animation']
    if 'animation_ms' in value: result['animation_ms']=integer(value['animation_ms'],250,10000,'Animation period')
    return result


def indicator_cell(value, label=False):
    if value is None or value=='': return {'type':'blank'}
    if isinstance(value,str): value={'type':'text','text':value}
    only(value,['type','text','color','icon','animation','animation_ms','binding','sensor','css','states','tap_action','translate_text'],'Indicator cell')
    kind=value.get('type','text' if label else 'blank')
    require(kind in (('blank','text','value') if label else CELL_TYPES),'Invalid cell type for this column')
    result={'type':kind,**cell_visual({k:v for k,v in value.items() if k in ('text','color','icon','animation','animation_ms')})}
    require(not ('binding' in value and 'sensor' in value),'Use binding or sensor, not both')
    if 'binding' in value:
        binding=value['binding']; require(isinstance(binding,str) and (not binding or ENTITY_RE.fullmatch(binding)),'Invalid indicator entity binding'); result['binding']=binding
    if 'sensor' in value:
        sensor=value['sensor']; require(isinstance(sensor,str) and re.fullmatch(r'[a-z0-9_]+',sensor),'Invalid indicator switch sensor key'); result['sensor']=sensor
    if 'css' in value: result['css']=css_text(value['css'])
    if 'translate_text' in value: result['translate_text']=boolean(value['translate_text'],'translate_text')
    action=value.get('tap_action','none')
    require(action in CELL_ACTIONS and (kind in ('button','toggle') or action=='none'),'Only buttons and toggles can have a tap action')
    if kind in ('button','toggle'): result['tap_action']=action
    if action!='none': require(bool(result.get('binding') or result.get('sensor')),'Control requires an explicit entity binding or switch sensor key')
    if action in ('toggle','turn_on','turn_off') and result.get('binding'):
        require(re.fullmatch(r'switch\.[a-z0-9_]+',result['binding']),'Switch actions require a switch entity without an attribute')
    if 'states' in value:
        states=mapping(value['states'],'Indicator states'); require(len(states)<=128,'Maximum 128 indicator states')
        require(len({k.casefold() for k in states if isinstance(k,str)})==len(states),'Duplicate indicator state')
        result['states']={text(k,128,'Indicator state'):cell_visual(v) for k,v in states.items()}
    return result


def normalize_indicators(value):
    if value is None: return None
    only(value,['position','text_column','column_alignments','css','rows'],'Switch indicators')
    align=value.get('column_alignments',['left','right'])
    require(isinstance(align,list) and len(align)==2 and all(a in COLUMN_ALIGNMENTS for a in align),'Exactly two column alignments are required')
    rows=value.get('rows',[]); require(isinstance(rows,list) and 1<=len(rows)<=128,'Indicator table requires 1..128 rows')
    normalized=[]
    for row in rows:
        if row is None or row==[]: row={}
        only(row,['text','graphic'],'Indicator row')
        normalized.append({'text':indicator_cell(row.get('text'),True),'graphic':indicator_cell(row.get('graphic'))})
    return {'position':placement(value.get('position',{}),True),'text_column':integer(value.get('text_column',1),1,2,'Text column'),
            'column_alignments':align.copy(),'css':css_text(value.get('css','')),'rows':normalized}


class Registry:
    def __init__(self, schema):
        self.schema = schema
        self.fields = tuple(schema['fields'])
        self.palette = tuple(schema['palette'])
        require(len(self.palette) == len(set(self.palette)) == 30, 'Invalid palette')

    def empty(self):
        return {'version': VERSION, 'revision': 0, 'switches': {}, 'clusters': {}}

    def id_for(self, data, prefix):
        used = set(data['clusters']) | set(data['switches'])
        for _ in range(1000):
            value = f'{prefix}{secrets.randbelow(100000):05}'
            if value not in used:
                return value
        for n in range(100000):
            value = f'{prefix}{n:05}'
            if value not in used:
                return value
        raise RegistryError('No available generated IDs')

    def blank_port(self):
        return {'description': '', 'sensors': {f: '' for f in self.fields}}

    def normalize_port(self, port):
        only(port, ['description','sensors','connector','orientation'], 'Port')
        p = self.blank_port()
        p['description'] = text(port.get('description',''),64,'Description')
        sensors = port.get('sensors',{})
        only(sensors,self.fields,'Sensor associations')
        for field, value in sensors.items():
            require(isinstance(value,str) and (not value or ENTITY_RE.fullmatch(value)), f'{field}: expected HA entity ID or entity_id:attribute, or blank')
            p['sensors'][field] = value
        for k, choices in [('connector',CONNECTORS),('orientation',('above','below'))]:
            if k in port:
                require(port[k] in choices,f'Invalid {k}')
                p[k]=port[k]
        return p

    def normalize_cluster(self, config):
        only(config, [*DEFAULTS,'switch_id','ports'], 'Cluster')
        c = copy.deepcopy(DEFAULTS)
        c.update(copy.deepcopy(config))
        c['switch_id'] = identifier(c['switch_id']) if c.get('switch_id') else None
        require(c['used_for'] in ('switch','patch_panel','console'),'Invalid cluster used_for')
        require(c['port_type'] in (CONNECTORS if c['used_for']=='console' else ('rj45','sfp')),'Invalid port_type')
        require(c['used_for']!='patch_panel' or c['port_type']=='rj45','Patch panels use RJ45 only')
        require(c['staggering'] in ('none','staggered_use','staggered_skip'),'Invalid staggering')
        require(c['used_for']!='console' or c['staggering']=='none','Console clusters cannot stagger')
        integer(c['rows'],1,2,'rows')
        integer(c['columns'],1,max_columns(c),'columns')
        empty=c['empty_positions']; require(isinstance(empty,list) and all(isinstance(k,str) for k in empty) and len(empty)==len(set(empty)),'Invalid empty_positions')
        require(not empty or c['used_for']=='console','empty_positions is console-only')
        require(set(empty)<=set(f'R{r:02}C{col:02}' for r in range(1,c['rows']+1) for col in range(1,c['columns']+1)),'Empty position outside cluster')
        integer(c['start_port'],1,999,'start_port')
        integer(c['step'],1,2,'step')
        require(c['numbering'] in ('horizontal','vertical'), 'Invalid numbering')
        for k in ('top_graphic','bottom_graphic'):
            require(c[k] in ('above','below'), f'Invalid {k}')
        for k in ('show_port_numbers','show_description','show_border','show_unconfigured_fields'):
            boolean(c[k],k)
        integer(c['port_number_digits'],1,3,'port_number_digits')
        integer(c['description_max_length'],5,64,'description_max_length')
        for k in ('top_row_order','bottom_row_order'):
            if isinstance(c[k],str):
                c[k] = [part.strip() for part in c[k].split(',')]
            require(c[k] in ORDERS, f'Invalid {k}: graphic must be first or last')
        c['border_color'] = color(c['border_color'])
        integer(c['border_width'],0,6,'border_width')
        integer(c['border_radius'],0,8,'border_radius')
        for k in ('padding_inside','padding_outside','padding_between_ports'):
            integer(c[k],0,25,k)
        ids = [port_number(c,r,col) for r in range(1,c['rows']+1) for col in range(1,c['columns']+1) if occupied(c,r,col)]
        require(ids and max(ids)<=999 and len(ids)==len(set(ids)), 'Port numbering exceeds 999 or contains duplicates')
        ports = mapping(c.get('ports',{}),'ports')
        valid = coordinates(c)
        require(not set(ports)-set(valid),'Port coordinates outside cluster dimensions')
        c['ports'] = {key:self.normalize_port(ports.get(key,{})) for key in valid}
        for k,port in c['ports'].items():
            if c['used_for']!='switch':
                require(not any(port['sensors'].values()),'Passive clusters cannot have sensor associations')
                port.pop('sensors',None)
            if c['used_for']=='console':
                port.setdefault('connector',c['port_type'])
            else:
                require('connector' not in port and 'orientation' not in port,'Individual connector settings are console-only')
        return c

    def normalize_vlans(self, vlans):
        require(isinstance(vlans,list) and 1<=len(vlans)<=30,'A switch must contain 1..30 VLANs')
        out=[]; ids=set(); colors=set()
        for entry in vlans:
            only(entry,['id','name','color'],'VLAN')
            vid=integer(entry.get('id'),1,4094,'VLAN ID')
            require(vid not in ids,f'Duplicate VLAN ID {vid}')
            hexval=color(entry.get('color'))
            require(hexval not in colors,f'Duplicate stored VLAN color {hexval}')
            ids.add(vid); colors.add(hexval)
            out.append({'id':vid,'name':text(entry.get('name',''),64,'VLAN name'),'color':hexval})
        require(1 in ids,'VLAN 1 cannot be deleted or renumbered')
        return sorted(out,key=lambda e:e['id'])

    def normalize_switch(self, value):
        # Switch-level sensor field names are intentionally open until the switch card is designed.
        only(value,['name','assign_vlan_colors','clusters','vlans','sensors','cluster_positions','used_for','passive_ports','indicators',*DEVICE_DEFAULTS],'Switch')
        mode=value.get('used_for','switch')
        s={'name':text(value.get('name',''),64,'Switch name'),
           'assign_vlan_colors':boolean(value.get('assign_vlan_colors',mode=='switch'),'assign_vlan_colors'),
           'vlans':self.normalize_vlans(value.get('vlans',[{'id':1,'name':'Default VLAN','color':self.palette[0]}])) if mode=='switch' else []}
        if mode=='patch_panel':
            require(not value.get('vlans'),'Patch panels cannot contain VLAN configuration')
            s['assign_vlan_colors']=False
        s['used_for']=value.get('used_for','switch')
        require(s['used_for'] in ('switch','patch_panel'),'Invalid device used_for')
        s['passive_ports']=copy.deepcopy(mapping(value.get('passive_ports',{}),'Passive port configuration'))
        s.update({k:value.get(k,v) for k,v in DEVICE_DEFAULTS.items()})
        boolean(s['show_border'],'Device show_border')
        s['border_color']=color(s['border_color'])
        integer(s['border_width'],0,6,'Device border_width')
        integer(s['border_radius'],0,8,'Device border_radius')
        for k in ('padding_inside','padding_outside','padding_between_clusters'):
            integer(s[k],0,25,'Device '+k)
        require(s['used_for']=='switch' or value.get('indicators') is None,'Indicators are switch-only')
        s['indicators']=normalize_indicators(value.get('indicators'))
        refs=value.get('clusters',[])
        require(isinstance(refs,list),'clusters must be a list of IDs')
        s['clusters']=[identifier(x) for x in refs]
        require(len(set(refs))==len(refs),'Duplicate cluster reference')
        sensors=mapping(value.get('sensors',{}),'Switch sensors')
        for k,v in sensors.items():
            require(isinstance(k,str) and re.fullmatch(r'[a-z0-9_]+',k) and isinstance(v,str) and (not v or ENTITY_RE.fullmatch(v)), 'Invalid switch sensor association')
        require(s['used_for']=='switch' or not any(sensors.values()),'Patch panels cannot have sensors')
        s['sensors']=copy.deepcopy(sensors)
        positions=mapping(value.get('cluster_positions',{}),'cluster_positions')
        s['cluster_positions']={}
        for cid,pos in positions.items():
            require(cid in refs,'Position refers to an unassigned cluster')
            s['cluster_positions'][cid]=placement(pos)
        return s

    def normalize(self, data):
        only(data,['version','revision','switches','clusters'],'Registry')
        require(data.get('version',VERSION)==VERSION,'Unsupported registry version')
        out=self.empty()
        out['revision']=integer(data.get('revision',0),0,2**53-1,'revision')
        for group, fn in [('switches',self.normalize_switch),('clusters',self.normalize_cluster)]:
            out[group]={identifier(k):fn(v) for k,v in mapping(data.get(group,{}),group).items()}
        require(not set(out['switches']) & set(out['clusters']),'Cluster/switch ID collision')
        for cid,c in out['clusters'].items():
            sid=c['switch_id']
            require(sid is None or sid in out['switches'],f'{cid}: unknown switch {sid}')
            if sid is not None:
                require(cid in out['switches'][sid]['clusters'], f'{cid}: missing switch reference')
        for sid,s in out['switches'].items():
            for cid in s['clusters']:
                require(cid in out['clusters'] and out['clusters'][cid]['switch_id']==sid,f'{sid}: invalid cluster reference {cid}')
            for cid in s['clusters']:
                c=out['clusters'][cid]
                require(c['used_for'] in (('switch','console') if s['used_for']=='switch' else ('patch_panel',)),f'{sid}: incompatible cluster {cid}')
            used=set()
            def reserve(label,pos,rows,columns):
                r=pos['row']; col=pos['column']
                require(r+rows-1<=2 and col+columns-1<=32,f'{label}: position exceeds 2 rows / 32 columns')
                cells={(rr,cc) for rr in range(r,r+rows) for cc in range(col,col+columns)}
                require(not (used&cells),f'{label}: overlapping layout positions'); used.update(cells)
            for cid,pos in s['cluster_positions'].items():
                if 'row' in pos:
                    c=out['clusters'][cid]; reserve(cid,pos,c['rows'],c['columns'])
            if s['indicators'] is not None:
                p=s['indicators']['position']
                if 'row' in p: reserve('Indicators',p,p['rows'],p['columns'])
                # Reserve automatic placements in the same order as the frontend.
                pending=[(cid,out['clusters'][cid]['rows'],out['clusters'][cid]['columns']) for cid in s['clusters'] if 'row' not in s['cluster_positions'].get(cid,{})]
                if 'row' not in p: pending.append(('Indicators',p['rows'],p['columns']))
                for label,rows,columns in pending:
                    for col in range(1,34-columns):
                        cells={(rr,cc) for rr in range(1,rows+1) for cc in range(col,col+columns)}
                        if not used&cells:
                            reserve(label,{'row':1,'column':col},rows,columns); break
                    else: raise RegistryError(f'{label}: no available layout position')
            props={}
            for cid, entries in s['passive_ports'].items():
                require(cid in s['clusters'] and out['clusters'][cid]['used_for']!='switch','Invalid passive cluster reference')
                c=out['clusters'][cid]
                require(not set(mapping(entries,'Passive coordinates'))-set(c['ports']),'Invalid passive coordinate')
                props[cid]={key:passive_properties(v) for key,v in entries.items()}
            for cid in s['clusters']:
                c=out['clusters'][cid]
                if c['used_for']!='switch':
                    props[cid]={key:props.get(cid,{}).get(key,dict(PASSIVE_DEFAULTS)) for key in c['ports']}
            s['passive_ports']=props
        return out

    def suggest_color(self, vlans):
        used={v['color'] for v in vlans}
        return next((c for c in self.palette if c not in used),None)

    def dependencies(self, data, sid, removed):
        # There are no hardcoded per-port VLAN IDs in this registry. Actual VLAN
        # membership is sensor-driven and cannot be rewritten by this integration.
        result=[]
        for cid in data['switches'][sid]['clusters']:
            for coord,port in data['clusters'][cid]['ports'].items():
                for field in ('pvid','tagged_vlans','untagged_vlans','primary_vlan','secondary_vlans'):
                    binding=port.get('sensors',{}).get(field)
                    if binding:
                        result.append({'port':f'{cid}:{coord}','field':field,'binding':binding})
        return {'removed_ids':sorted(removed),'sensor_dependencies':result,
                'warning':'Removing a visualization VLAN may change colors/names for sensor-reported VLANs. Unmapped VLANs use VLAN 1 color. Physical VLANs and sensor data are not modified.'}

    def apply(self, current, action, payload):
        """Return candidate data and result metadata; never mutate current."""
        data=copy.deepcopy(current); p=mapping(payload,'payload'); meta={}
        if action in ('create_switch','create_cluster'):
            only(p,['id','config'],'Create')
            group='switches' if action=='create_switch' else 'clusters'
            ident=identifier(p['id']) if p.get('id') else self.id_for(data,'sid' if group=='switches' else 'cid')
            require(ident not in data['switches'] and ident not in data['clusters'],f'Duplicate ID {ident}')
            cfg=copy.deepcopy(p.get('config',{}))
            if group=='switches':
                data[group][ident]=self.normalize_switch(cfg)
            else:
                c=self.normalize_cluster(cfg); data[group][ident]=c
                if c['switch_id']:
                    require(c['switch_id'] in data['switches'],'Unknown switch')
                    data['switches'][c['switch_id']]['clusters'].append(ident)
            meta['id']=ident
        elif action in ('update_cluster','update_switch'):
            only(p,['id','new_id','patch'],'Update')
            group='clusters' if action=='update_cluster' else 'switches'
            old=identifier(p.get('id')); require(old in data[group],f'Unknown ID {old}')
            new=identifier(p.get('new_id',old))
            require(new==old or (new not in data['clusters'] and new not in data['switches']),f'Duplicate ID {new}')
            cfg=data[group][old]; patch=copy.deepcopy(mapping(p.get('patch',{}),'patch'))
            if group=='clusters':
                previous_switch=cfg['switch_id']; old_ports=copy.deepcopy(cfg['ports']); moved_props={}
                port_patch=patch.pop('ports',{})
                cfg.update(patch)
                # Validate dimensions before computing coordinates.
                integer(cfg['rows'],1,2,'rows'); integer(cfg['columns'],1,max_columns(cfg),'columns')
                if isinstance(cfg.get('empty_positions'),list) and 'empty_positions' not in patch:
                    cfg['empty_positions']=[k for k in cfg['empty_positions'] if k in {f'R{r:02}C{col:02}' for r in range(1,cfg['rows']+1) for col in range(1,cfg['columns']+1)}]
                valid=set(coordinates(cfg)); require(not set(mapping(port_patch,'ports'))-valid,'Port coordinates outside new dimensions')
                cfg['ports']={k:old_ports.get(k,self.blank_port()) for k in coordinates(cfg)}
                for coord, change in port_patch.items():
                    only(change,['description','sensors','connector','orientation'],'Port patch')
                    for k in ('connector','orientation'):
                        if k in change: cfg['ports'][coord][k]=change[k]
                    if 'description' in change: cfg['ports'][coord]['description']=change['description']
                    if 'sensors' in change: cfg['ports'][coord].setdefault('sensors',{}).update(mapping(change['sensors'],'Sensors'))
                cfg=self.normalize_cluster(cfg)
                for sid,s in data['switches'].items():
                    if old in s['clusters']:
                        previous_props=s['passive_ports'].pop(old,{})
                        if sid!=cfg['switch_id']: moved_props=previous_props
                        if sid==cfg['switch_id'] and cfg['used_for']!='switch':
                            s['passive_ports'][new]={k:v for k,v in previous_props.items() if k in cfg['ports']}
                        if sid==cfg['switch_id']:
                            s['clusters']=[new if x==old else x for x in s['clusters']]
                            if old in s['cluster_positions']:
                                s['cluster_positions'][new]=s['cluster_positions'].pop(old)
                        else:
                            s['clusters'].remove(old); s['cluster_positions'].pop(old,None)
                if cfg['switch_id'] and cfg['switch_id']!=previous_switch:
                    require(cfg['switch_id'] in data['switches'],'Unknown switch')
                    data['switches'][cfg['switch_id']]['clusters'].append(new)
                    if cfg['used_for']!='switch': data['switches'][cfg['switch_id']]['passive_ports'][new]={k:v for k,v in moved_props.items() if k in cfg['ports']}
            else:
                require(not {'vlans','clusters','passive_ports'} & set(patch),'Use VLAN save or cluster association operations')
                cfg.update(patch); cfg=self.normalize_switch(cfg)
                for cluster in data['clusters'].values():
                    if cluster['switch_id']==old: cluster['switch_id']=new
            del data[group][old]; data[group][new]=cfg; meta['id']=new
        elif action in ('delete_cluster','delete_switch'):
            only(p,['id'],'Delete')
            ident=identifier(p.get('id')); group='clusters' if action=='delete_cluster' else 'switches'
            require(ident in data[group],f'Unknown ID {ident}')
            if group=='switches':
                require(not data[group][ident]['clusters'],'Detach clusters before deleting switch')
            else:
                sid=data[group][ident]['switch_id']
                if sid:
                    data['switches'][sid]['passive_ports'].pop(ident,None); data['switches'][sid]['clusters'].remove(ident); data['switches'][sid]['cluster_positions'].pop(ident,None)
            del data[group][ident]
        elif action=='save_passive_port':
            only(p,['switch_id','cluster_id','position','properties'],'Passive port save')
            sid=identifier(p.get('switch_id')); cid=identifier(p.get('cluster_id'))
            require(sid in data['switches'],'Unknown device')
            sw=data['switches'][sid]
            require(cid in sw['clusters'] and data['clusters'][cid]['used_for']!='switch','Not a passive cluster of this device')
            require(p.get('position') in data['clusters'][cid]['ports'],'Invalid port position')
            sw['passive_ports'].setdefault(cid,{})[p['position']]=passive_properties(p['properties'])
        elif action in ('save_vlans','preview_vlans'):
            only(p,['switch_id','vlans','confirmed','assign_vlan_colors'],'VLAN save')
            sid=identifier(p.get('switch_id')); require(sid in data['switches'],'Unknown switch')
            s=data['switches'][sid]; require(s['used_for']=='switch','VLAN configuration is switch-only'); old=s['vlans']; old_by_id={v['id']:v for v in old}
            enabled=boolean(p.get('assign_vlan_colors',s['assign_vlan_colors']),'assign_vlan_colors')
            rows=p.get('vlans'); require(isinstance(rows,list),'vlans must be a list')
            incoming=[]; used_orig=set()
            for row in rows:
                only(row,['id','name','color','original_id'],'VLAN row')
                original=row.get('original_id',row.get('id'))
                if original not in ('',None):
                    integer(original,1,4094,'original_id')
                    require(original not in used_orig,'Duplicate original VLAN ID'); used_orig.add(original)
                vid=row.get('id')
                if vid in ('',None):
                    require(original!=1,'VLAN 1 cannot be deleted'); continue
                integer(vid,1,4094,'VLAN ID')
                require(original!=1 or vid==1,'VLAN 1 cannot be renumbered')
                previous=old_by_id.get(original)
                if not enabled:
                    hexval=previous['color'] if previous else None
                else:
                    hexval=row.get('color') or None
                incoming.append({'id':vid,'name':row.get('name',''),'color':hexval})
            # Allocate unused palette suggestions after reserving explicit colors.
            assigned=[{'color':color(v['color'])} for v in incoming if v['color'] is not None]
            for v in incoming:
                if v['color'] is None:
                    v['color']=self.suggest_color(assigned); require(v['color'] is not None,'No unused suggested color'); assigned.append(v)
            vlans=self.normalize_vlans(incoming)
            removed=set(old_by_id)-{v['id'] for v in vlans}
            if removed:
                meta.update(self.dependencies(data,sid,removed))
                meta['confirmation_required']=True
                if action=='save_vlans': require(p.get('confirmed') is True,'Deletion/renumbering requires confirmation; preview first')
            s['vlans']=vlans; s['assign_vlan_colors']=enabled
            if action=='preview_vlans':
                return current,meta|{'vlans':vlans,'assign_vlan_colors':enabled}
        else:
            raise RegistryError(f'Unknown action {action}')
        return self.normalize(data),meta

    def merge_yaml(self, current, document):
        """Apply explicit YAML declarations atomically; omission never deletes records."""
        only(document,['switches','clusters'],'YAML configuration')
        data=copy.deepcopy(current)
        switches=mapping(document.get('switches',{}),'switches')
        clusters=mapping(document.get('clusters',{}),'clusters')
        for sid, raw in switches.items():
            identifier(sid); cfg=copy.deepcopy(mapping(raw,'Switch'))
            refs=cfg.pop('clusters',None)
            positions=cfg.pop('cluster_positions',None)
            if sid in data['switches']:
                if 'vlans' in cfg:
                    require(self.normalize_vlans(cfg.pop('vlans'))==data['switches'][sid]['vlans'], 'Use VLAN Setup to change existing VLANs')
                data,_=self.apply(data,'update_switch',{'id':sid,'patch':cfg})
            else:
                data,_=self.apply(data,'create_switch',{'id':sid,'config':cfg})
            # Validate declared refs/positions after cluster operations.
        for cid, raw in clusters.items():
            identifier(cid); cfg=copy.deepcopy(mapping(raw,'Cluster'))
            data,_=self.apply(data,'update_cluster' if cid in data['clusters'] else 'create_cluster',
                {'id':cid,('patch' if cid in data['clusters'] else 'config'):cfg})
        for sid, raw in switches.items():
            if 'clusters' in raw:
                refs=raw['clusters']; require(isinstance(refs,list),'clusters must be a list')
                require(len(refs)==len(set(refs)) and set(refs)==set(data['switches'][sid]['clusters']), f'{sid}: declared clusters must match their switch_id associations')
                data['switches'][sid]['clusters']=refs.copy()
            if 'cluster_positions' in raw:
                data['switches'][sid]['cluster_positions']=copy.deepcopy(raw['cluster_positions'])
        return self.normalize(data)

    def merge_updates(self, current, document):
        """Apply explicit, guarded patches to existing IDs only; all or nothing."""
        only(document,['clusters','switches'],'Registry updates')
        data=copy.deepcopy(current)
        for group,action in [('clusters','update_cluster'),('switches','update_switch')]:
            for ident,entry in mapping(document.get(group,{}),group).items():
                identifier(ident)
                require(ident in data[group],f'Update target does not exist: {ident}')
                only(entry,['expect','patch','if_unconfigured'],'Registry update')
                existing=data[group][ident]
                for key,value in mapping(entry.get('expect',{}),'Expected settings').items():
                    require(key in existing and existing[key]==value,f'{ident}: unexpected {key}; update rejected')
                patch=copy.deepcopy(mapping(entry.get('patch',{}),'Update patch'))
                for key,value in mapping(entry.get('if_unconfigured',{}),'Optional settings').items():
                    require(key not in patch,'Duplicate update setting')
                    if existing.get(key) is None: patch[key]=copy.deepcopy(value)
                if patch: data,_=self.apply(data,action,{'id':ident,'patch':patch})
        return self.normalize(data)

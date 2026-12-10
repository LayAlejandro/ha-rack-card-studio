"""Portable, privacy-filtered Unit bundles with transaction-local dependency aliases.

Export uses an explicit allowlist, never a search-and-replace over arbitrary
user text. Import is an administrator action and validates a closed dependency
bundle before the ordinary atomic registry transaction creates any records.
"""
from copy import deepcopy
import re
import yaml
from .catalog import lookup
from .identifiers import parse_id
from .references import slots
from .validation import require, validate_name

PREFIXES = {'ethernet_ports':'port', 'clusters':'cluster', 'panels':'panel', 'units':'unit'}
LABELS = {'ethernet_ports':'Port', 'clusters':'Cluster', 'panels':'Panel', 'units':'Unit'}
# Only schema-constrained enum, numeric, boolean and color fields are copied.
FIELDS = {
    'ethernet_ports': {'port_type','jack_mode','alternate_mode','default_colors','blink_enabled','blink_timing'},
    'clusters': {'cluster_type','port_type','rows','columns','start_port','step','numbering','top_graphic','bottom_graphic','show_port_numbers','port_number_digits','show_description','top_row_order','bottom_row_order','show_border','border_color','border_width','border_radius','padding_inside','padding_outside','padding_between_ports','background_color','empty_positions','staggering'},
    'panels': {'panel_type','unit_size','width','show_border','border_color','border_width','border_radius','padding_inside','padding_outside','background_color'},
    'units': {'unit_type','unit_size','bg_color','ear_color','face_color','rack_ears','screw_pairs','show_border','border_color','border_width','border_radius','padding_inside','padding_outside','shelf_thickness','blank_style','ridge_thickness','cable_manager_style','highlight_color','notch_color','handle_color','eject_color','lock_color','strap_color'},
}
ZONE_FIELDS = {'color','percentage','background','steps','alternate_steps','cycles','alternate_cycles','rate','alternate_color'}
PORT_FIELDS = {'outline','bg','connector','orientation'}
MEDIA_FIELDS = {'fit','horizontal_alignment','vertical_alignment','autoplay','loop','muted','controls'}


def export_unit(state, schemas, identifier):
    root = parse_id(schemas.common, identifier)
    require(root.category == 'units' and root.number > 0, 'A Unit ID is required')
    aliases = {}
    items = []
    counts = {cat:0 for cat in PREFIXES}

    def visit(ident):
        parsed = parse_id(schemas.common, ident)
        cat, tc = parsed.category, parsed.type_code
        if parsed.number == 0:
            require(cat == 'ethernet_ports', 'Unexpected generic dependency')
            return ident
        if ident in aliases:
            return '@' + aliases[ident]
        original = lookup(state, schemas.common, ident)
        counts[cat] += 1
        number = counts[cat]
        alias = f'{PREFIXES[cat]}_{number}'
        aliases[ident] = alias
        record = {k:deepcopy(v) for k,v in original.items() if k in FIELDS[cat]}
        record[schemas.common['categories'][cat]['name_field']] = f'Shared {LABELS[cat]} {number}'
        if cat == 'ethernet_ports':
            record['zone_overrides'] = {zone:{k:deepcopy(v) for k,v in values.items() if k in ZONE_FIELDS}
                                        for zone,values in original.get('zone_overrides',{}).items()}
        elif cat == 'clusters':
            record['ports'] = {}
            for position, old in original['ports'].items():
                port = {k:deepcopy(v) for k,v in old.items() if k in PORT_FIELDS}
                if 'port_id' in old:
                    port['port_id'] = visit(old['port_id'])
                record['ports'][position] = port
        elif cat == 'panels':
            record['components'] = []
            for old in original['components']:
                component = {k:old[k] for k in ('x','y','width','height')}
                if tc == 'table':
                    component['html'] = '<table><tr><td> </td></tr></table>'
                elif tc == 'card':
                    component['config'] = {'type':'markdown','content':' '}
                else:
                    component.update({k:deepcopy(v) for k,v in old.items() if k in MEDIA_FIELDS})
                    component.update(source='/local/rackcardstudio-placeholder.svg', media_type='image')
                record['components'].append(component)
        elif cat == 'units':
            for group, field in [('clusters','cluster_id'),('panels','panel_id')]:
                if group in original:
                    record[group] = [{field:visit(old[field]), 'horizontal_offset':old['horizontal_offset'],
                                      'vertical_offset':old['vertical_offset']} for old in original[group]]
        items.append({'category':cat,'type':tc,'alias':alias,'record':record})
        return '@' + alias

    visit(identifier)
    validate_bundle(items, schemas)
    text = yaml.safe_dump(items,sort_keys=False,allow_unicode=True)
    require(len(text.encode('utf-8')) <= 1024*1024, 'Portable YAML exceeds 1 MiB')
    return {'revision':state['revision'], 'yaml':text}


def validate_bundle(items, schemas):
    require(type(items) is list and 1 <= len(items) <= 1000, 'Portable bundle must contain 1 to 1000 items')
    aliases = {}
    for item in items:
        require(type(item) is dict and set(item) == {'category','type','alias','record'}, 'Every portable item requires category, type, alias and record')
        cat, tc, alias = item['category'], item['type'], item['alias']
        require(type(cat) is str and cat in PREFIXES, 'Portable bundle contains unsupported category')
        require(type(alias) is str and re.fullmatch(r'[a-z][a-z0-9_]{0,63}',alias) and alias not in aliases, 'Invalid or duplicate bundle alias')
        require(type(item['record']) is dict, 'Portable record must be a mapping')
        schemas.rule(cat, tc)
        aliases[alias] = item
    roots = [a for a,i in aliases.items() if i['category']=='units']
    require(len(roots)==1, 'Portable bundle must contain exactly one Unit')
    reachable = set()
    def walk(alias):
        if alias in reachable:return
        reachable.add(alias)
        item = aliases[alias]
        record = item['record']
        require(record.get('parent_unit_id') is None, 'Portable parent IDs are derived from Unit placements')
        for ref, container, key in slots(record, schemas.rule(item['category'],item['type'])):
            target = container[key]
            if target is None and ref.get('nullable'):continue
            if type(target) is str and target.startswith('@'):
                a = target[1:]
                require(a in aliases and aliases[a]['category']==ref['category'], 'Invalid portable dependency')
                walk(a)
            else:
                require(ref.get('allow_generic') and target in ('epc_rj45_0','epc_sfp_0'), 'Portable dependencies must be local aliases or generic Ethernet ports')
    walk(roots[0])
    require(reachable == set(aliases), 'Bundle contains unreferenced definitions')


def unique_import_name(record, category, identifier, state, common):
    name_field = common['categories'][category]['name_field']
    value = validate_name(record.get(name_field), common)
    names = {r[name_field].casefold() for r in state['components'][category].values()}
    # Preserve a shared definition's generic name on first import; subsequent
    # imports get a deterministic suffix without altering IDs or dependencies.
    if value.casefold() in names:
        counter = parse_id(common, identifier).number
        while True:
            suffix = f' {counter}'
            candidate = value[:32-len(suffix)].rstrip() + suffix
            if candidate.casefold() not in names:
                value = candidate
                break
            counter += 1
    record[name_field] = value

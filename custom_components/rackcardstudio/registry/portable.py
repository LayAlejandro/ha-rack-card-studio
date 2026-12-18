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
from .messages import message

PREFIXES = {'ethernet_ports':'port', 'clusters':'cluster', 'panels':'panel', 'units':'unit'}
LABELS = {'ethernet_ports':'Port', 'clusters':'Cluster', 'panels':'Panel', 'units':'Unit'}
# Only schema-constrained enum, numeric, boolean and color fields are copied.
# Entity bindings and private device associations are removed structurally. Authored
# text, CSS, scripts and media references may contain private information: review them.
PRIVATE_KEYS={'entity','entities','entity_id','device_id','area_id','config_entry_id','person_id','status_maps','fault_rules','bindings','token','password','api_key','access_token'}

def scrub(value):
    if isinstance(value,list):return [scrub(v) for v in value]
    if not isinstance(value,dict):return deepcopy(value)
    result={}
    for k,v in value.items():
        if k in PRIVATE_KEYS or k.endswith(('_entity','_entities')):continue
        field=k.split('_',5)[-1] if k.startswith('alternate_state_') else k
        result[k]=deepcopy(v) if field in ('colors','default_colors') else scrub(v)
    return result


def export_unit(state,schemas,identifier):
    require(parse_id(schemas.common,identifier).category=='units',message('registry_a_unit_id_is_required'))
    return export_component(state,schemas,identifier)


def export_component(state,schemas,identifier):
    root=parse_id(schemas.common,identifier)
    require(root.category in ('units','clusters','panels') and root.number>0,'Portable export requires a Panel, Cluster or Unit')
    aliases={};items=[];counts={cat:0 for cat in PREFIXES}
    def visit(ident):
        parsed=parse_id(schemas.common,ident);cat,tc=parsed.category,parsed.type_code
        if parsed.number==0:return ident
        if ident in aliases:return '@'+aliases[ident]
        original=deepcopy(lookup(state,schemas.common,ident));counts[cat]+=1
        alias=f'{PREFIXES[cat]}_{counts[cat]}';aliases[ident]=alias
        name_field=schemas.common['categories'][cat]['name_field'];original[name_field]=f'Shared {LABELS[cat]} {counts[cat]}'
        for key in (schemas.common['categories'][cat]['id_field'],'parent_unit_id','layout_width','layout_height','description'):
            original.pop(key,None)
        if cat=='units':original.pop('vlans',None)
        if cat=='clusters':
            for port in original['ports'].values():
                port.pop('description',None);port.pop('information',None)
        for ref,container,key in slots(original,schemas.rule(cat,tc)):
            if container[key] is not None:container[key]=visit(container[key])
        record=scrub(original)
        items.append({'category':cat,'type':tc,'alias':alias,'record':record})
        return '@'+alias
    visit(identifier);validate_bundle(items,schemas)
    text=yaml.safe_dump(items,sort_keys=False,allow_unicode=True)
    require(len(text.encode('utf-8'))<=1024*1024,message('registry_portable_yaml_exceeds_1_mib'))
    return {'revision':state['revision'],'yaml':text,'review_required':True}


def validate_bundle(items, schemas, unit_only=False):
    require(type(items) is list and 1<=len(items)<=1000,message('registry_portable_bundle_must_contain_1_to_1000_items'))
    aliases={}
    for item in items:
        require(type(item) is dict and set(item)=={'category','type','alias','record'},message('registry_every_portable_item_requires_category_type_alias_and_record'))
        cat,tc,alias=item['category'],item['type'],item['alias']
        require(type(cat) is str and cat in PREFIXES,message('registry_portable_bundle_contains_unsupported_category'))
        require(type(alias) is str and re.fullmatch(r'[a-z][a-z0-9_]{0,63}',alias) and alias not in aliases,message('registry_invalid_or_duplicate_bundle_alias'))
        require(type(item['record']) is dict,message('registry_portable_record_must_be_a_mapping'))
        schemas.rule(cat,tc);aliases[alias]=item
    edges={a:set() for a in aliases};referenced=set()
    for alias,item in aliases.items():
        record=item['record'];require(record.get('parent_unit_id') is None,message('registry_portable_parent_ids_are_derived_from_unit_placements'))
        for ref,container,key in slots(record,schemas.rule(item['category'],item['type'])):
            target=container[key]
            if target is None and ref.get('nullable'):continue
            if type(target) is str and target.startswith('@'):
                a=target[1:];require(a in aliases and aliases[a]['category']==ref['category'],message('registry_invalid_portable_dependency'))
                edges[alias].add(a);referenced.add(a)
            else:require(ref.get('allow_generic') and target in ('epc_rj45_0','epc_sfp_0'),message('registry_portable_dependencies_must_be_local_aliases_or_generic_ethernet_ports'))
    roots=set(aliases)-referenced;require(len(roots)==1,'Portable bundle requires one root component')
    root=next(iter(roots));require(aliases[root]['category'] in (('units',) if unit_only else ('units','clusters','panels')),'Invalid portable root')
    visited=set();active=set()
    def walk(a):
        require(a not in active,'Circular portable dependencies')
        if a in visited:return
        active.add(a)
        for b in edges[a]:walk(b)
        active.remove(a);visited.add(a)
    walk(root);require(visited==set(aliases),message('registry_bundle_contains_unreferenced_definitions'))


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

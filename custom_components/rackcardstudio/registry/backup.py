"""Complete definition backups; assets are references, not filesystem copies."""
from copy import deepcopy
import yaml
import json
from .catalog import lookup
from .identifiers import parse_id
from .references import slots
from .validation import require


def backup_items(state,schemas,identifier=None):
    result=[];seen=set()
    def visit(ident):
        identity=parse_id(schemas.common,ident)
        if identity.number==0 or ident in seen:return
        seen.add(ident)
        record=deepcopy(lookup(state,schemas.common,ident))
        for ref,container,key in slots(record,schemas.rule(identity.category,identity.type_code)):
            target=container[key]
            # Parent ownership is derived; do not pull unrelated ancestor Units into a backup.
            if target is not None and key!='parent_unit_id':visit(target)
        if 'parent_unit_id' in record:record['parent_unit_id']=None
        result.append({'id':ident,'record':record})
    if identifier is not None:visit(identifier)
    else:
        for records in state['components'].values():
            for ident in records:visit(ident)
    return result


def export_backup(state,schemas,identifier=None):
    items=backup_items(state,schemas,identifier)
    text=yaml.safe_dump(items,sort_keys=False,allow_unicode=True)
    encoded = json.dumps({'operation':'restore_backup','items':items,'expected_revision':None}, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
    require(max(len(text.encode('utf-8')),len(encoded))<=1024*1024,'Backup exceeds the 1 MiB action limit; export a smaller component')
    return {'revision':state['revision'],'yaml':text}


def restore(state,schemas,items):
    from .validation import validate_json_value
    seen=set();results=[]
    for item in items:
        require(type(item) is dict and set(item)=={'id','record'},'Backup items require id and record')
        ident=item['id'];identity=parse_id(schemas.common,ident);cat=identity.category
        require(identity.number>0 and ident not in seen,'Invalid or duplicate backup identity')
        seen.add(ident)
        require(not any(parse_id(schemas.common,old).number==identity.number for old in state['components'][cat]),f'Backup identity already exists: {ident}')
        record=deepcopy(item['record']);field=schemas.common['categories'][cat]['id_field']
        require(type(record) is dict and record.pop(field,None)==ident,'Backup record ID mismatch')
        validate_json_value(record)
        state['components'][cat][ident]=schemas.normalize(state,cat,identity.type_code,ident,record)
        state['counters'][cat]=max(state['counters'][cat],identity.number)
        results.append({'id':ident})
    return results

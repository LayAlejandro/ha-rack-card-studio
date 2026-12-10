"""Only schema-declared references are inspected or rewritten."""
from .identifiers import parse_id
from .catalog import lookup
from .validation import require
from .messages import message

def locations(obj, path):
    """Yield (container, key) for literal path segments and '*' value wildcards."""
    require(type(path) is list and path and all(type(p) is str for p in path), message('registry_invalid_reference_path'))
    head, *tail = path
    if type(obj) is dict:
        keys = list(obj) if head == '*' else ([head] if head in obj else [])
    elif type(obj) is list:
        require(head == '*', message('registry_array_reference_path_requires_wildcard'))
        keys = range(len(obj))
    else:
        raise ValueError('Reference path traverses a scalar')
    for key in keys:
        if tail:
            yield from locations(obj[key], tail)
        else:
            yield obj, key

def slots(record, rule):
    for ref in rule.get('references', []):
        for container, key in locations(record, ref['path']):
            yield ref, container, key

def all_slots(state, schemas):
    for category, records in state['components'].items():
        for identifier, record in records.items():
            ident = parse_id(schemas.common, identifier)
            rule = schemas.rule(category, ident.type_code)
            for ref, obj, key in slots(record, rule):
                yield identifier, ref, obj, key

def rewrite(state, schemas, old_id, new_id):
    for _, _, obj, key in all_slots(state, schemas):
        if obj[key] == old_id:
            obj[key] = new_id

def resolve_aliases(record, rule, aliases):
    for _, obj, key in slots(record, rule):
        value = obj[key]
        if type(value) is str and value.startswith('@'):
            require(value[1:] in aliases, message('registry_unknown_import_alias_value', p1=value))
            obj[key] = aliases[value[1:]]

def validate_references(state, schemas):
    seen = set()
    for owner, ref, obj, key in all_slots(state, schemas):
        target = obj[key]
        if target is None and ref.get('nullable', False):
            continue
        ident = parse_id(schemas.common, target)
        require(ident.category == ref['category'], message('registry_value_incompatible_reference_category_for_value', p1=owner, p2=target))
        require('types' not in ref or ident.type_code in ref['types'], message('registry_value_incompatible_reference_type_for_value', p1=owner, p2=target))
        require(ident.number != 0 or ref.get('allow_generic', False), message('registry_value_generic_reference_not_permitted', p1=owner))
        require(target != owner or ref.get('allow_self', False), message('registry_value_self_reference_not_permitted', p1=owner))
        lookup(state, schemas.common, target)
        if ref.get('unique', False) and ident.number != 0:
            pair = (owner, ref.get('unique_group', tuple(ref['path'])), target)
            require(pair not in seen, message('registry_value_duplicate_reference_to_value', p1=owner, p2=target))
            seen.add(pair)

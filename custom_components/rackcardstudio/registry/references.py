"""Only schema-declared references are inspected or rewritten."""
from .identifiers import parse_id
from .catalog import lookup
from .validation import require

def locations(obj, path):
    """Yield (container, key) for literal path segments and '*' value wildcards."""
    require(type(path) is list and path and all(type(p) is str for p in path), 'Invalid reference path')
    head, *tail = path
    if type(obj) is dict:
        keys = list(obj) if head == '*' else ([head] if head in obj else [])
    elif type(obj) is list:
        require(head == '*', 'Array reference path requires wildcard')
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
            require(value[1:] in aliases, f'Unknown import alias: {value}')
            obj[key] = aliases[value[1:]]

def validate_references(state, schemas):
    seen = set()
    for owner, ref, obj, key in all_slots(state, schemas):
        target = obj[key]
        if target is None and ref.get('nullable', False):
            continue
        ident = parse_id(schemas.common, target)
        require(ident.category == ref['category'], f'{owner}: incompatible reference category for {target}')
        require('types' not in ref or ident.type_code in ref['types'], f'{owner}: incompatible reference type for {target}')
        require(ident.number != 0 or ref.get('allow_generic', False), f'{owner}: generic reference not permitted')
        require(target != owner or ref.get('allow_self', False), f'{owner}: self-reference not permitted')
        lookup(state, schemas.common, target)
        if ref.get('unique', False) and ident.number != 0:
            pair = (owner, ref.get('unique_group', tuple(ref['path'])), target)
            require(pair not in seen, f'{owner}: duplicate reference to {target}')
            seen.add(pair)

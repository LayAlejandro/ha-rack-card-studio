"""Filtered, isolated views of custom and built-in definitions."""
from copy import deepcopy
from .identifiers import build_id, parse_id, category_rules
from .validation import require
from .messages import message

def generic_records(schema, category):
    rules = category_rules(schema, category)
    return {build_id(schema, category, t, 0): {
        rules['id_field']: build_id(schema, category, t, 0),
        rules['name_field']: name,
        **({rules['type_field']: t} if 'type_field' in rules else {})}
        for t, name in zip(rules['generic_types'], rules.get('reserved_names', []), strict=True)}

def lookup(state, schema, identifier):
    identity = parse_id(schema, identifier)
    records = generic_records(schema, identity.category) if identity.number == 0 else state['components'][identity.category]
    require(identifier in records, message('registry_unknown_component_id_value', p1=identifier))
    return records[identifier]

def query(state, schema, *, category=None, type_code=None, identifier=None, include_generic=True):
    require(type(include_generic) is bool, message('registry_include_generic_must_be_boolean'))
    if category is not None:
        category_rules(schema, category)
    if type_code is not None:
        require(category is not None, message('registry_a_type_filter_requires_a_category'))
        require(type_code in schema['categories'][category]['types'], message('registry_unknown_type_filter'))
    if identifier is not None:
        ident = parse_id(schema, identifier)
        require(category is None or category == ident.category, message('registry_id_category_filter_mismatch'))
        require(type_code is None or type_code == ident.type_code, message('registry_id_type_filter_mismatch'))
        require(include_generic or ident.number != 0, message('registry_generic_definitions_excluded'))
        return {'revision': state['revision'], 'components': {ident.category: [deepcopy(lookup(state, schema, identifier))]}}
    result = {}
    for cat in ([category] if category is not None else schema['categories']):
        records = dict(state['components'][cat])
        if include_generic:
            records.update(generic_records(schema, cat))
        ids = sorted(records, key=lambda key: (parse_id(schema, key).number, key))
        result[cat] = [deepcopy(records[k]) for k in ids if type_code is None or parse_id(schema,k).type_code == type_code]
    return {'revision': state['revision'], 'components': result}

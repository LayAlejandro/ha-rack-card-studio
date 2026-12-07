"""Discover component schemas; share the Stage 1 field validator."""
from pathlib import Path
from .identifiers import category_rules
from .validation import decode_json, require, validate_fields, validate_unique_name

class ComponentSchemas:
    def __init__(self, common, definitions=None, validators=None):
        self.common = common
        self.validators = validators or {}
        if definitions is None:
            root = Path(__file__).resolve().parents[1] / 'schemas'
            definitions = {c: decode_json((root / (c + '.json')).read_text(encoding='utf-8'))
                           for c in common['categories'] if (root / (c + '.json')).is_file()}
        self.definitions = definitions
        for category in definitions:
            category_rules(common, category)

    def rule(self, category, type_code):
        rules = category_rules(self.common, category)
        require(type_code in rules['types'], f'Unknown type: {category}/{type_code}')
        require(category in self.definitions, f'No installed component schema for {category}')
        definition = self.definitions[category]
        require(type_code in definition['types'], f'No installed schema for {category}/{type_code}')
        rule = definition['types'][type_code]
        shared = definition.get('shared')
        if shared is None:
            return rule
        # Common fields are declared once per category; type fields replace whole
        # property rules. Existing fully specified type schemas work unchanged.
        return {**shared, **rule, 'properties': {**shared.get('properties', {}),
                                                **rule.get('properties', {})}}

    def type_field(self, category):
        return self.common['categories'][category].get('type_field', self.definitions.get(category, {}).get('type_field'))

    def normalize(self, state, category, type_code, identifier, record, exclude_id=None):
        rule = self.rule(category, type_code)
        common = self.common['categories'][category]
        id_field, name_field = common['id_field'], common['name_field']
        require(type(record) is dict, 'record must be a mapping')
        require(id_field not in record, f'{id_field} is assigned by the registry')
        data = dict(record)
        tf = self.type_field(category)
        if tf:
            require(tf not in data or data[tf] == type_code, f'{tf} conflicts with type')
            data[tf] = type_code
        result = validate_fields(data, rule, self.common)
        require(name_field in result, f'Missing {name_field}')
        result[name_field] = validate_unique_name(result[name_field], state['components'][category],
                                                  name_field, self.common, exclude_id)
        result[id_field] = identifier
        validator = self.validators.get(category)
        if validator:
            validator(result, type_code, self.common)
        return result

"""Transactional registry operations, shared by every component category."""
from copy import deepcopy
import hashlib
import json
import re

from .catalog import query
from .identifiers import allocate_id, parse_id, retype_id, category_rules
from .references import resolve_aliases, rewrite, validate_references
from .schemas import ComponentSchemas
from .validation import require, validate_json_value
from .messages import message

_MUTATIONS = {'create', 'import', 'import_unit', 'import_component', 'restore_backup', 'update', 'replace', 'delete'}
_TOKEN = re.compile(r'[A-Za-z0-9_-]{1,128}', re.ASCII)
_ALIAS = re.compile(r'[a-z][a-z0-9_]{0,63}', re.ASCII)

class RegistryOperations:
    def __init__(self, store, schemas=None):
        self.store = store
        self.schema = store.schema
        self.schemas = schemas if schemas is not None else ComponentSchemas(self.schema)

    def query(self, **filters):
        return query(self.store.read(), self.schema, **filters)

    def export(self, **filters):
        import yaml
        filters.setdefault('include_generic', False)
        snapshot = self.query(**filters)
        return {'revision': snapshot['revision'], 'yaml': yaml.safe_dump(snapshot, allow_unicode=True, sort_keys=False)}

    def export_unit(self, identifier):
        from .portable import export_unit
        return export_unit(self.store.read(), self.schemas, identifier)

    def export_component(self, identifier):
        from .portable import export_component
        return export_component(self.store.read(),self.schemas,identifier)

    def backup(self, identifier=None):
        from .backup import export_backup
        return export_backup(self.store.read(),self.schemas,identifier)

    def execute(self, operation, *, request_id, items, expected_revision=None):
        require(operation in _MUTATIONS, message('registry_unknown_mutation'))
        require(type(request_id) is str and _TOKEN.fullmatch(request_id) is not None, message('registry_invalid_request_id'))
        require(type(items) is list and bool(items), message('registry_items_must_contain_1_to_1000_records'))
        require(operation == "restore_backup" or len(items) <= 1000, message('registry_items_must_contain_1_to_1000_records'))
        require(expected_revision is None or (type(expected_revision) is int and expected_revision >= 0),
                message('registry_expected_revision_must_be_a_nonnegative_integer'))
        validate_json_value(items)
        items = deepcopy(items)
        encoded = json.dumps({'operation':operation, 'items':items, 'expected_revision':expected_revision},
                             ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
        require(len(encoded) <= 1024*1024, message('registry_request_exceeds_1_mib'))
        digest = hashlib.sha256(encoded).hexdigest()
        def mutate(state):
            ledger = state.setdefault('requests', {})
            if request_id in ledger:
                receipt = ledger[request_id]
                require(receipt['digest'] == digest, message('registry_request_id_already_used_for_different_input'))
                return {**receipt['result'], 'replayed': True}
            require(expected_revision is None or expected_revision == state['revision'], message('registry_registry_revision_conflict'))
            if operation in ('import_unit','import_component'):
                from .portable import validate_bundle
                validate_bundle(items, self.schemas, unit_only=operation=='import_unit')
            if operation in ('create', 'import', 'import_unit','import_component'):
                results = self._create(state, items, portable=operation in ('import_unit','import_component'))
            elif operation == 'restore_backup':
                from .backup import restore
                results = restore(state,self.schemas,items)
            else:
                results = [self._edit(state, operation, item) for item in items]
            from .unit_rules import validate_layouts as validate_units
            from .rack_rules import validate_layouts as validate_racks
            explicit_parents = {}
            for item, result in zip(items, results):
                if operation!='restore_backup' and 'parent_unit_id' in item.get('record', {}):
                    ident = parse_id(self.schema, result['id'])
                    explicit_parents[result['id']] = state['components'][ident.category][result['id']]['parent_unit_id']
            validate_units(state, self.schemas, explicit_parents)
            validate_references(state, self.schemas)
            validate_racks(state, self.schemas)
            # Retyping can change references in otherwise untouched records.
            # Validate their complete payloads as well as the reference targets.
            for category, records in state['components'].items():
                id_field = self.schema['categories'][category]['id_field']
                for identifier, record in records.items():
                    identity = parse_id(self.schema, identifier)
                    payload = {k: v for k, v in record.items() if k != id_field}
                    normalized = self.schemas.normalize(state, category, identity.type_code,
                                                        identifier, payload, exclude_id=identifier)
                    require(normalized == record, message('registry_value_record_is_not_canonical', p1=identifier))
            result = {'revision': state['revision'] + 1, 'results': results}
            ledger[request_id] = {'digest': digest, 'result': deepcopy(result)}
            return {**result, 'replayed': False}
        _, result = self.store.transaction(mutate, restore_identities=operation == "restore_backup")
        return result

    def _create(self, state, items, portable=False):
        allocated, aliases = [], {}
        for item in items:
            require(type(item) is dict and set(item) <= {'category','type','record','alias'}
                    and {'category','record'} <= set(item), message('registry_create_item_requires_category_and_record_type_is_required_unless_a_category_default_exists'))
            cat = item['category']
            rules = category_rules(self.schema, cat)
            tc = item.get('type', rules.get('default_type'))
            require(tc is not None, message('registry_component_type_is_required'))
            self.schemas.rule(cat, tc)
            ident = allocate_id(self.schema, state['counters'], cat, tc)
            alias = item.get('alias')
            if 'alias' in item:
                require(type(alias) is str and _ALIAS.fullmatch(alias) is not None, message('registry_invalid_import_alias'))
                require(alias not in aliases, message('registry_duplicate_import_alias_value', p1=alias))
                aliases[alias] = ident
            allocated.append((cat, tc, ident, deepcopy(item['record']), alias))
        results = []
        for cat, tc, ident, record, alias in allocated:
            require(type(record) is dict, message('registry_record_must_be_a_mapping'))
            resolve_aliases(record, self.schemas.rule(cat, tc), aliases)
            if portable:
                from .portable import unique_import_name
                unique_import_name(record, cat, ident, state, self.schema)
            state['components'][cat][ident] = self.schemas.normalize(state, cat, tc, ident, record)
            results.append({'id': ident, **({'alias':alias} if alias is not None else {})})
        return results

    def _edit(self, state, operation, item):
        require(type(item) is dict and 'id' in item, message('registry_edit_item_requires_id'))
        old_id = item['id']
        ident = parse_id(self.schema, old_id)
        require(ident.number != 0, message('registry_built_in_generic_definitions_are_immutable'))
        cat = ident.category
        records = state['components'][cat]
        require(old_id in records, message('registry_unknown_component_id_value', p1=old_id))
        if operation == 'delete':
            require(set(item) == {'id'}, message('registry_delete_accepts_only_id'))
            del records[old_id]
            return {'id': old_id, 'deleted': True}
        require(set(item) <= {'id','type','record','confirm_destructive'} and 'record' in item, message('registry_edit_accepts_id_record_optional_type_and_confirm_destructive'))
        require(type(item['record']) is dict, message('registry_record_must_be_a_mapping'))
        tc = item.get('type', ident.type_code)
        new_id = retype_id(self.schema, old_id, tc)
        common = category_rules(self.schema, cat)
        old_record = deepcopy(records[old_id])
        old_record.pop(common['id_field'])
        tf = self.schemas.type_field(cat)
        if tf and tc != ident.type_code:
            old_record.pop(tf, None)
        record = {**old_record, **item['record']} if operation == 'update' else deepcopy(item['record'])
        record = self.schemas.prepare_edit(cat, old_record, record, item['record'], ident.type_code, tc,
                                           operation, item.get('confirm_destructive', False))
        replacement = self.schemas.normalize(state, cat, tc, new_id, record, exclude_id=old_id)
        del records[old_id]
        records[new_id] = replacement
        if old_id != new_id:
            rewrite(state, self.schemas, old_id, new_id)
        return {'id': new_id, **({'previous_id':old_id} if old_id != new_id else {})}

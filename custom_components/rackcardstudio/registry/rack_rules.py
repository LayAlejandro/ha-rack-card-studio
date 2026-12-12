"""Rack slots, visual types and numbering-independent physical occupancy."""
from copy import deepcopy
from .catalog import lookup
from .validation import require
from .messages import message
from .unit_rules import ear_type


def normalize(record, type_code, common):
    for field in ('frame_color','steel_color','bg_color','caster_wheel_color','leveling_pad_color'):
        if field in record:
            record[field] = record[field].upper()


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if old_type != new_type and operation == 'update':
        record = {k:v for k,v in record.items() if k in rule['properties'] or k in supplied}
    if set(x['unit_id'] for x in old['units']) - set(x['unit_id'] for x in record.get('units', [])):
        require(confirmed, message('registry_removing_rack_placements_requires_confirm_destructive_true'))
    # Starting U is the lowest numeric slot in either numbering direction.
    return record


def validate_layouts(state, schemas):
    if 'racks' not in schemas.definitions:
        return
    owners = set()
    for rack_id, rack in state['components']['racks'].items():
        occupied = set()
        for placement in rack['units']:
            unit = lookup(state, schemas.common, placement['unit_id'])
            require(unit['unit_id'] not in owners, message('registry_value_is_already_installed_in_a_rack', p1=unit['unit_id']))
            require(ear_type(unit) != 'none', message('registry_rack_placement_requires_ears', p1=unit['unit_id']))
            owners.add(unit['unit_id'])
            start = placement['start_u']
            slots = set(range(start, start + unit['unit_size']))
            require(max(slots) <= rack['rack_size'], message('registry_value_exceeds_value_capacity', p1=unit['unit_id'], p2=rack_id))
            require(not occupied.intersection(slots), message('registry_overlapping_unit_placements_in_value', p1=rack_id))
            occupied.update(slots)


def view(state, common, identifier, can_read):
    rack = deepcopy(lookup(state, common, identifier))
    units = [deepcopy(lookup(state, common, p['unit_id'])) for p in rack['units']]
    return {'revision':state['revision'], 'rack':rack, 'units':units}

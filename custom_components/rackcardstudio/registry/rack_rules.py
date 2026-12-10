"""Rack slots, visual types and numbering-independent physical occupancy."""
from copy import deepcopy
from .catalog import lookup
from .validation import require


def normalize(record, type_code, common):
    for field in ('frame_color','steel_color','bg_color','caster_wheel_color','leveling_pad_color'):
        if field in record:
            record[field] = record[field].upper()


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if old_type != new_type and operation == 'update':
        record = {k:v for k,v in record.items() if k in rule['properties'] or k in supplied}
    if set(x['unit_id'] for x in old['units']) - set(x['unit_id'] for x in record.get('units', [])):
        require(confirmed, 'Removing Rack placements requires confirm_destructive: true')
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
            require(unit['unit_id'] not in owners, f"{unit['unit_id']} is already installed in a Rack")
            owners.add(unit['unit_id'])
            start = placement['start_u']
            slots = set(range(start, start + unit['unit_size']))
            require(max(slots) <= rack['rack_size'], f"{unit['unit_id']} exceeds {rack_id} capacity")
            require(not occupied.intersection(slots), f'Overlapping Unit placements in {rack_id}')
            occupied.update(slots)


def view(state, common, identifier, can_read):
    rack = deepcopy(lookup(state, common, identifier))
    units = [deepcopy(lookup(state, common, p['unit_id'])) for p in rack['units']]
    return {'revision':state['revision'], 'rack':rack, 'units':units}

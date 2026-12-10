"""Unit geometry, mounting and the authoritative component placement relationship."""
from copy import deepcopy
from .validation import require
from .catalog import lookup
from .identifiers import parse_id
from .panel_rules import dimensions as panel_dimensions, overlaps

EARS = {1: ('1u-2hole', '1u-3hole'), 2: ('2u-4hole',),
        3: ('3u-6hole',), 4: ('4u-8hole',)}


def bounds(record):
    height = 168 * record['unit_size']
    if record['unit_type'] == 'equip':
        return 1622, height - 10
    if record['unit_type'] == 'shelf':
        return 1632, height - record['shelf_thickness']
    return 1632, height


def cluster_dimensions(record):
    gap = record['padding_between_ports']
    labels = int(record['show_port_numbers']) + int(record['show_description'])
    return (10 + 52 * record['columns'] + (record['columns'] - 1) * gap,
            10 + (52 + 10 * labels) * record['rows'] + (record['rows'] - 1) * gap)


def ear_type(record):
    size = record['unit_size']
    require(type(size) is int and size in EARS, 'Unit size must be 1–4U')
    return EARS[size][0] if record['rack_ears'] == 'auto' else record['rack_ears']


def normalize(record, type_code, common):
    for field in ('bg_color', 'ear_color', 'face_color', 'border_color', 'highlight_color', 'notch_color', 'handle_color', 'eject_color', 'lock_color', 'strap_color'):
        if field in record:
            record[field] = record[field].upper()
    ears = ear_type(record)
    require(ears == 'none' or ears in EARS[record['unit_size']], 'Mounting ears do not match Unit size')
    require(type_code not in ('blank', 'cable', 'kvm', 'drawer') or ears != 'none', 'This Unit type requires mounting ears')
    if type_code == 'kvm':
        require(record['unit_size'] == 1 and ears == '1u-2hole', 'KVM requires 1U two-hole ears')
    if type_code == 'cable' and record['cable_manager_style'].startswith('dring_'):
        require(ears == EARS[record['unit_size']][0], 'D-Ring managers require two-hole 1U or four-hole 2U ears')
    count = 0 if ears == 'none' else int(ears.split('-')[1].removesuffix('hole'))
    if not record['screw_pairs']:
        record['screw_pairs'] = [True] * count
    require(len(record['screw_pairs']) == count, 'screw_pairs length must match mounting ear holes')
    if type_code == 'equip':
        require(record['border_width'] + record['padding_inside'] + record['padding_outside'] == 5,
                'Equipment Unit border and padding must total 5 px per side')
    ids, colors = set(), set()
    for vlan in record.get('vlans', []):
        require(vlan['id'] not in ids, 'Duplicate VLAN ID')
        ids.add(vlan['id'])
        vlan['color'] = vlan['color'].upper()
        require(vlan['color'] not in colors, 'Duplicate VLAN color')
        colors.add(vlan['color'])
    require(not ids or 1 in ids, 'Configured VLANs must include VLAN 1')
    if 'vlans' in record:
        record['vlans'].sort(key=lambda v: v['id'])
    for placement in record.get('panels', []):
        require(placement['vertical_offset'] == 0, 'Panel vertical offset must be zero')


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if old_type != new_type:
        require(confirmed, 'Unit type change requires confirm_destructive: true')
        if operation == 'update':
            record = {k: v for k, v in record.items() if k in rule['properties'] or k in supplied}
    if operation == 'update' and ('unit_size' in supplied or 'rack_ears' in supplied) and 'screw_pairs' not in supplied:
        before = ear_type(old)
        after = ear_type({'unit_size': record.get('unit_size', 1), 'rack_ears': record.get('rack_ears', 'auto')})
        if before != after:
            require(confirmed or not old['screw_pairs'] or all(old['screw_pairs']),
                    'Changing customized screw pairs requires confirm_destructive: true or replacement screw_pairs')
            record['screw_pairs'] = []
    if any(set(x.get(field, '') for x in old.get(cat, [])) - set(x.get(field, '') for x in record.get(cat, []))
           for cat, field in [('clusters', 'cluster_id'), ('panels', 'panel_id')]):
        require(confirmed, 'Removing Unit placements requires confirm_destructive: true')
    return record


def validate_layouts(state, schemas, explicit_parents=None):
    """Recompute derived parent IDs; enforce all layouts after any registry edit."""
    if 'units' not in schemas.definitions:
        return
    children = state['components']
    owners = {}
    for unit_id, unit in children['units'].items():
        width, height = bounds(unit)
        rectangles = []
        for category, key, geometry in [('clusters', 'cluster_id', cluster_dimensions), ('panels', 'panel_id', panel_dimensions)]:
            for placement in unit.get(category, []):
                target = placement[key]
                require(parse_id(schemas.common, target).category == category, f'Invalid {category} placement reference')
                child = lookup(state, schemas.common, target)
                require(target not in owners, f'{target} already belongs to a Unit')
                owners[target] = unit_id
                if category == 'panels':
                    require(child['unit_size'] == unit['unit_size'], f'{target} must match Unit U size')
                w, h = geometry(child)
                rect = {'x':placement['horizontal_offset'], 'y':placement['vertical_offset'], 'width':w, 'height':h}
                require(rect['x'] + w <= width and rect['y'] + h <= height, f'{target} exceeds {unit_id} content bounds')
                require(not any(overlaps(rect, other) for other in rectangles), f'{target} overlaps another component in {unit_id}')
                rectangles.append(rect)
    for category in ('clusters', 'panels'):
        for identifier, child in children[category].items():
            if 'parent_unit_id' not in child:
                continue
            owner = owners.get(identifier)
            if explicit_parents and identifier in explicit_parents:
                require(explicit_parents[identifier] == owner, 'parent_unit_id must match authoritative Unit placement')
            child['parent_unit_id'] = owner


def view(state, common, identifier, can_read):
    unit = deepcopy(lookup(state, common, identifier))
    # Child display views are read individually by their established renderers.
    return {'revision':state['revision'], 'unit':unit}

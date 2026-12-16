"""Unit geometry, mounting and the authoritative component placement relationship."""
from copy import deepcopy
from .validation import require
from .catalog import lookup
from .identifiers import parse_id
from .panel_rules import dimensions as panel_dimensions, overlaps
from .messages import message
from .cluster_rules import cluster_dimensions

EARS = {1: ('1u-2hole', '1u-3hole'), 2: ('2u-4hole',),
        3: ('3u-6hole',), 4: ('4u-8hole',)}


def bounds(record):
    height = 168 * record['unit_size']
    if record['unit_type'] == 'equip':
        return (1622, height - 10) if record.get('perimeter',True) else (1632,height)
    if record['unit_type'] == 'shelf':
        return 1632, height - record['shelf_thickness']
    return 1632, height


def ear_type(record):
    size = record['unit_size']
    require(type(size) is int and size in EARS, message('registry_unit_size_must_be_1_4u'))
    return EARS[size][0] if record['rack_ears'] == 'auto' else record['rack_ears']


def normalize(record, type_code, common):
    for field in ('bg_color', 'ear_color', 'face_color', 'border_color', 'highlight_color', 'notch_color', 'handle_color', 'eject_color', 'lock_color', 'strap_color'):
        if field in record:
            record[field] = record[field].upper()
    ears = ear_type(record)
    require(ears in ('none', 'invisible') or ears in EARS[record['unit_size']], message('registry_mounting_ears_do_not_match_unit_size'))
    require(ears != 'invisible' or type_code == 'equip', message('registry_invisible_ears_equipment_only'))
    require(type_code not in ('blank', 'cable', 'kvm', 'drawer') or ears != 'none', message('registry_this_unit_type_requires_mounting_ears'))
    if type_code == 'kvm':
        require(record['unit_size'] == 1 and ears == '1u-2hole', message('registry_kvm_requires_1u_two_hole_ears'))
    if type_code == 'cable' and record['cable_manager_style'].startswith('dring_'):
        require(ears == EARS[record['unit_size']][0], message('registry_d_ring_managers_require_two_hole_1u_or_four_hole_2u_ears'))
    count = 0 if ears in ('none', 'invisible') else int(ears.split('-')[1].removesuffix('hole'))
    if not record['screw_pairs']:
        record['screw_pairs'] = [True] * count
    require(len(record['screw_pairs']) == count, message('registry_screw_pairs_length_must_match_mounting_ear_holes'))
    if type_code == 'equip' and record.get('perimeter',True):
        require(record['border_width'] + record['padding_inside'] + record['padding_outside'] == 5,
                message('registry_equipment_unit_border_and_padding_must_total_5_px_per_side'))
    ids, colors = set(), set()
    for vlan in record.get('vlans', []):
        require(vlan['id'] not in ids, message('registry_duplicate_vlan_id'))
        ids.add(vlan['id'])
        vlan['color'] = vlan['color'].upper()
        require(vlan['color'] not in colors, message('registry_duplicate_vlan_color'))
        colors.add(vlan['color'])
    require(not ids or 1 in ids, message('registry_configured_vlans_must_include_vlan_1'))
    if 'vlans' in record:
        record['vlans'].sort(key=lambda v: v['id'])
    for placement in record.get('panels', []):
        require(placement['vertical_offset'] == 0, message('registry_panel_vertical_offset_must_be_zero'))


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if old_type != new_type:
        require(confirmed, message('registry_unit_type_change_requires_confirm_destructive_true'))
        if operation == 'update':
            record = {k: v for k, v in record.items() if k in rule['properties'] or k in supplied}
    if operation == 'update' and ('unit_size' in supplied or 'rack_ears' in supplied) and 'screw_pairs' not in supplied:
        before = ear_type(old)
        after = ear_type({'unit_size': record.get('unit_size', 1), 'rack_ears': record.get('rack_ears', 'auto')})
        if before != after:
            require(confirmed or not old['screw_pairs'] or all(old['screw_pairs']),
                    message('registry_changing_customized_screw_pairs_requires_confirm_destructive_true_or_replacement_screw_pairs'))
            record['screw_pairs'] = []
    if any(set(x.get(field, '') for x in old.get(cat, [])) - set(x.get(field, '') for x in record.get(cat, []))
           for cat, field in [('clusters', 'cluster_id'), ('panels', 'panel_id')]):
        require(confirmed, message('registry_removing_unit_placements_requires_confirm_destructive_true'))
    return record


def validate_layouts(state, schemas, explicit_parents=None):
    """Validate declared geometry and hierarchy before publishing a transaction."""
    if 'units' not in schemas.definitions:return
    from .layout_rules import resolve_layouts
    resolve_layouts(state, schemas, explicit_parents)


def view(state, common, identifier, can_read):
    unit = deepcopy(lookup(state, common, identifier))
    # Child display views are read individually by their established renderers.
    return {'revision':state['revision'], 'unit':unit}

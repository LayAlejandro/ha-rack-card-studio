"""Physical cluster constraints and destructive layout changes."""
from copy import deepcopy
import re
from .validation import require
from .messages import message

CONNECTORS = ('rj45', 'sfp', 'db9', 'usb-a', 'usb-c', 'usb-mini-b', 'usb-micro-b', 'db9-with-screws')
LIMITS = {'swi': 16, 'pp': 24, 'con': 2}


def coord(row, column):
    return f'R{row:02}C{column:02}'


def grid(record):
    rows, cols = record['rows'], record['columns']
    require(type(rows) is int and 1 <= rows <= 2 and type(cols) is int and 1 <= cols <= 24,
            message('registry_invalid_cluster_dimensions'))
    return [coord(r, c) for r in range(1, rows + 1) for c in range(1, cols + 1)]


def positions(record):
    keys = grid(record)
    empty = record.get('empty_positions', [])
    stagger = record['staggering']
    return [k for k in keys if k not in empty and (stagger == 'none' or
            (int(k[1:3]) + int(k[4:])) % 2 == (0 if stagger == 'staggered_use' else 1))]


def numbers(record):
    keys = positions(record)
    if record['rows'] == 2 and record['numbering'] == 'vertical':
        keys.sort(key=lambda k: (k[4:], k[:3]))
    return {k: record['start_port'] + i * (record['step'] if record['rows'] == 1 else 1)
            for i, k in enumerate(keys)}


from .layout_rules import graphic_size, indicator_height, validate_css, panel_placements


def port_size(record, row, column):
    medium = record['port_type']
    if record['cluster_type'] == 'con':
        medium = record['ports'].get(coord(row,column), {}).get('connector', medium)
    return graphic_size(medium, record['cluster_type'] != 'swi' or record.get('graphic_style') == 'status_free')


def graphic_height(record, row):
    return max((port_size(record,row,c)[1] for c in range(1,record['columns']+1) if coord(row,c) in positions(record)), default=0)


def column_widths(record):
    return [max((port_size(record,r,c)[0] for r in range(1,record['rows']+1) if coord(r,c) in positions(record)), default=graphic_size(record['port_type'], True)[0]) for c in range(1,record['columns']+1)]


def information_height(area):
    return area['height'] if area['type'] == 'image' else sum(indicator_height(r['icon']) if r['kind'] == 'indicator' else 10 for r in area['rows'])


def content_dimensions(record):
    if record['cluster_type'] == 'custom': return 0, 0
    areas = record.get('information_areas', [])
    kinds = {r['kind'] for a in areas if a['type'] == 'table' for r in a['rows']}
    labels = int(record['show_port_numbers'] and 'number' not in kinds) + int(record['show_description'] and 'description' not in kinds)
    return (sum(column_widths(record)) + (record['columns'] - 1) * record['horizontal_padding_between_ports'],
            sum(graphic_height(record, row) + 10 * labels for row in range(1, record['rows'] + 1))
            + (record['rows'] - 1 + len(areas)) * record['vertical_padding_between_ports'] + sum(information_height(a) for a in areas))


def cluster_dimensions(record):
    return record.get('layout_width', 0) or content_dimensions(record)[0] + (10 if record.get('perimeter',True) else 0), record.get('layout_height',0) or 168*record.get('unit_size',1)-10


def validate_information(record, type_code):
    from .panel_rules import validate_media
    areas = record.get('information_areas', [])
    for area in areas:
        require(area['position'] != 'between' or record['rows'] == 2, message('registry_invalid_cluster_dimensions'))
        if area['type'] == 'image':
            require(set(area) == {'position','type','height','source'}, message('registry_invalid_media_source'))
            validate_media({'source':area['source'], 'media_type':'image'})
        else:
            require(set(area) == {'position','type','rows'}, message('registry_invalid_cluster_dimensions'))
            for row in area['rows']:
                if row['kind'] == 'indicator':
                    require(type_code == 'swi' and {'icon','zone'} <= set(row), message('registry_invalid_cluster_dimensions'))
                    if 'border_color' in row:
                        row['border_color'] = row['border_color'].upper()
                else:
                    require(set(row) == {'kind'}, message('registry_invalid_cluster_dimensions'))


def normalize(record, type_code, common):
    validate_css(record)
    if type_code == 'custom':
        require(not record.get('information_areas'), 'Custom clusters use Panels rather than information areas')
        return
    medium = record['port_type']
    limit = 8 if type_code == 'swi' and medium == 'sfp' else LIMITS[type_code]
    require(record['columns'] <= limit, message('registry_maximum_columns_value', p1=limit))
    require(record['rows'] == 1 or record['step'] == 1, message('registry_two_rows_require_step_1'))
    keys = grid(record)
    empty = record.get('empty_positions', [])
    require(len(empty) == len(set(empty)) and set(empty) <= set(keys), message('registry_invalid_empty_positions'))
    occupied = positions(record)
    require(bool(occupied), message('registry_at_least_one_occupied_position_is_required'))
    require(max(numbers(record).values()) <= 999, message('registry_port_numbering_exceeds_999'))
    require(set(record['ports']) <= set(occupied), message('registry_port_data_outside_occupied_positions'))
    require(record['border_width'] + record['padding_inside'] + record['padding_outside'] == 5,
            message('registry_border_width_and_padding_must_total_5_px_per_side'))
    record['border_color'] = record['border_color'].upper()
    if record['background_color'] != 'transparent':
        record['background_color'] = record['background_color'].upper()
    ports = {}
    for key in occupied:
        supplied = record['ports'].get(key, {})
        port = {'description': '', **supplied}
        if type_code == 'swi':
            identifier = port.setdefault('port_id', f'epc_{medium}_0')
            require(identifier.startswith(f'epc_{medium}_'), message('registry_value_incompatible_ethernet_port_type', p1=key))
        else:
            port = {'outline':'#666666', 'bg':'#FFFFFF', 'information':'', **port}
            for field in ('outline','bg'):
                port[field] = port[field].upper()
            if type_code == 'con':
                # Missing orientation inherits row settings; do not materialize a per-port override.
                port.setdefault('connector', medium)
        ports[key] = port
    record['ports'] = ports
    validate_information(record, type_code)


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    """Normalize inherited data only; explicit incompatible new data is rejected."""
    if old_type == 'custom' or new_type == 'custom':
        require(old_type == new_type or confirmed, 'Changing cluster type requires confirmation')
        if old_type != new_type:
            record = {k:v for k,v in record.items() if k in rule['properties'] and k not in ('ports','columns','port_type','staggering','empty_positions','information_areas')}
            record.update(supplied)
        return record
    defaults = {k: deepcopy(v['default']) for k,v in rule['properties'].items() if 'default' in v}
    candidate = {**defaults, **record}
    changed = old_type != new_type or candidate['port_type'] != old['port_type']
    if old_type != new_type and operation == 'update':
        if 'port_type' not in supplied and candidate['port_type'] not in rule['properties']['port_type']['enum']:
            record['port_type'] = candidate['port_type'] = defaults['port_type']
        if 'staggering' not in supplied and candidate['staggering'] not in rule['properties']['staggering']['enum']:
            record['staggering'] = candidate['staggering'] = defaults['staggering']
        if 'empty_positions' not in rule['properties'] and 'empty_positions' not in supplied:
            record.pop('empty_positions', None); candidate.pop('empty_positions', None)
    if candidate['rows'] == 2 and candidate['step'] == 2 and 'step' not in supplied:
        record['step'] = candidate['step'] = 1
    if 'empty_positions' not in supplied and 'empty_positions' in candidate:
        record['empty_positions'] = candidate['empty_positions'] = [k for k in candidate['empty_positions'] if k in grid(candidate)]
    occupied = set(positions(candidate))
    removed = set(old['ports']) - occupied
    destructive = changed or candidate['rows'] < old['rows'] or candidate['columns'] < old['columns'] or bool(removed)
    require(not destructive or confirmed, message('registry_cluster_layout_type_change_requires_confirm_destructive_true_removed_incompatible_port_data_will_be_deleted'))
    if operation == 'update' and 'information_areas' not in supplied and 'information_areas' in record:
        areas = deepcopy(record['information_areas'])
        if candidate['rows'] == 1 and old['rows'] == 2:
            areas = [area for area in areas if area['position'] != 'between']
        if old_type == 'swi' and new_type != 'swi':
            for area in areas:
                if area['type'] == 'table':
                    area['rows'] = [row for row in area['rows'] if row['kind'] != 'indicator']
            areas = [area for area in areas if area['type'] != 'table' or area['rows']]
        record['information_areas'] = areas
    if operation == 'update' and 'ports' not in supplied:
        # Existing physical position data survives only while that position and its fields remain compatible.
        ports = {}
        accepted = rule['properties']['ports']['additional_properties']['properties']
        for key, port in old['ports'].items():
            if key not in occupied:
                continue
            from .layout_rules import ALTERNATE_FIELDS
            def compatible(key):
                if key in accepted:
                    return True
                match = re.fullmatch(r'alternate_state_([a-z0-9]+)_([a-z0-9]+)_([a-z0-9]+)_(.+)', key)
                return bool(match and match[3] != 'default' and match[4] in accepted and match[4] in ALTERNATE_FIELDS)
            kept = {k:deepcopy(v) for k,v in port.items() if compatible(k)}
            if new_type == 'swi' and changed:
                kept.pop('port_id', None)
            if new_type == 'con' and old_type != 'con':
                kept.pop('connector', None); kept.pop('orientation', None)
            ports[key] = kept
        record['ports'] = ports
    return record


def view(state, common, identifier, can_read):
    """Return only data needed to render one cluster, honoring HA entity reads."""
    from .catalog import lookup
    cluster = deepcopy(lookup(state, common, identifier))
    definitions = []
    if cluster['cluster_type'] == 'swi':
        for port_id in dict.fromkeys(port['port_id'] for port in cluster['ports'].values()):
            definition = deepcopy(lookup(state, common, port_id))
            if 'entities' in definition:
                definition['entities'] = {key: value for key, value in definition['entities'].items()
                                          if can_read(value.split(':', 1)[0])}
                definition['status_maps'] = {key: value for key,value in definition.get('status_maps', {}).items()
                                             if key in definition['entities']}
            for override in definition.get('zone_overrides', {}).values():
                for field in ('color_entity','percentage_entity','background_entity','alternate_color_entity'):
                    if field in override and not can_read(override[field].split(':',1)[0]):
                        del override[field]
            for label in definition.get('pill_labels', {}).values():
                if 'entity' in label and not can_read(label['entity'].split(':',1)[0]):
                    del label['entity']
            if 'fault_rules' in definition:
                definition['fault_rules'] = [rule for rule in definition['fault_rules'] if can_read(rule['entity'].split(':',1)[0])]
            definitions.append(definition)
    unit = None
    if cluster['parent_unit_id'] is not None:
        parent = lookup(state, common, cluster['parent_unit_id'])
        unit = {k: deepcopy(parent[k]) for k in ('vlans','assign_vlan_colors','perimeter','unit_size','unit_type','shelf_thickness') if k in parent}
    return {'revision':state['revision'], 'cluster':cluster, 'definitions':definitions, 'unit':unit}

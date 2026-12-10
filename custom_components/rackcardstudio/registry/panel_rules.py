"""Panel geometry, content validation and permission-scoped dashboard views."""
from copy import deepcopy
from urllib.parse import urlsplit, unquote
import re
from .validation import require
from .messages import message

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.svg', '.webp'}
VIDEO_EXTENSIONS = {'.mp4', '.webm'}
BINDING_KEY = re.compile(r'[a-z][a-z0-9_]{0,63}', re.ASCII)


def dimensions(record):
    return record['width'], 168 * record['unit_size'] - 10


def overlaps(a, b):
    return (a['x'] < b['x'] + b['width'] and b['x'] < a['x'] + a['width']
            and a['y'] < b['y'] + b['height'] and b['y'] < a['y'] + a['height'])


def validate_media(component):
    source = component['source']
    require(source == source.strip() and not any(c.isspace() or ord(c) < 32 for c in source)
            and '\\' not in source, message('registry_invalid_media_source'))
    url = urlsplit(source)
    require((url.scheme in ('https', 'http') and bool(url.hostname) and not url.username and not url.password)
            or (not url.scheme and not url.netloc and source.startswith('/') and not source.startswith('//')),
            message('registry_media_source_must_be_an_absolute_ha_path_or_http_s_url'))
    path = unquote(url.path).lower()
    extensions = IMAGE_EXTENSIONS if component['media_type'] == 'image' else VIDEO_EXTENSIONS
    require(any(path.endswith(ext) for ext in extensions), message('registry_media_extension_does_not_match_media_type'))


def normalize(record, type_code, common):
    width, height = dimensions(record)
    require(record['border_width'] + record['padding_inside'] + record['padding_outside'] == 5,
            message('registry_border_width_and_padding_must_total_5_px_per_side'))
    record['border_color'] = record['border_color'].upper()
    if record['background_color'] != 'transparent':
        record['background_color'] = record['background_color'].upper()
    for i, component in enumerate(record['components']):
        require(component['x'] + component['width'] <= width - 10 and
                component['y'] + component['height'] <= height - 10,
                message('registry_component_value_exceeds_panel_content_bounds', p1=i + 1))
        require(not any(overlaps(component, other) for other in record['components'][:i]),
                message('registry_component_value_overlaps_another_component', p1=i + 1))
        if type_code == 'table':
            require(bool(component['html'].strip()), message('registry_table_html_cannot_be_empty'))
            for key, binding in component['bindings'].items():
                require(BINDING_KEY.fullmatch(key) is not None, message('registry_invalid_table_binding_key_value', p1=key))
                binding['colors'] = {k: v.upper() for k, v in binding['colors'].items()}
                binding['fallback_color'] = binding['fallback_color'].upper()
        elif type_code == 'card':
            kind = component['config'].get('type')
            require(type(kind) is str and bool(kind.strip()) and kind == kind.strip(), message('registry_ha_card_config_requires_type'))
        else:
            validate_media(component)


def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if old_type != new_type:
        require(confirmed, message('registry_panel_type_change_requires_confirm_destructive_true'))
        require('components' in supplied, message('registry_panel_type_change_requires_replacement_components'))
    if type(record.get('components')) is list and len(record['components']) < len(old['components']):
        require(confirmed, message('registry_removing_panel_components_requires_confirm_destructive_true'))
    return record


def view(state, common, identifier, can_read):
    from .catalog import lookup
    panel = deepcopy(lookup(state, common, identifier))
    if panel['panel_type'] == 'table':
        for component in panel['components']:
            component['bindings'] = {key: binding for key, binding in component['bindings'].items()
                                     if can_read(binding['entity'].split(':', 1)[0])}
    # Embedded HA cards use HA's user-scoped hass object and service permissions.
    # All literal panel content and embedded card configurations are display metadata.
    return {'revision': state['revision'], 'panel': panel}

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
    return record.get('layout_width',0), record.get('layout_height',0)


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
    from .layout_rules import validate_css, normalize_actions, GRAPHICS, GRAPHIC_COLORS
    validate_css(record)
    normalize_actions(record)
    if record['background_color'] != 'transparent':
        record['background_color'] = record['background_color'].upper()
    for component in record['components']:
        kind = component.get('kind',type_code)
        component.setdefault('x',0); component.setdefault('y',0)
        common_fields={'kind','x','y','width','height','background_color','border_color','opacity','visible','color'}
        kind_fields={
            'table':{'html','bindings','css'}, 'card':{'config'},
            'media':{'source','media_type','fit','horizontal_alignment','vertical_alignment','alt','autoplay','loop','muted','controls'},
            'graphic':{'icon','colors'}, 'indicator':{'icon','entity','colors','rules'},
            'text':{'entity','text'}, 'port':{'port_id','port_number','orientation','graphic_style'},
        }
        for field in component:
            match=re.fullmatch(r'alternate_state_([a-z0-9]+)_([a-z0-9]+)_([a-z0-9]+)_(.+)',field)
            require((match[4] if match else field) in common_fields | kind_fields[kind],f'Invalid {kind} component property: {field}')
        if kind=='graphic':
            for field,colors in component.items():
                if field=='colors' or field.startswith('alternate_state_') and field.endswith('_colors'):
                    require(all(key in GRAPHIC_COLORS.get(component.get('icon','').removeprefix('rackcardstudio:'),[]) for key in colors),'Graphic colors require CSS variables supported by the selected graphic')
        alternate_sources = [value for key,value in component.items()
                             if key.startswith('alternate_state_') and key.endswith('_source')]
        require(not alternate_sources or (kind == 'media' and component.get('media_type','image') == 'image'),
                'Alternate sources are supported only for Panel images')
        if kind in ('graphic','indicator'):
            icon=component.get('icon','').removeprefix('rackcardstudio:')
            require(icon in GRAPHICS, 'Unknown standardized graphic')
            require(kind != 'indicator' or icon.startswith('generic-status-'), 'Indicator requires a standardized status indicator')
            w,h=GRAPHICS[icon]
            require(component.get('width',w)==w and component.get('height',h)==h, 'Standardized graphics must keep native dimensions')
            component.update(width=w,height=h)
        elif kind=='port':
            from .layout_rules import graphic_size
            identifier=component.get('port_id','')
            require(identifier.startswith(('epc_rj45_','epc_sfp_')), 'A port definition is required')
            medium=identifier.split('_')[1]; w,h=graphic_size(medium,component.get('graphic_style')=='status_free')
            require(component.get('width',w)==w and component.get('height',h)==h, 'Port dimensions cannot change')
            component.update(width=w,height=h)
        else:
            require('width' in component and 'height' in component, 'Content requires width and height')
        if kind == 'table':
            require(bool(component.get('html','').strip()), message('registry_table_html_cannot_be_empty'))
            component.setdefault('bindings',{}); component.setdefault('css','')
            for key, binding in component['bindings'].items():
                require(BINDING_KEY.fullmatch(key) is not None, message('registry_invalid_table_binding_key_value', p1=key))
                binding['colors'] = {k: v.upper() for k, v in binding['colors'].items()}
                binding['fallback_color'] = binding['fallback_color'].upper()
        elif kind == 'card':
            value = component.get('config',{}).get('type')
            require(type(value) is str and bool(value.strip()) and value == value.strip(), message('registry_ha_card_config_requires_type'))
        elif kind == 'media':
            component.setdefault('media_type','image'); component.setdefault('fit','contain');component.setdefault('horizontal_alignment','center');component.setdefault('vertical_alignment','center');component.setdefault('alt','');component.setdefault('autoplay',True);component.setdefault('loop',True);component.setdefault('muted',True);component.setdefault('controls',False)
            require('source' in component,'Media requires a source');validate_media(component)
            for value in alternate_sources:validate_media({**component,'source':value})

    if not record.get('css') and not record.get('css_file'):
        for i,c in enumerate(record['components']):
            require(not any(overlaps(c,other) for other in record['components'][:i]), 'Overlapping predefined Panel components')

def prepare_edit(old, record, supplied, old_type, new_type, operation, confirmed, rule):
    if operation == 'update' and isinstance(supplied.get('actions'),list) and 'default_action_id' not in supplied:
        if record.get('default_action_id') not in {a.get('id') for a in record['actions'] if isinstance(a,dict)}:
            record.pop('default_action_id',None)
    if old_type != new_type:
        require(confirmed, message('registry_panel_type_change_requires_confirm_destructive_true'))
        require('components' in supplied, message('registry_panel_type_change_requires_replacement_components'))
    if type(record.get('components')) is list and len(record['components']) < len(old['components']):
        require(confirmed, message('registry_removing_panel_components_requires_confirm_destructive_true'))
    return record


def view(state, common, identifier, can_read):
    from .catalog import lookup
    panel = deepcopy(lookup(state, common, identifier))
    # Embedded HA cards use HA's user-scoped hass object and service permissions.
    # All literal panel content and embedded card configurations are display metadata.
    from .layout_rules import filter_entities
    definitions = []
    for component in panel['components']:
        if component.get('port_id'):
            definition=filter_entities(deepcopy(lookup(state, common, component['port_id'])), can_read)
            definitions.append(definition)
    return {'revision': state['revision'], 'panel': filter_entities(panel, can_read), 'definitions': definitions}

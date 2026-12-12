"""Serve only shipped frontend assets and manage the integration's own resource."""
from pathlib import Path
import json
import re
import logging

_LOGGER = logging.getLogger(__name__)
DIRECTORY = Path(__file__).parent
FRONTEND = DIRECTORY / 'frontend'
# The manifest is the release authority. Read in the setup executor.
RESOURCE_ROOT = '/rackcardstudio'
LOADER_URL = RESOURCE_ROOT + '/loader.js'
ASSET_ROOT = RESOURCE_ROOT + '/assets'

def release_version():
    return json.loads((DIRECTORY / 'manifest.json').read_text(encoding='utf-8'))['version']

def resource_url(version):
    return f'{RESOURCE_ROOT}/{version}/rackcardstudio.js?v={version}'

def owned_resource(url):
    if not isinstance(url, str):
        return False
    path = url.split('?', 1)[0]
    return path == LOADER_URL or bool(re.fullmatch(r'/rackcardstudio/\d+\.\d+\.\d+/rackcardstudio\.js', path))

async def register_static(hass, version):
    from homeassistant.components.http import StaticPathConfig
    await hass.http.async_register_static_paths([
        StaticPathConfig(f'{RESOURCE_ROOT}/{version}', str(FRONTEND), False),
        StaticPathConfig(LOADER_URL, str(FRONTEND / 'loader.js'), False),
        StaticPathConfig(f'{ASSET_ROOT}/rackcardstudio-placeholder.svg', str(FRONTEND / 'rackcardstudio-placeholder.svg'), False),
        StaticPathConfig(f'{ASSET_ROOT}/rackcardstudio-example.gif', str(FRONTEND / 'rackcardstudio-example.gif'), False),
    ])

async def storage_resources(hass):
    from homeassistant.components.lovelace import LOVELACE_DATA, MODE_STORAGE
    data = hass.data.get(LOVELACE_DATA)
    if data is None or data.resource_mode != MODE_STORAGE:
        return None
    resources = data.resources
    # HA may defer loading the collection until the first dashboard request.
    # Never create/delete a resource in an unloaded collection.
    if not resources.loaded:
        await resources.async_load()
    return resources

async def ensure_resource(hass, version):
    resources = await storage_resources(hass)
    if resources is None:
        _LOGGER.info('YAML-managed dashboard resources: add %s as a module if not already present', LOADER_URL)
        return
    expected = resource_url(version)
    items = [item for item in resources.async_items() if owned_resource(item.get('url'))]
    keep = next((item for item in items if item['url'] == expected and item.get('type') == 'module'), None)
    if keep is None:
        if items:
            keep = await resources.async_update_item(items[0]['id'], {'url': expected, 'res_type': 'module'})
        else:
            keep = await resources.async_create_item({'url': expected, 'res_type': 'module'})
    for item in items:
        if item['id'] != keep['id']:
            await resources.async_delete_item(item['id'])

async def remove_resource(hass):
    resources = await storage_resources(hass)
    if resources is not None:
        for item in list(resources.async_items()):
            if owned_resource(item.get('url')):
                await resources.async_delete_item(item['id'])

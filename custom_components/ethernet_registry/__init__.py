"""Home Assistant adapter v1.2 for the hardware-independent Ethernet registry."""
from __future__ import annotations

import asyncio
import copy
import logging
from pathlib import Path
import re
import time

# HA 2026.11 uses probatio for WebSocket schemas. Older releases use voluptuous.
try:
    import probatio as vol
except ImportError:
    import voluptuous as vol
import yaml
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .registry import Registry, RegistryError, atomic_write, read_json, require

DOMAIN = 'ethernet_registry'
_LOGGER = logging.getLogger(__name__)
SCHEMA_FILE = Path(__file__).with_name('schema.json')
CONFIG_SCHEMA = vol.Schema({vol.Optional(DOMAIN): vol.Schema({
    vol.Optional('seed_file', default='ethernet_port_test_registry.yaml'): str,
})}, extra=vol.ALLOW_EXTRA)


class UniqueYamlLoader(yaml.SafeLoader):
    """Reject duplicate keys rather than silently discarding a cluster."""


def construct_mapping(loader, node):
    loader.flatten_mapping(node)
    out = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if not isinstance(key, str):
            raise RegistryError('YAML mapping keys must be strings')
        require(key not in out, f'Duplicate YAML key: {key}')
        out[key] = loader.construct_object(value_node, deep=True)
    return out


UniqueYamlLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)


def load_yaml(path):
    with open(path, encoding='utf-8') as stream:
        return yaml.load(stream, Loader=UniqueYamlLoader) or {}


class Manager:
    def __init__(self, hass, seed_file):
        self.hass = hass
        self.path = Path(hass.config.path('ethernet_network_registry.json'))
        require(re.fullmatch(r'[a-zA-Z0-9_.-]+\.ya?ml', seed_file) is not None, 'seed_file must be a YAML filename in /config')
        self.seed = Path(hass.config.path(seed_file))
        self.lock = asyncio.Lock()
        self.listeners = set()
        self.refresh_times = {}
        self.registry = None
        self.data = None

    def load(self):
        self.registry = Registry(read_json(SCHEMA_FILE))
        original = read_json(self.path) if self.path.exists() else None
        if original is not None:
            # Fail closed on corruption; never replace existing data with defaults.
            data = self.registry.normalize(original)
        else:
            data = self.registry.empty()
            if self.seed.exists():
                data = self.registry.merge_yaml(data, load_yaml(self.seed))
        # Optional, explicit add-only package. It is not part of the hardware adapter.
        # It must contain new IDs only; it may associate new clusters with existing
        # switches but may not replace any existing switch or cluster definition.
        additions = self.path.with_name('ethernet_registry_additions.yaml')
        applied = False
        if additions.exists():
            try:
                document = load_yaml(additions)
                require(isinstance(document,dict),'Additions must be a mapping')
                existing=set(data['switches'])|set(data['clusters'])
                proposed=set(document.get('switches',{}))|set(document.get('clusters',{}))
                require(not existing&proposed, 'Additions contain existing IDs: '+', '.join(sorted(existing&proposed)))
                data=self.registry.merge_yaml(data,document)
                applied=True
            except (RegistryError,OSError,ValueError,TypeError,KeyError,yaml.YAMLError):
                _LOGGER.exception('Add-only Ethernet registry import rejected; existing configuration preserved')
        updates = self.path.with_name('ethernet_registry_updates.yaml')
        updated = False
        if updates.exists():
            try:
                data=self.registry.merge_updates(data,load_yaml(updates))
                updated=True
            except (RegistryError,OSError,ValueError,TypeError,KeyError,yaml.YAMLError):
                _LOGGER.exception('Ethernet registry update rejected; existing configuration preserved')
        if data != original:
            if original is not None:
                data['revision']=original.get('revision',0)+1
            atomic_write(self.path,data)
        if applied:
            # Rename only after durable commit; retain the exact input as a backup.
            try:
                target=additions.with_suffix('.yaml.applied')
                n=1
                while target.exists():
                    target=additions.with_suffix(f'.yaml.applied.{n}'); n+=1
                additions.rename(target)
            except OSError:
                _LOGGER.warning('Additions committed, but could not rename %s',additions.name)
        if updated:
            try:
                target=updates.with_suffix('.yaml.applied')
                n=1
                while target.exists():
                    target=updates.with_suffix(f'.yaml.applied.{n}'); n+=1
                updates.rename(target)
            except OSError:
                _LOGGER.warning('Updates committed, but could not rename %s',updates.name)
        return data

    def reserve_system_refresh(self, switch_id, fields):
        require(switch_id in self.data['switches'], 'Unknown switch')
        sw = self.data['switches'][switch_id]
        require(sw['used_for']=='switch','System refresh is switch-only')
        require(isinstance(fields,list) and 1<=len(fields)<=128 and all(isinstance(k,str) and sw['sensors'].get(k) and k!='power_control' for k in fields),'Invalid system refresh fields')
        now = time.monotonic()
        self.refresh_times={k:at for k,at in self.refresh_times.items() if now-at<60}
        admitted=set(); allowed=[]
        for k in dict.fromkeys(fields):
            entity=sw['sensors'][k].split(':',1)[0]
            if entity in admitted or entity not in self.refresh_times:
                admitted.add(entity); self.refresh_times[entity]=now; allowed.append(k)
        return {'fields':allowed,'minimum_interval':60}

    def snapshot(self):
        return copy.deepcopy(self.data)

    @callback
    def notify(self):
        for listener in tuple(self.listeners):
            try:
                listener({'revision': self.data['revision']})
            except Exception:
                _LOGGER.exception('Registry subscription notification failed')

    async def commit(self, candidate):
        candidate['revision'] = self.data['revision'] + 1
        # A single lock serializes writes. Keep the operation alive through a
        # cancelled caller so disk and in-memory revisions cannot diverge.
        task = asyncio.ensure_future(self.hass.async_add_executor_job(atomic_write, self.path, candidate))
        try:
            await asyncio.shield(task)
        except asyncio.CancelledError:
            await task
            self.data = candidate
            self.notify()
            raise
        self.data = candidate
        self.notify()

    async def mutate(self, action, payload, expected_revision):
        async with self.lock:
            require(type(expected_revision) is int and expected_revision == self.data['revision'], 'Registry revision conflict; reload and retry')
            candidate, result = self.registry.apply(self.data, action, payload)
            if action != 'preview_vlans':
                await self.commit(candidate)
            return {'registry': self.snapshot(), 'result': result}

    async def yaml_operation(self, write, expected_revision):
        async with self.lock:
            require(type(expected_revision) is int and expected_revision == self.data['revision'], 'Registry revision conflict; reload and retry')
            document = await self.hass.async_add_executor_job(load_yaml, self.seed)
            candidate = self.registry.merge_yaml(self.data, document)
            if write:
                await self.commit(candidate)
            return {'registry': self.snapshot() if write else candidate, 'written': write}


@websocket_api.websocket_command({'type': DOMAIN + '/get'})
@callback
def ws_get(hass, connection, msg):
    manager = hass.data[DOMAIN]
    connection.send_result(msg['id'], {'registry': manager.snapshot(), 'schema': copy.deepcopy(manager.registry.schema)})


@websocket_api.websocket_command({'type': DOMAIN + '/reserve_system_refresh',
    vol.Required('switch_id'): str, vol.Required('fields'): list})
@callback
def ws_reserve_system_refresh(hass, connection, msg):
    # Does not call services or communicate with hardware. The frontend still
    # needs normal HA permissions for any requested refresh.
    try:
        connection.send_result(msg['id'],hass.data[DOMAIN].reserve_system_refresh(msg['switch_id'],msg['fields']))
    except RegistryError as err:
        connection.send_error(msg['id'],'invalid_config',str(err))


@websocket_api.websocket_command({'type': DOMAIN + '/subscribe'})
@callback
def ws_subscribe(hass, connection, msg):
    manager = hass.data[DOMAIN]
    @callback
    def changed(event):
        connection.send_event(msg['id'], event)
    manager.listeners.add(changed)
    connection.subscriptions[msg['id']] = lambda: manager.listeners.discard(changed)
    connection.send_result(msg['id'])
    changed({'revision': manager.data['revision']})


@websocket_api.websocket_command({'type': DOMAIN + '/mutate',
    vol.Required('action'): str, vol.Required('payload'): dict,
    vol.Required('expected_revision'): int})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_mutate(hass, connection, msg):
    try:
        result = await hass.data[DOMAIN].mutate(msg['action'], msg['payload'], msg['expected_revision'])
        connection.send_result(msg['id'], result)
    except RegistryError as err:
        connection.send_error(msg['id'], 'invalid_config', str(err))
    except (OSError, ValueError, TypeError, KeyError) as err:
        _LOGGER.exception('Registry operation failed')
        connection.send_error(msg['id'], 'registry_error', str(err))


@websocket_api.websocket_command({'type': DOMAIN + '/validate_yaml', vol.Required('expected_revision'): int})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_validate_yaml(hass, connection, msg):
    await _yaml_response(hass, connection, msg, False)


@websocket_api.websocket_command({'type': DOMAIN + '/import_yaml', vol.Required('expected_revision'): int})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_import_yaml(hass, connection, msg):
    await _yaml_response(hass, connection, msg, True)


async def _yaml_response(hass, connection, msg, write):
    try:
        result = await hass.data[DOMAIN].yaml_operation(write, msg['expected_revision'])
        connection.send_result(msg['id'], result)
    except (RegistryError, OSError, ValueError, TypeError, KeyError, yaml.YAMLError) as err:
        connection.send_error(msg['id'], 'invalid_config', str(err))


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    try:
        manager = Manager(hass, (config.get(DOMAIN) or {}).get('seed_file','ethernet_port_test_registry.yaml'))
        manager.data = await hass.async_add_executor_job(manager.load)
    except (RegistryError, OSError, ValueError, TypeError, KeyError, yaml.YAMLError):
        _LOGGER.exception('Ethernet Registry setup failed; existing data not overwritten')
        return False
    hass.data[DOMAIN] = manager
    for command in (ws_get, ws_subscribe, ws_mutate, ws_validate_yaml, ws_import_yaml, ws_reserve_system_refresh):
        websocket_api.async_register_command(hass, command)
    _LOGGER.info('Ethernet Registry loaded: %d switches, %d clusters, revision %d',
        len(manager.data['switches']),len(manager.data['clusters']),manager.data['revision'])
    return True

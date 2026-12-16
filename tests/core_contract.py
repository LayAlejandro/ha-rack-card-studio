"""Core 2026.12.0 contract checks using the installed Home Assistant package.

Run only in the Core CI job. Uses actual Core config entry, service registry,
WebSocket command registration and event bus. HTTP listener, Lovelace collection
and bootstrap scheduling are isolated; this is not a full HA installation test.
"""
from importlib.metadata import version
from pathlib import Path
import sys
import tempfile
from types import MappingProxyType, SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from homeassistant.config_entries import ConfigEntries, ConfigEntry, SOURCE_USER
from homeassistant.core import Context, HomeAssistant, SupportsResponse
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.components import websocket_api

from custom_components import rackcardstudio as rcs
from custom_components.rackcardstudio.config_flow import RackCardStudioConfigFlow


class CoreContract(unittest.IsolatedAsyncioTestCase):
    async def test_core_configuration_actions_and_lifecycle(self):
        self.assertEqual(version('homeassistant'), '2026.12.0')
        self.assertGreaterEqual(sys.version_info[:3], (3, 14, 2))
        with tempfile.TemporaryDirectory() as directory:
            hass = HomeAssistant(directory)
            self.addCleanup(hass.import_executor.shutdown, wait=True)
            hass.config_entries = manager = ConfigEntries(hass, {})
            hass.http = SimpleNamespace(async_register_static_paths=AsyncMock())
            hass.auth = SimpleNamespace(async_get_user=AsyncMock(return_value=SimpleNamespace(is_admin=False)))
            flow = RackCardStudioConfigFlow()
            flow.hass, flow.handler, flow.flow_id = hass, rcs.DOMAIN, 'rcs-core-contract'
            flow.context = {'source': SOURCE_USER}
            initial = await flow.async_step_user()
            self.assertEqual(initial['type'], FlowResultType.FORM)
            self.assertEqual(initial['step_id'], 'user')
            result = await flow.async_step_user({})
            self.assertEqual(result['type'], FlowResultType.CREATE_ENTRY)
            self.assertEqual(result['description'], 'default')
            self.assertEqual(result['data'], {})
            entry = ConfigEntry(domain=rcs.DOMAIN, title=result['title'], data=result['data'],
                                options=result['options'], version=result['version'], minor_version=result['minor_version'],
                                source=SOURCE_USER, unique_id=None, discovery_keys=MappingProxyType({}), subentries_data=None)
            # Use real manager add/update, without bootstrapping the entire HA dependency graph.
            with patch.object(manager, 'async_setup', AsyncMock(return_value=True)), \
                 patch.object(manager, 'async_update_issues'), patch.object(manager, '_async_schedule_save'):
                await manager.async_add(entry)
                self.assertFalse(entry.pref_disable_polling)
                result['result'] = entry
                self.assertIs(await flow.async_on_create_entry(result), result)
                self.assertTrue(entry.pref_disable_polling)
                for data in (None, {}):
                    duplicate = await flow.async_step_user(data)
                    self.assertEqual(duplicate['type'], FlowResultType.ABORT)
                    self.assertEqual(duplicate['reason'], 'already_configured')
                manager.async_update_entry(entry, pref_disable_polling=False)
                self.assertFalse(entry.pref_disable_polling)
                # Real Core service and WebSocket registration; isolate Lovelace resource management.
                with patch.object(rcs, 'ensure_resource', AsyncMock()) as ensure, \
                     patch.object(rcs, 'remove_resource', AsyncMock()) as remove:
                    self.assertTrue(await rcs.async_setup(hass, {}))
                    self.assertTrue(await rcs.async_setup(hass, {}))
                    hass.http.async_register_static_paths.assert_awaited_once()
                    self.assertIn('rackcardstudio/view', hass.data[websocket_api.DOMAIN])
                    self.assertIn('rackcardstudio/subscribe', hass.data[websocket_api.DOMAIN])
                    self.assertTrue(await rcs.async_setup_entry(hass, entry))
                    self.assertTrue(all(hass.services.has_service(rcs.DOMAIN, op) for op in rcs.OPERATIONS))
                    self.assertEqual(hass.services.supports_response(rcs.DOMAIN,'query'), SupportsResponse.ONLY)
                    self.assertEqual(hass.services.supports_response(rcs.DOMAIN,'create'), SupportsResponse.OPTIONAL)
                    payload = {'request_id':'core-create','items':[{'category':'clusters','type':'pp','record':{'cluster_name':'Core test cluster','rows':1,'columns':2}}]}
                    async def call(action, data, **kwargs):
                        return await hass.services.async_call(rcs.DOMAIN, action, data, blocking=True, return_response=True, **kwargs)
                    created = await call('create', payload)
                    identifier = created['results'][0]['id']
                    with self.assertRaises(ServiceValidationError):
                        await call('create', {'request_id':'invalid'})
                    with self.assertRaises(Unauthorized):
                        await call('query', {}, context=Context(user_id='unauthorized-test'))
                    query = await call('query', {'id':identifier})
                    self.assertEqual(query['components']['clusters'][0]['cluster_name'],'Core test cluster')
                    self.assertTrue(await rcs.async_unload_entry(hass, entry))
                    self.assertFalse(any(hass.services.has_service(rcs.DOMAIN, op) for op in rcs.OPERATIONS))
                    self.assertTrue(await rcs.async_setup_entry(hass, entry))
                    self.assertEqual(ensure.await_count, 2)
                    self.assertFalse(entry.pref_disable_polling)
                    self.assertEqual((await call('query',{'id':identifier}))['revision'],created['revision'])
                    registry = Path(directory)/'rackcardstudio_registry.json'
                    before = registry.read_bytes()
                    self.assertTrue(await rcs.async_unload_entry(hass, entry))
                    await rcs.async_remove_entry(hass, entry)
                    remove.assert_awaited_once_with(hass)
                    self.assertEqual(registry.read_bytes(),before)
            await hass.async_block_till_done()


if __name__ == '__main__':
    unittest.main(verbosity=2)

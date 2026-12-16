"""Home Assistant adapter for the RackCardStudio registry."""
from functools import partial
from .frontend_resources import release_version, register_static, ensure_resource, remove_resource
import logging

DOMAIN = 'rackcardstudio'
_LOGGER = logging.getLogger(__name__)
OPERATIONS = ('create','import','update','replace','delete','query','export','export_unit','import_unit','export_component','import_component','backup','restore_backup')


def _validate_config(config):
    """Use Home Assistant's config-entry-only schema when validating YAML."""
    from homeassistant.helpers import config_validation as cv

    return cv.config_entry_only_config_schema(DOMAIN)(config)


CONFIG_SCHEMA = _validate_config


async def async_setup(hass, config):
    """Register the static routes and WebSocket commands once per HA process."""
    if DOMAIN in hass.data:
        return True
    import probatio
    from homeassistant.core import SupportsResponse, callback
    from homeassistant.components import websocket_api
    from homeassistant.auth.permissions.const import POLICY_READ
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
    from homeassistant.helpers.service import async_register_admin_service
    from .registry.messages import message, error_details
    from .registry.storage import StorageError, DurabilityError
    from .registry.validation import ValidationError, require
    from .registry.yaml_input import load_items
    from .registry.views import component_view

    version = await hass.async_add_executor_job(release_version)
    await register_static(hass, version)
    hass.data[DOMAIN] = {'version': version, 'registry': None}

    def dispatch(registry, operation, data):
        if operation in ('export_unit','export_component'):
            require(set(data) == {'id'}, 'Provide a component ID')
            return getattr(registry,operation)(data['id'])
        if operation == 'backup':
            require(set(data)<= {'id'}, 'Backup accepts an optional component ID')
            return registry.backup(data.get('id'))
        if operation in ('query', 'export'):
            require(set(data) <= {'category','type','id','include_generic'}, message('registry_unknown_query_export_field'))
            filters = { {'type':'type_code','id':'identifier'}.get(k,k): v for k,v in data.items() }
            return getattr(registry, operation)(**filters)
        require(set(data) <= {'request_id','items','yaml','expected_revision'}, message('registry_unknown_operation_field'))
        require('request_id' in data and ('items' in data) != ('yaml' in data),
                message('registry_provide_request_id_and_exactly_one_of_items_or_yaml'))
        items = data['items'] if 'items' in data else load_items(data['yaml'])
        return registry.execute(operation, request_id=data['request_id'], items=items,
                                expected_revision=data.get('expected_revision'))

    def handler_for(operation):
        async def handler(call):
            registry = hass.data[DOMAIN]['registry']
            if registry is None:
                raise HomeAssistantError('RackCardStudio is not configured or is unloaded')
            try:
                result = await hass.async_add_executor_job(partial(dispatch, registry, operation, dict(call.data)))
            except DurabilityError as exc:
                _LOGGER.error('Registry operation failed: %s', exc)
                raise HomeAssistantError(**error_details(exc, 'registry_failure')) from exc
            except StorageError as exc:
                _LOGGER.error('Registry operation failed: %s', exc)
                raise HomeAssistantError(**error_details(exc, 'registry_failure')) from exc
            except (ValidationError, ValueError, TypeError, RecursionError) as exc:
                _LOGGER.warning('Invalid registry request: %s', exc)
                raise ServiceValidationError(**error_details(exc)) from exc
            if operation not in ('query','export','export_unit','export_component','backup') and not result['replayed']:
                hass.bus.async_fire('rackcardstudio_registry_changed', {'revision':result['revision']}, context=call.context)
            return result if call.return_response else None
        return handler

    def register_actions():
        action_schema = probatio.Schema({}, extra=probatio.ALLOW_EXTRA)
        for operation in OPERATIONS:
            async_register_admin_service(hass, DOMAIN, operation, handler_for(operation), schema=action_schema,
                supports_response=SupportsResponse.ONLY if operation in ('query','export','export_unit','export_component','backup') else SupportsResponse.OPTIONAL)
    hass.data[DOMAIN]['register_actions'] = register_actions

    @websocket_api.websocket_command({probatio.Required('type'): DOMAIN + '/view', probatio.Required('component_id'): str})
    @websocket_api.async_response
    async def ws_view(hass, connection, msg):
        registry = hass.data[DOMAIN]['registry']
        if registry is None:
            connection.send_error(msg['id'], 'not_loaded', 'RackCardStudio is not configured or is unloaded')
            return
        try:
            state = await hass.async_add_executor_job(registry.store.read)
            user = connection.user
            result = component_view(state, registry.schemas, msg['component_id'],
                                    lambda entity: user.is_admin or user.permissions.check_entity(entity, POLICY_READ))
        except (StorageError, ValidationError, ValueError, TypeError) as exc:
            _LOGGER.warning('Registry view failed: %s', exc)
            details = error_details(exc, 'registry_failure' if isinstance(exc, StorageError) else 'invalid_request')
            safe_message = str(exc) if not isinstance(exc, StorageError) else 'Registry view unavailable'
            connection.send_error(msg['id'], 'invalid_config', safe_message, **details)
            return
        if registry is not hass.data[DOMAIN]['registry']:
            connection.send_error(msg['id'], 'not_loaded', 'RackCardStudio is not configured or is unloaded')
            return
        connection.send_result(msg['id'], result)

    @websocket_api.websocket_command({probatio.Required('type'): DOMAIN + '/subscribe'})
    @callback
    def ws_subscribe(hass, connection, msg):
        if hass.data[DOMAIN]['registry'] is None:
            connection.send_error(msg['id'], 'not_loaded', 'RackCardStudio is not configured or is unloaded')
            return
        @callback
        def changed(event):
            if hass.data[DOMAIN]['registry'] is not None:
                connection.send_event(msg['id'], {'revision': event.data['revision']})
        connection.subscriptions[msg['id']] = hass.bus.async_listen('rackcardstudio_registry_changed', changed)
        connection.send_result(msg['id'])

    websocket_api.async_register_command(hass, ws_view)
    websocket_api.async_register_command(hass, ws_subscribe)
    return True


async def async_setup_entry(hass, entry):
    """Activate the single config entry and register its services and resource."""
    from homeassistant.exceptions import ConfigEntryNotReady
    from .registry.storage import RegistryStore, StorageError
    from .registry.operations import RegistryOperations

    def initialize():
        store = RegistryStore(hass.config.path('rackcardstudio_registry.json'))
        state = store.read()
        return RegistryOperations(store), state['revision']

    state = hass.data[DOMAIN]
    try:
        registry, revision = await hass.async_add_executor_job(initialize)
    except (StorageError, ValueError, OSError) as exc:
        _LOGGER.error('Cannot initialize RackCardStudio registry: %s', exc)
        raise ConfigEntryNotReady('Cannot initialize RackCardStudio registry') from exc
    state['registry'] = registry
    try:
        await ensure_resource(hass, state['version'])
        state['register_actions']()
    except Exception as exc:
        state['registry'] = None
        for operation in OPERATIONS:
            hass.services.async_remove(DOMAIN, operation)
        _LOGGER.exception('Cannot activate RackCardStudio')
        raise ConfigEntryNotReady('Cannot activate RackCardStudio') from exc
    entry.runtime_data = registry
    # Existing dashboard subscriptions may still be active after a reload.
    if state.get('activated'):
        hass.bus.async_fire('rackcardstudio_registry_changed', {'revision': revision})
    state['activated'] = True
    return True


async def async_unload_entry(hass, entry):
    """Deactivate services; keep persistent registry and static routes intact."""
    hass.data[DOMAIN]['registry'] = None
    for operation in OPERATIONS:
        hass.services.async_remove(DOMAIN, operation)
    return True


async def async_remove_entry(hass, entry):
    """Remove our dashboard resource only; never remove user registry data."""
    await remove_resource(hass)

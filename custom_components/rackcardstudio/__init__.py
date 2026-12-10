"""Home Assistant adapter for the RackCardStudio registry."""
from functools import partial
import logging

DOMAIN = 'rackcardstudio'
_LOGGER = logging.getLogger(__name__)

async def async_setup(hass, config):
    """Register administrator-only registry actions and initialize the catalog."""
    import probatio
    from homeassistant.core import SupportsResponse, callback
    from homeassistant.components import websocket_api
    from homeassistant.auth.permissions.const import POLICY_READ
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
    from homeassistant.helpers.service import async_register_admin_service
    from .registry.messages import message, error_details
    from .registry.storage import RegistryStore, StorageError, DurabilityError
    from .registry.operations import RegistryOperations
    from .registry.validation import ValidationError, require
    from .registry.yaml_input import load_items
    from .registry.views import component_view

    def initialize():
        store = RegistryStore(hass.config.path('rackcardstudio_registry.json'))
        store.read()
        return RegistryOperations(store)

    try:
        registry = await hass.async_add_executor_job(initialize)
    except (StorageError, ValueError, OSError) as exc:
        _LOGGER.error('Cannot initialize RackCardStudio registry: %s', exc)
        return False
    hass.data[DOMAIN] = registry

    def dispatch(operation, data):
        if operation == 'export_unit':
            require(set(data) == {'id'}, message('registry_provide_a_unit_id'))
            return registry.export_unit(data['id'])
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
            try:
                result = await hass.async_add_executor_job(partial(dispatch, operation, dict(call.data)))
            except DurabilityError as exc:
                _LOGGER.error('Registry operation failed: %s', exc)
                raise HomeAssistantError(**error_details(exc, 'registry_failure')) from exc
            except StorageError as exc:
                _LOGGER.error('Registry operation failed: %s', exc)
                raise HomeAssistantError(**error_details(exc, 'registry_failure')) from exc
            except (ValidationError, ValueError, TypeError, RecursionError) as exc:
                _LOGGER.warning('Invalid registry request: %s', exc)
                raise ServiceValidationError(**error_details(exc)) from exc
            if operation not in ('query','export','export_unit') and not result['replayed']:
                hass.bus.async_fire('rackcardstudio_registry_changed', {'revision':result['revision']}, context=call.context)
            return result if call.return_response else None
        return handler

    action_schema = probatio.Schema({}, extra=probatio.ALLOW_EXTRA)
    for operation in ('create','import','update','replace','delete','query','export','export_unit','import_unit'):
        async_register_admin_service(hass, DOMAIN, operation, handler_for(operation), schema=action_schema,
            supports_response=SupportsResponse.ONLY if operation in ('query','export','export_unit') else SupportsResponse.OPTIONAL)
    @websocket_api.websocket_command({probatio.Required('type'): DOMAIN + '/view', probatio.Required('component_id'): str})
    @websocket_api.async_response
    async def ws_view(hass, connection, msg):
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
        connection.send_result(msg['id'], result)

    @websocket_api.websocket_command({probatio.Required('type'): DOMAIN + '/subscribe'})
    @callback
    def ws_subscribe(hass, connection, msg):
        @callback
        def changed(event):
            connection.send_event(msg['id'], {'revision': event.data['revision']})
        connection.subscriptions[msg['id']] = hass.bus.async_listen('rackcardstudio_registry_changed', changed)
        connection.send_result(msg['id'])

    websocket_api.async_register_command(hass, ws_view)
    websocket_api.async_register_command(hass, ws_subscribe)
    return True

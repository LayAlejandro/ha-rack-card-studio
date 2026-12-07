"""Home Assistant adapter for the RackCardStudio registry."""
from functools import partial
import logging

DOMAIN = 'rackcardstudio'
_LOGGER = logging.getLogger(__name__)

async def async_setup(hass, config):
    """Register administrator-only registry actions and initialize the catalog."""
    import probatio
    from homeassistant.core import SupportsResponse
    from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
    from homeassistant.helpers.service import async_register_admin_service
    from .registry.storage import RegistryStore, StorageError, DurabilityError
    from .registry.operations import RegistryOperations
    from .registry.validation import ValidationError, require
    from .registry.yaml_input import load_items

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
        if operation in ('query', 'export'):
            require(set(data) <= {'category','type','id','include_generic'}, 'Unknown query/export field')
            filters = { {'type':'type_code','id':'identifier'}.get(k,k): v for k,v in data.items() }
            return getattr(registry, operation)(**filters)
        require(set(data) <= {'request_id','items','yaml','expected_revision'}, 'Unknown operation field')
        require('request_id' in data and ('items' in data) != ('yaml' in data),
                'Provide request_id and exactly one of items or yaml')
        items = data['items'] if 'items' in data else load_items(data['yaml'])
        return registry.execute(operation, request_id=data['request_id'], items=items,
                                expected_revision=data.get('expected_revision'))

    def handler_for(operation):
        async def handler(call):
            try:
                result = await hass.async_add_executor_job(partial(dispatch, operation, dict(call.data)))
            except DurabilityError as exc:
                raise HomeAssistantError(str(exc)) from exc
            except StorageError as exc:
                raise HomeAssistantError(str(exc)) from exc
            except (ValidationError, ValueError, TypeError, RecursionError) as exc:
                raise ServiceValidationError(str(exc)) from exc
            if operation not in ('query','export') and not result['replayed']:
                hass.bus.async_fire('rackcardstudio_registry_changed', {'revision':result['revision']}, context=call.context)
            return result if call.return_response else None
        return handler

    action_schema = probatio.Schema({}, extra=probatio.ALLOW_EXTRA)
    for operation in ('create','import','update','replace','delete','query','export'):
        async_register_admin_service(hass, DOMAIN, operation, handler_for(operation), schema=action_schema,
            supports_response=SupportsResponse.ONLY if operation in ('query','export') else SupportsResponse.OPTIONAL)
    return True

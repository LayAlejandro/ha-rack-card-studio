"""Schema-dispatched, read-only component projections for dashboard rendering."""
from .identifiers import parse_id
from .validation import require
from .messages import message


def component_view(state, schemas, identifier, can_read):
    identity = parse_id(schemas.common, identifier)
    implementation = schemas.implementation(identity.category)
    project = getattr(implementation, 'view', None)
    require(project is not None, message('registry_no_dashboard_view_for_this_component_category'))
    from .layout_rules import filter_entities
    return filter_entities(project(state, schemas.common, identifier, can_read), can_read)

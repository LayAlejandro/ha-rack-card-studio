"""Schema-dispatched, read-only component projections for dashboard rendering."""
from .identifiers import parse_id
from .validation import require


def component_view(state, schemas, identifier, can_read):
    identity = parse_id(schemas.common, identifier)
    implementation = schemas.implementation(identity.category)
    project = getattr(implementation, 'view', None)
    require(project is not None, 'No dashboard view for this component category')
    return project(state, schemas.common, identifier, can_read)

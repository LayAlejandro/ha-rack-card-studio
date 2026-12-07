"""Strict optional raw YAML input; direct action data is already parsed by HA."""
import yaml
from .validation import ValidationError, require, validate_json_value

class UniqueLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise ValidationError('YAML aliases are not supported; use registry @aliases in reference fields')
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=True)
            require(type(key) is str, 'YAML mapping keys must be strings')
            require(key not in result, f'Duplicate YAML key: {key}')
            result[key] = self.construct_object(value_node, deep=True)
        return result


def load_items(text):
    require(type(text) is str and len(text.encode('utf-8')) <= 1024*1024, 'YAML input must be text of at most 1 MiB')
    try:
        value = yaml.load(text, Loader=UniqueLoader)
        validate_json_value(value)
    except (yaml.YAMLError, RecursionError, UnicodeError) as exc:
        raise ValidationError(f'Invalid YAML: {exc}') from exc
    require(type(value) is list, 'Raw YAML must be a list of operation items')
    return value

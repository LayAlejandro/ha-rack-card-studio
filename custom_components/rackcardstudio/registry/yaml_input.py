"""Strict optional raw YAML input; direct action data is already parsed by HA."""
import yaml
from .validation import ValidationError, require, validate_json_value
from .messages import message

class UniqueLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise ValidationError(message('registry_yaml_aliases_are_not_supported_use_registry_aliases_in_reference_fields'))
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=True)
            require(type(key) is str, message('registry_yaml_mapping_keys_must_be_strings'))
            require(key not in result, message('registry_duplicate_yaml_key_value', p1=key))
            result[key] = self.construct_object(value_node, deep=True)
        return result


def load_items(text):
    require(type(text) is str and len(text.encode('utf-8')) <= 1024*1024, message('registry_yaml_input_must_be_text_of_at_most_1_mib'))
    try:
        value = yaml.load(text, Loader=UniqueLoader)
        validate_json_value(value)
    except (yaml.YAMLError, RecursionError, UnicodeError) as exc:
        raise ValidationError(message('registry_invalid_yaml_value', diagnostic=f"Invalid YAML: {exc}")) from exc
    require(type(value) is list, message('registry_raw_yaml_must_be_a_list_of_operation_items'))
    return value

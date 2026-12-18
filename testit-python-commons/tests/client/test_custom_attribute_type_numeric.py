from adapters_api.model.custom_attribute_type import CustomAttributeType

from testit_python_commons.client.api_client import _ensure_custom_attribute_type_numeric


def test_ensure_custom_attribute_type_numeric_adds_missing_value():
    values = CustomAttributeType.allowed_values[('value',)]
    removed = values.pop('NUMERIC', None)

    try:
        assert 'numeric' not in values.values()
        _ensure_custom_attribute_type_numeric()
        assert values['NUMERIC'] == 'numeric'
        assert CustomAttributeType('numeric').value == 'numeric'
    finally:
        if removed is None:
            values.pop('NUMERIC', None)
        else:
            values['NUMERIC'] = removed

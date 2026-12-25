import pytest

from types import SimpleNamespace

from testit_adapter_pytest.utils import (
    collect_parameters_in_string_attribute,
    get_all_parameters,
    get_failure_message_from_report,
    get_parameter,
    get_skip_message_from_report,
)


class _FakeItem:
    def __init__(self, callspec_params=None, test_properties=None):
        if callspec_params is not None:
            self.callspec = type('CallSpec', (), {'params': callspec_params})()
        if test_properties is not None:
            self.test_properties = test_properties


def test_expand_dict_keys_from_fixture_params():
    item = _FakeItem(callspec_params={
        'users_prepare_fixture_all_active_param': {
            'user_type': 'viewer',
            'nnumber': 3,
        },
    })
    params = get_all_parameters(item)

    assert params['user_type'] == 'viewer'
    assert params['users_prepare_fixture_all_active_param']['user_type'] == 'viewer'


def test_placeholder_user_type_from_fixture_dict_param():
    item = _FakeItem(callspec_params={
        'users_prepare_fixture_all_active_param': {'user_type': 'consultant'},
    })
    result = collect_parameters_in_string_attribute(
        'Получение Информации о (positive) [{user_type}]',
        get_all_parameters(item),
    )

    assert result == 'Получение Информации о (positive) [consultant]'


def test_bracket_syntax_with_underscore_key():
    params = {'fixture_param': {'user_type': 'admin'}}
    assert get_parameter('fixture_param[user_type]', params) == 'admin'


def test_top_level_param_not_overwritten_by_dict_expand():
    item = _FakeItem(callspec_params={
        'user_type': 'from_parametrize',
        'fixture_param': {'user_type': 'from_dict'},
    })
    params = get_all_parameters(item)

    assert params['user_type'] == 'from_parametrize'


def test_get_skip_message_from_parametrize_skip_report():
    report = type('Report', (), {
        'skipped': True,
        'outcome': 'skipped',
        'longrepr': (
            '/path/tests/test_annotations.py',
            141,
            'Skipped: bug test',
        ),
    })()

    assert get_skip_message_from_report(report) == (
        "('/path/tests/test_annotations.py', 141, 'Skipped: bug test')"
    )


def test_get_failure_message_prefers_reprcrash_message():
    report = SimpleNamespace(
        longrepr=SimpleNamespace(
            reprcrash=SimpleNamespace(message='AssertionError: Девочки, вы упали'),
        ),
        longreprtext='full\ntraceback\nAssertionError: Девочки, вы упали',
    )

    assert get_failure_message_from_report(report) == (
        'AssertionError: Девочки, вы упали'
    )


def test_get_failure_message_falls_back_to_longreprtext():
    report = SimpleNamespace(
        longrepr=SimpleNamespace(),
        longreprtext='E   AssertionError: fallback',
    )

    assert get_failure_message_from_report(report) == 'E   AssertionError: fallback'


def test_get_failure_message_none_report_returns_none():
    assert get_failure_message_from_report(None) is None
    assert get_failure_message_from_report(SimpleNamespace(longrepr=None, longreprtext=None)) is None


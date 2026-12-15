from types import SimpleNamespace
from unittest.mock import MagicMock

from testit_adapter_appium.driver_holder import AppiumDriverHolder
from testit_adapter_appium import plugin
from testit_adapter_appium.listener import AppiumListener


def test_pytest_configure_sets_listener():
    config = SimpleNamespace()
    plugin.pytest_configure(config)
    assert isinstance(config._tms_appium_listener, AppiumListener)


def test_pytest_unconfigure_clears_holder_and_listener():
    AppiumDriverHolder.set_driver(object())
    config = SimpleNamespace(_tms_appium_listener=AppiumListener())
    plugin.pytest_unconfigure(config)
    assert AppiumDriverHolder.get_driver() is None
    assert not hasattr(config, '_tms_appium_listener')


def test_tms_appium_listener_fixture_body():
    listener = AppiumListener()
    config = SimpleNamespace(_tms_appium_listener=listener)
    # Fixture is registered with pytest; call the underlying function.
    fn = getattr(plugin.tms_appium_listener, '__wrapped__', None) or plugin.tms_appium_listener
    assert fn(config) is listener


def test_appium_driver_fixture_body():
    driver = object()
    AppiumDriverHolder.set_driver(driver)
    try:
        fn = getattr(plugin.appium_driver, '__wrapped__', None) or plugin.appium_driver
        assert fn() is driver
    finally:
        AppiumDriverHolder.clear()


def test_makereport_calls_on_fail_for_failed_call():
    listener = MagicMock()
    item = SimpleNamespace(config=SimpleNamespace(_tms_appium_listener=listener))
    report = SimpleNamespace(when='call', failed=True)
    outcome = MagicMock()
    outcome.get_result.return_value = report

    gen = plugin.pytest_runtest_makereport(item, None)
    gen.send(None)
    try:
        gen.send(outcome)
    except StopIteration:
        pass

    listener.on_fail.assert_called_once()


def test_makereport_skips_on_setup_or_passed():
    listener = MagicMock()
    item = SimpleNamespace(config=SimpleNamespace(_tms_appium_listener=listener))

    for when, failed in (('setup', True), ('call', False), ('teardown', True)):
        report = SimpleNamespace(when=when, failed=failed)
        outcome = MagicMock()
        outcome.get_result.return_value = report
        gen = plugin.pytest_runtest_makereport(item, None)
        gen.send(None)
        try:
            gen.send(outcome)
        except StopIteration:
            pass

    listener.on_fail.assert_not_called()


def test_makereport_without_listener_is_safe():
    item = SimpleNamespace(config=SimpleNamespace())
    report = SimpleNamespace(when='call', failed=True)
    outcome = MagicMock()
    outcome.get_result.return_value = report
    gen = plugin.pytest_runtest_makereport(item, None)
    gen.send(None)
    try:
        gen.send(outcome)
    except StopIteration:
        pass

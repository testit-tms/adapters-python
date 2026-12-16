from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from testit_adapter_appium.driver_holder import AppiumDriverHolder
from testit_adapter_appium.listener import AppiumListener


class FakeDriver:
    def __init__(self, page_source='<hierarchy/>', logs=None):
        self.page_source = page_source
        self._logs = logs or [{'level': 'INFO', 'timestamp': 1, 'message': 'hello'}]

    def get_screenshot_as_file(self, path):
        Path(path).write_bytes(b'png')
        return True

    def get_log(self, log_type):
        return self._logs


def test_fluent_toggles():
    listener = (
        AppiumListener()
        .save_screenshots(True)
        .save_page_source(True)
        .include_appium_steps(True)
        .save_logs('driver')
    )
    assert listener.save_screenshots_enabled is True
    assert listener.save_page_source_enabled is True
    assert listener.include_appium_steps_enabled is True
    assert listener.log_types == ['driver']


def test_set_driver_stores_in_holder():
    driver = object()
    AppiumListener().set_driver(driver)
    assert AppiumDriverHolder.get_driver() is driver
    AppiumDriverHolder.clear()


def test_before_command_noop_when_steps_disabled():
    listener = AppiumListener().include_appium_steps(False)
    with listener.before_command('tap'):
        pass


def test_before_command_uses_testit_step_when_enabled():
    @contextmanager
    def fake_step(title):
        yield title

    listener = AppiumListener().include_appium_steps(True)
    with patch('testit_adapter_appium.listener.testit.step', side_effect=fake_step) as step:
        with listener.before_command('tap'):
            pass
        step.assert_called_once_with('tap')


def test_on_fail_without_driver_is_noop():
    AppiumDriverHolder.clear()
    listener = AppiumListener().save_screenshots(True)
    with patch('testit_adapter_appium.listener.testit.addAttachments') as attach:
        listener.on_fail()
        attach.assert_not_called()


def test_on_fail_attaches_artifacts():
    AppiumDriverHolder.clear()
    driver = FakeDriver()
    listener = (
        AppiumListener()
        .set_driver(driver)
        .save_screenshots(True)
        .save_page_source(True)
        .save_logs('driver')
    )
    with patch('testit_adapter_appium.listener.testit.addAttachments') as attach:
        listener.on_fail()
        attach.assert_called_once()
        paths = attach.call_args[0][0]
        assert len(paths) == 3
        assert any(p.endswith('screenshot.png') for p in paths)
        assert any(p.endswith('page_source.xml') for p in paths)
        assert any('logs-driver.txt' in p for p in paths)
    AppiumDriverHolder.clear()


def test_resolve_driver_falls_back_to_holder():
    AppiumDriverHolder.clear()
    driver = FakeDriver()
    AppiumDriverHolder.set_driver(driver)
    listener = AppiumListener().save_screenshots(True)
    with patch('testit_adapter_appium.listener.testit.addAttachments') as attach:
        listener.on_fail()
        attach.assert_called_once()
    AppiumDriverHolder.clear()


def test_on_fail_skips_attach_when_no_artifacts():
    AppiumDriverHolder.clear()
    listener = AppiumListener().set_driver(FakeDriver())
    with patch('testit_adapter_appium.listener.testit.addAttachments') as attach:
        listener.on_fail()
        attach.assert_not_called()
    AppiumDriverHolder.clear()

from testit_adapter_appium.driver_holder import AppiumDriverHolder
from testit_adapter_appium.listener import AppiumListener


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

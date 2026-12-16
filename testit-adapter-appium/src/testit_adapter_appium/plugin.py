"""Pytest plugin: shared AppiumListener + attach artifacts on failure.

Toggles (screenshots, page source, …) are set in code via AppiumListener
fluent API (e.g. in conftest), not via CLI flags.
"""

import pytest

from testit_adapter_appium.driver_holder import AppiumDriverHolder
from testit_adapter_appium.listener import AppiumListener


def pytest_configure(config):
    config._tms_appium_listener = AppiumListener()  # noqa: SLF001


def pytest_unconfigure(config):
    AppiumDriverHolder.clear()
    if hasattr(config, '_tms_appium_listener'):
        delattr(config, '_tms_appium_listener')


@pytest.fixture
def tms_appium_listener(pytestconfig):
    return pytestconfig._tms_appium_listener  # noqa: SLF001


@pytest.fixture
def appium_driver():
    """Current driver from AppiumDriverHolder (set via listener.set_driver)."""
    return AppiumDriverHolder.get_driver()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != 'call' or not report.failed:
        return
    listener = getattr(item.config, '_tms_appium_listener', None)
    if listener is not None:
        listener.on_fail()

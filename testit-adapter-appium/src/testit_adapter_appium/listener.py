"""Companion listener for Appium sessions (artifacts + optional UI steps)."""

import logging
import tempfile
from contextlib import nullcontext

import testit

from testit_adapter_appium import artifacts
from testit_adapter_appium.driver_holder import AppiumDriverHolder

LOGGER = logging.getLogger('testit-adapter-appium')


class AppiumListener:
    def __init__(self):
        self._driver = None
        self._save_screenshots = False
        self._save_page_source = False
        self._include_appium_steps = False
        self._log_types = []

    def set_driver(self, driver):
        self._driver = driver
        AppiumDriverHolder.set_driver(driver)
        return self

    def save_screenshots(self, enabled=True):
        self._save_screenshots = enabled
        return self

    def save_page_source(self, enabled=True):
        self._save_page_source = enabled
        return self

    def include_appium_steps(self, enabled=True):
        self._include_appium_steps = enabled
        return self

    def save_logs(self, log_type='driver'):
        self._log_types.append(log_type)
        return self

    @property
    def save_screenshots_enabled(self):
        return self._save_screenshots

    @property
    def save_page_source_enabled(self):
        return self._save_page_source

    @property
    def include_appium_steps_enabled(self):
        return self._include_appium_steps

    @property
    def log_types(self):
        return list(self._log_types)

    def on_fail(self):
        driver = self._resolve_driver()
        if driver is None:
            LOGGER.warning('Appium driver is not set; skip failure artifacts')
            return

        directory = tempfile.mkdtemp(prefix='testit-appium-')
        paths = []
        if self._save_screenshots:
            path = artifacts.save_screenshot(driver, directory)
            if path:
                paths.append(path)
        if self._save_page_source:
            path = artifacts.save_page_source(driver, directory)
            if path:
                paths.append(path)
        for log_type in self._log_types:
            path = artifacts.save_logs(driver, log_type, directory)
            if path:
                paths.append(path)

        if paths:
            testit.addAttachments(paths)

    def before_command(self, title):
        """Return a step context manager when UI steps are enabled, otherwise a no-op."""
        if not self._include_appium_steps:
            return nullcontext()
        return testit.step(title)

    def _resolve_driver(self):
        return self._driver if self._driver is not None else AppiumDriverHolder.get_driver()

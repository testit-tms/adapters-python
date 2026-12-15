"""Thread-local holder for the active Appium / WebDriver session."""


class AppiumDriverHolder:
    _driver = None

    @classmethod
    def set_driver(cls, driver):
        cls._driver = driver

    @classmethod
    def get_driver(cls):
        return cls._driver

    @classmethod
    def clear(cls):
        cls._driver = None

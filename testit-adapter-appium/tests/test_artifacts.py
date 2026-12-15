import tempfile
from pathlib import Path

from testit_adapter_appium.artifacts import save_logs, save_page_source, save_screenshot


class FakeDriver:
    def __init__(self, page_source='<hierarchy/>', logs=None, fail_screenshot=False):
        self.page_source = page_source
        self._logs = logs or []
        self._fail_screenshot = fail_screenshot

    def get_screenshot_as_file(self, path):
        if self._fail_screenshot:
            raise RuntimeError('boom')
        Path(path).write_bytes(b'png')
        return True

    def get_log(self, log_type):
        return self._logs


def test_save_screenshot_writes_file():
    directory = tempfile.mkdtemp()
    path = save_screenshot(FakeDriver(), directory)
    assert path is not None
    assert Path(path).read_bytes() == b'png'


def test_save_screenshot_returns_none_on_error():
    assert save_screenshot(FakeDriver(fail_screenshot=True)) is None


def test_save_page_source_writes_xml():
    directory = tempfile.mkdtemp()
    path = save_page_source(FakeDriver(page_source='<a/>'), directory)
    assert Path(path).read_text(encoding='utf-8') == '<a/>'


def test_save_logs_writes_entries():
    directory = tempfile.mkdtemp()
    path = save_logs(
        FakeDriver(logs=[{'level': 'INFO', 'timestamp': 1, 'message': 'hello'}]),
        'driver',
        directory,
    )
    assert 'hello' in Path(path).read_text(encoding='utf-8')


def test_helpers_return_none_without_driver():
    assert save_screenshot(None) is None
    assert save_page_source(None) is None
    assert save_logs(None) is None

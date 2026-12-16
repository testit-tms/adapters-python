"""Pure helpers for capturing Appium / WebDriver artifacts."""

import logging
import tempfile
from pathlib import Path

LOGGER = logging.getLogger('testit-adapter-appium')


def save_screenshot(driver, directory=None):
    if driver is None or not hasattr(driver, 'get_screenshot_as_file'):
        return None
    try:
        path = Path(directory or tempfile.mkdtemp(prefix='testit-appium-')) / 'screenshot.png'
        path.parent.mkdir(parents=True, exist_ok=True)
        driver.get_screenshot_as_file(str(path))
        return str(path)
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning('Can not save screenshot: %s', exc)
        return None


def save_page_source(driver, directory=None):
    if driver is None or not hasattr(driver, 'page_source'):
        return None
    try:
        source = driver.page_source
        if source is None:
            return None
        path = Path(directory or tempfile.mkdtemp(prefix='testit-appium-')) / 'page_source.xml'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding='utf-8')
        return str(path)
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning('Can not save page source: %s', exc)
        return None


def save_logs(driver, log_type='driver', directory=None):
    if driver is None or not hasattr(driver, 'get_log'):
        return None
    try:
        entries = driver.get_log(log_type)
        if not entries:
            return None
        lines = []
        for entry in entries:
            if isinstance(entry, dict):
                lines.append(
                    '{level} {timestamp} {message}'.format(
                        level=entry.get('level', ''),
                        timestamp=entry.get('timestamp', ''),
                        message=entry.get('message', ''),
                    )
                )
            else:
                lines.append(str(entry))
        path = Path(directory or tempfile.mkdtemp(prefix='testit-appium-')) / f'logs-{log_type}.txt'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('\n'.join(lines), encoding='utf-8')
        return str(path)
    except Exception as exc:  # noqa: BLE001
        LOGGER.warning('Can not save logs for type %s: %s', log_type, exc)
        return None

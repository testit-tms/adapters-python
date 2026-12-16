# Test IT TMS adapter for Appium

![Test IT](https://raw.githubusercontent.com/testit-tms/adapters-python/master/images/banner.png)

[![Release
Status](https://img.shields.io/pypi/v/testit-adapter-appium?style=plastic)](https://pypi.python.org/pypi/testit-adapter-appium)
[![Downloads](https://img.shields.io/pypi/dm/testit-adapter-appium?style=plastic)](https://pypi.python.org/pypi/testit-adapter-appium)
[![GitHub contributors](https://img.shields.io/github/contributors/testit-tms/adapters-python?style=plastic)](https://github.com/testit-tms/adapters-python)

Companion adapter for Appium / WebDriver sessions. Use it **together** with a
framework adapter and `testit-python-commons`. Lifecycle, adapter modes, sync-storage
and metadata stay in the framework adapter; this package attaches session artifacts
and optional UI steps.

Cross-language contract: [docs/appium-companion-contract.md](../docs/appium-companion-contract.md).

## Supported runners

| Runner (framework adapter) | Support |
|----------------------------|---------|
| Any (nose, behave, unittest, …) | **Core** `AppiumListener` — create the listener, `set_driver`, call `on_fail()` yourself |
| Pytest (`testit-adapter-pytest`) | Core API **plus** optional plugin via entry point `pytest11` (`tms_appium_listener` fixture, automatic `on_fail` on failed call). Does **not** replace `testit-adapter-pytest` for lifecycle / TMS modes |

Configure toggles only via the fluent API. Attachments go through `testit.addAttachments`.

## Getting Started

### Installation

```
# Core (any Python runner) — no pytest required
pip install testit-adapter-appium
pip install testit-python-commons

# Optional: pytest plugin (fixture + auto on_fail)
pip install "testit-adapter-appium[pytest]"
pip install testit-adapter-pytest

# Optional Appium client
pip install "testit-adapter-appium[appium]"
# or: pip install Appium-Python-Client
```

## Usage

### Configuration

Settings are applied through the framework adapter / `testit-python-commons` (same file and env keys as Pytest or Nose).

| Description                                                                                                                                                                                                                                                                                                                                                                                                                      | File property                     | Environment variable                       | CLI argument                         |
|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------|--------------------------------------------|--------------------------------------|
| Location of the TMS instance                                                                                                                                                                                                                                                                                                                                                                                                     | url                               | TMS_URL                                    | tmsUrl                               |
| API secret key [How to getting API secret key?](https://github.com/testit-tms/.github/tree/main/configuration#privatetoken)                                                                                                                                                                                                                                                                                                      | privateToken                      | TMS_PRIVATE_TOKEN                          | tmsPrivateToken                      |
| ID of project in TMS instance [How to getting project ID?](https://github.com/testit-tms/.github/tree/main/configuration#projectid)                                                                                                                                                                                                                                                                                              | projectId                         | TMS_PROJECT_ID                             | tmsProjectId                         |
| ID of configuration in TMS instance [How to getting configuration ID?](https://github.com/testit-tms/.github/tree/main/configuration#configurationid)                                                                                                                                                                                                                                                                            | configurationId                   | TMS_CONFIGURATION_ID                       | tmsConfigurationId                   |
| ID of the created test run in TMS instance.<br/>It's necessary for **adapterMode** 0 or 1                                                                                                                                                                                                                                                                                                                                        | testRunId                         | TMS_TEST_RUN_ID                            | tmsTestRunId                         |
| Parameter for specifying the name of test run in TMS instance (**It's optional**). If it is not provided, it is created automatically                                                                                                                                                                                                                                                                                            | testRunName                       | TMS_TEST_RUN_NAME                          | tmsTestRunName                       |
| Test run tags (**It's optional**). Comma-separated list or JSON array, e.g. `smoke,nightly` or `["smoke","nightly"]`                                                                                                                                                                                                                                                                                                             | testRunTags                       | TMS_TEST_RUN_TAGS                          | tmsTestRunTags                       |
| Test run links (**It's optional**). JSON array of objects with required `url` and optional `title`, `description`, `type`. Applied at create/start (not only at the end). Link types: `Related`, `BlockedBy`, `Defect`, `Issue`, `Requirement`, `Repository`                                                                                                                                                                    | testRunLinks                      | TMS_TEST_RUN_LINKS                         | tmsTestRunLinks                      |
| Adapter mode. Default value - 0. The adapter supports following modes:<br/>0 - in this mode, the adapter filters tests by test run ID and configuration ID, and sends the results to the test run<br/>1 - in this mode, the adapter sends all results to the test run without filtering or [with filtering CLI](#run-with-filter)<br/>2 - in this mode, the adapter creates a new test run and sends results to the new test run | adapterMode                       | TMS_ADAPTER_MODE                           | tmsAdapterMode                       |
| It enables/disables certificate validation (**It's optional**). Default value - true                                                                                                                                                                                                                                                                                                                                             | certValidation                    | TMS_CERT_VALIDATION                        | tmsCertValidation                    |
| Mode of automatic creation test cases (**It's optional**). Default value - false. The adapter supports following modes:<br/>true - in this mode, the adapter will create a test case linked to the created autotest (not to the updated autotest)<br/>false - in this mode, the adapter will not create a test case                                                                                                              | automaticCreationTestCases        | TMS_AUTOMATIC_CREATION_TEST_CASES          | tmsAutomaticCreationTestCases        |
| Mode of automatic updation links to test cases (**It's optional**). Default value - false. The adapter supports following modes:<br/>true - in this mode, the adapter will update links to test cases<br/>false - in this mode, the adapter will not update link to test cases                                                                                                                                                   | automaticUpdationLinksToTestCases | TMS_AUTOMATIC_UPDATION_LINKS_TO_TEST_CASES | tmsAutomaticUpdationLinksToTestCases |
| Mode of import type selection when launching autotests (**It's optional**). Default value - true. The adapter supports following modes:<br/>true - in this mode, the adapter will create/update each autotest in real time<br/>false - in this mode, the adapter will create/update multiple autotests                                                                                                                           | importRealtime                    | TMS_IMPORT_REALTIME                        | tmsImportRealtime                    |
| Url of proxy server (**It's optional**)                                                                                                                                                                                                                                                                                                                                                                                          | tmsProxy                          | TMS_PROXY                                  | tmsProxy                             |
| Name (**including extension**) of the configuration file If it is not provided, it is used default file name (**It's optional**)                                                                                                                                                                                                                                                                                                 | -                                 | TMS_CONFIG_FILE                            | tmsConfigFile                        |
| Sync storage port (**It's optional, 49152 by default**)                                                                                                                                                                                                                                                                                                                                                                          | syncStoragePort                   | TMS_SYNC_STORAGE_PORT                      | syncStoragePort                      |

#### File

Add `[testit]` block to your **pyproject.toml** or create **connection_config.ini** file in the root directory of the project:
```
[testit]
URL = URL
privateToken = USER_PRIVATE_TOKEN
projectId = PROJECT_ID
configurationId = CONFIGURATION_ID
testRunId = TEST_RUN_ID
testRunName = TEST_RUN_NAME
testRunTags = smoke,nightly
testRunLinks = [{"url":"https://gitlab.example.com/group/project/-/jobs/12345","title":"CI Job","type":"Related"}]
adapterMode = ADAPTER_MODE
certValidation = CERT_VALIDATION
automaticCreationTestCases = AUTOMATIC_CREATION_TEST_CASES
automaticUpdationLinksToTestCases = AUTOMATIC_UPDATION_LINKS_TO_TEST_CASES
importRealtime = IMPORT_REALTIME

# This section are optional. It enables debug mode.
[debug]
tmsProxy = TMS_PROXY
```

#### Examples

Launch with a `pyproject.toml` or `connection_config.ini` file in the root directory of the project:

```
$ pytest --testit
```

Enable debug logs:

```
$ pytest --testit --log-cli-level=DEBUG
```

Launch with command-line parameters:

```
$ pytest --testit --tmsUrl=URL --tmsPrivateToken=USER_PRIVATE_TOKEN --tmsProjectId=PROJECT_ID --tmsConfigurationId=CONFIGURATION_ID --tmsTestRunId=TEST_RUN_ID --tmsTestRunName=TEST_RUN_NAME --tmsTestRunTags=smoke,nightly --tmsTestRunLinks='[{"url":"https://ci.example/jobs/1","title":"CI Job","type":"Related"}]' --tmsAdapterMode=ADAPTER_MODE --tmsProxy='{"http":"http://localhost:8888","https":"http://localhost:8888"}' --tmsCertValidation=CERT_VALIDATION --tmsAutomaticCreationTestCases=AUTOMATIC_CREATION_TEST_CASES --tmsAutomaticUpdationLinksToTestCases=AUTOMATIC_UPDATION_LINKS_TO_TEST_CASES --tmsImportRealtime=IMPORT_REALTIME
```

If you want to enable debug mode then
see [How to enable debug logging?](https://github.com/testit-tms/adapters-python/tree/main/testit-python-commons)

#### Run with filter
To create filter by autotests you can use the Test IT CLI (use adapterMode 1 for run with filter):

```
$ export TMS_TOKEN=<YOUR_TOKEN>
$ testit autotests_filter 
  --url https://tms.testit.software \
  --configuration-id 5236eb3f-7c05-46f9-a609-dc0278896464 \
  --testrun-id 6d4ac4b7-dd67-4805-b879-18da0b89d4a8 \
  --framework pytest \
  --output tmp/filter.txt
  
$ pytest "$(cat tmp/filter.txt)" --tmsTestRunId=6d4ac4b7-dd67-4805-b879-18da0b89d4a8 --tmsAdapterMode=1 --testit
```

### AppiumListener (any runner)

```python
from testit_adapter_appium import AppiumListener

listener = (
    AppiumListener()
    .save_screenshots(True)
    .save_page_source(True)
)
listener.set_driver(driver)
try:
    with listener.before_command('tap login'):  # only if include_appium_steps(True)
        driver.find_element(...).click()
except Exception:
    listener.on_fail()
    raise
finally:
    driver.quit()
```

| Method | Description |
|--------|-------------|
| `save_screenshots(True)` | Enable screenshots |
| `save_page_source(True)` | Enable page/XML source |
| `save_logs('driver')` | Enable log type |
| `include_appium_steps(True)` | Enable UI steps |
| `set_driver(driver)` | Bind session (also `AppiumDriverHolder`) |
| `on_fail()` | Attach configured artifacts via `testit.addAttachments` |
| `before_command(title)` | Context manager for optional UI step |

### Pytest plugin (optional)

Registered via setuptools entry point `pytest11` (`testit_adapter_appium.plugin`).
When pytest discovers this package it loads the plugin: shared `tms_appium_listener`
fixture and automatic `on_fail()` on a failed test call.

Extra `[pytest]` only adds the `pytest` dependency. Framework lifecycle and TMS config
still come from `testit-adapter-pytest`.

```python
# conftest.py
@pytest.fixture
def appium_driver(tms_appium_listener):
    tms_appium_listener.save_screenshots(True).save_page_source(True)
    driver = ...
    tms_appium_listener.set_driver(driver)
    yield driver
    driver.quit()
```

```
pytest --testit
```

### Appium UI steps

`include_appium_steps(True)` only **allows** UI steps. Driver commands are not intercepted
automatically — wrap interactions with `with listener.before_command(title): ...`.

### Decorators

Use decorators from the framework adapter (`@testit.externalId`, `@testit.step`, …).

See [testit-adapter-pytest — Decorators](https://github.com/testit-tms/adapters-python/tree/main/testit-adapter-pytest#decorators).

### Examples

#### Simple test (any runner)

```python
@testit.externalId('appium_example')
def test_example():
    listener = AppiumListener().save_screenshots(True).save_page_source(True)
    listener.set_driver(driver)
    try:
        driver.get('https://testit.software/')
    except Exception:
        listener.on_fail()
        raise
    finally:
        driver.quit()
```

# Contributing

You can help to develop the project. Any contributions are **greatly appreciated**.

* If you have suggestions for adding or removing projects, feel free
  to [open an issue](https://github.com/testit-tms/adapters-python/issues/new) to discuss it, or directly create a pull
  request after you edit the *README.md* file with necessary changes.
* Please make sure you check your spelling and grammar.
* Create individual PR for each suggestion.
* Please also read through
  the [Code Of Conduct](https://github.com/testit-tms/adapters-python/blob/master/CODE_OF_CONDUCT.md) before posting
  your first idea as well.

# License

Distributed under the Apache-2.0 License.
See [LICENSE](https://github.com/testit-tms/adapters-python/blob/master/LICENSE.md) for more information.

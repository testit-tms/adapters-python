import hashlib
import logging
import re
import traceback
from typing import List, NamedTuple, Optional

import pytest

from traceback import format_exception_only

from _pytest.mark import Mark
from testit_python_commons.models.link import Link
from testit_python_commons.models.link_type import LinkType
from testit_python_commons.models.test_result import TestResult
from testit_python_commons.models.test_result_with_all_fixture_step_results_model import TestResultWithAllFixtureStepResults
from testit_python_commons.models.outcome_type import OutcomeType
from testit_python_commons.models.status_type import StatusType

from testit_adapter_pytest.models.executable_test import ExecutableTest


OUTCOME_XFAILED = 'xfailed'
OUTCOME_XPASSED = 'xpassed'

STATUS_TYPE = {
    'passed': StatusType.SUCCEEDED,
    'failed': StatusType.FAILED,
    OUTCOME_XFAILED: StatusType.SUCCEEDED,
    OUTCOME_XPASSED: StatusType.FAILED,
    'skipped': StatusType.INCOMPLETE,
}
STEP_STATUS = {
    'passed': OutcomeType.PASSED,
    'failed': OutcomeType.FAILED,
    'skipped': OutcomeType.SKIPPED,
}


class XfailResolution(NamedTuple):
    outcome: str
    status_type: str


def resolve_xfail_outcome(report) -> Optional[XfailResolution]:
    """Map pytest xfail/xpass report flags to adapter outcome and status_type."""
    if not hasattr(report, 'wasxfail'):
        return None

    if report.passed or report.failed:
        return XfailResolution(
            OUTCOME_XPASSED,
            STATUS_TYPE.get(OUTCOME_XPASSED),
        )

    return XfailResolution(
        OUTCOME_XFAILED,
        STATUS_TYPE.get(OUTCOME_XFAILED),
    )


__ARRAY_TYPES = (frozenset, list, set, tuple,)


def form_test(item) -> ExecutableTest:
    executable_test = ExecutableTest(
        external_id=__get_external_id_from(item),
        name=__get_display_name_from(item),
        duration=0,
        parameters=__get_parameters_from(item),
        properties=__get_properties_from(item),
        namespace=__get_namespace_from(item),
        classname=__get_class_name_from(item),
        title=__get_title_from(item),
        description=__get_description_from(item),
        links=__get_links_from(item),
        labels=__get_labels_from(item),
        tags=__get_tags_from(item),
        layer=__get_layer_from(item),
        work_item_ids=__get_work_item_ids_from(item),
        node_id=item.nodeid
    )

    if item.own_markers:
        executable_test = __set_outcome_and_message_from_markers(executable_test, item.own_markers)

    return executable_test


def __set_outcome_and_message_from_markers(executable_test: ExecutableTest, markers: List[Mark]) -> ExecutableTest:
    for marker in markers:
        if marker.name in ('skip', 'skipif'):
            executable_test.outcome = 'Skipped'
        if marker.name == 'xfail':
            executable_test.outcome = OUTCOME_XFAILED
        if marker.name in ('skip', 'skipif', 'xfail'):
            if len(marker.args) == 1 and isinstance(marker.args[0], str):
                executable_test.message = marker.args[0]
            elif 'reason' in marker.kwargs:
                executable_test.message = marker.kwargs['reason']

    return executable_test


def __get_display_name_from(item):
    display_name = __search_attribute(item, 'test_displayname')

    if not display_name:
        return item.function.__doc__ if \
            item.function.__doc__ else item.function.__name__

    return collect_parameters_in_string_attribute(display_name, get_all_parameters(item))


def __get_external_id_from(item):
    external_id = __search_attribute(item, 'test_external_id')

    if not external_id:
        return get_hash(item.parent.nodeid + item.function.__name__)

    return collect_parameters_in_string_attribute(external_id, get_all_parameters(item))


def __get_title_from(item):
    title = __search_attribute(item, 'test_title')

    if not title:
        return None

    return collect_parameters_in_string_attribute(title, get_all_parameters(item))


def __get_description_from(item):
    description = __search_attribute(item, 'test_description')

    if not description:
        return None

    return collect_parameters_in_string_attribute(description, get_all_parameters(item))


def __get_namespace_from(item):
    namespace = __search_attribute(item, 'test_namespace')

    if not namespace:
        return item.function.__module__

    return collect_parameters_in_string_attribute(namespace, get_all_parameters(item))


def __get_class_name_from(item):
    class_name = __search_attribute(item, 'test_classname')

    if not class_name:
        i = item.function.__qualname__.find('.')

        if i != -1:
            return item.function.__qualname__[:i]

        return None

    return collect_parameters_in_string_attribute(class_name, get_all_parameters(item))


def __get_links_from(item):
    links = __search_attribute(item, 'test_links')

    if not links:
        return []

    return __set_parameters_to_links(links, get_all_parameters(item))


def __get_parameters_from(item):
    test_parameters = {}

    if hasattr(item, 'callspec'):
        for key, parameter in item.callspec.params.items():
            test_parameters[key] = str(parameter)

    return test_parameters


def __get_properties_from(item):
    if hasattr(item, 'test_properties'):
        return item.test_properties
    return None


def __set_parameters_to_links(links, all_parameters):
    if not all_parameters:
        return links

    links_with_parameters = []

    for link in links:
        links_with_parameters.append(
            Link()
            .set_url(
                collect_parameters_in_string_attribute(
                    link.get_url(),
                    all_parameters))
            .set_title(
                collect_parameters_in_string_attribute(
                    link.get_title(),
                    all_parameters) if link.get_title() else None)
            .set_link_type(
                collect_parameters_in_string_attribute(
                    link.get_link_type(),
                    all_parameters) if link.get_link_type() else LinkType.RELATED)
            .set_description(
                collect_parameters_in_string_attribute(
                    link.get_description(),
                    all_parameters) if link.get_description() else None))

    return links_with_parameters


def __get_labels_from(item) -> List[dict]:
    test_labels = __search_attribute(item, 'test_labels')

    if not test_labels:
        return []

    labels = []

    for label in test_labels:
        result = collect_parameters_in_mass_attribute(
            label,
            get_all_parameters(item))

        if isinstance(result, __ARRAY_TYPES):
            for l in result:
                labels.append({
                    'name': str(l)
                })
        else:
            labels.append({
                'name': str(result)
            })

    return labels


def __get_tags_from(item) -> List[str]:
    test_tags = __search_attribute(item, 'test_tags')

    if not test_tags:
        return []

    tags = []

    for tag in test_tags:
        result = collect_parameters_in_mass_attribute(
            tag,
            get_all_parameters(item))

        if isinstance(result, __ARRAY_TYPES):
            for t in result:
                tags.append(str(t))
        else:
            tags.append(str(result))

    return tags


def __get_layer_from(item):
    for marker in item.iter_markers(name='layer'):
        if marker.args:
            return str(marker.args[0])
        if 'name' in marker.kwargs:
            return str(marker.kwargs['name'])

    test_layer = __search_attribute(item, 'test_layer')
    if not test_layer:
        return None

    return str(collect_parameters_in_string_attribute(
        test_layer,
        get_all_parameters(item)))


def __get_work_item_ids_from(item):
    test_workitem_ids = __search_attribute(item, 'test_workitems_id')

    if not test_workitem_ids:
        return []

    workitem_ids = []

    for workitem_id in test_workitem_ids:
        result = collect_parameters_in_mass_attribute(
            workitem_id,
            get_all_parameters(item))

        if isinstance(result, __ARRAY_TYPES):
            workitem_ids += list(map(str, result))
        else:
            workitem_ids.append(str(result))

    return workitem_ids


def collect_parameters_in_string_attribute(attribute, all_parameters):
    param_keys = re.findall(r"\{(.*?)\}", attribute)

    if len(param_keys) > 0:
        for param_key in param_keys:
            parameter = get_parameter(param_key, all_parameters)

            if parameter is not None:
                attribute = attribute.replace("{" + param_key + "}", str(parameter))

    return attribute


def collect_parameters_in_mass_attribute(attribute, all_parameters):
    param_keys = re.findall(r"\{(.*?)\}", attribute)

    if len(param_keys) == 1:
        parameter = get_parameter(param_keys[0], all_parameters)

        if parameter is not None:
            return parameter

    if len(param_keys) > 1:
        logging.error(f'(For type tuple, list, set) support only one key!')

    return attribute


def get_parameter(key_for_parameter, all_parameters):
    id_keys_in_parameter = re.findall(r'\[(.*?)\]', key_for_parameter)

    if len(id_keys_in_parameter) > 1:
        logging.error("(For type tuple, list, set, dict) support only one level!")

        return

    if len(id_keys_in_parameter) == 0:
        if key_for_parameter not in all_parameters:
            logging.error(f"Key for parameter {key_for_parameter} not found")

            return

        return all_parameters[key_for_parameter]

    parameter_key = key_for_parameter.replace("[" + id_keys_in_parameter[0] + "]", "")
    id_key_in_parameter = id_keys_in_parameter[0].strip("\'\"")

    nested = all_parameters.get(parameter_key)

    if id_key_in_parameter.isdigit() and isinstance(nested, (list, tuple)):
        index = int(id_key_in_parameter)
        if index in range(len(nested)):
            return nested[index]

    if isinstance(nested, dict) and id_key_in_parameter in nested:
        return nested[id_key_in_parameter]

    logging.error(f"Not key: {key_for_parameter} in run parameters or other keys problem")


def __expand_dict_parameters(params):
    for value in tuple(params.values()):
        if isinstance(value, dict):
            for dict_key, dict_value in value.items():
                params.setdefault(dict_key, dict_value)


def get_all_parameters(item):
    params = {}

    if hasattr(item, 'test_properties'):
        params.update(item.test_properties)

    if hasattr(item, 'callspec'):
        params.update(item.callspec.params)
        __expand_dict_parameters(params)

    return params


def __search_attribute(item, attribute):
    if hasattr(item.function, attribute):
        return getattr(item.function, attribute)

    if hasattr(item.cls, attribute):
        return getattr(item.cls, attribute)

    return


def get_hash(value: str):
    md = hashlib.sha256(bytes(value, encoding='utf-8'))
    return md.hexdigest()


def convert_executable_test_to_test_result_model(executable_test: ExecutableTest) -> TestResult:
    pytest_autotest_keys = convert_node_id_to_pytest_autotest_keys(executable_test.node_id)

    return TestResult()\
        .set_external_id(executable_test.external_id)\
        .set_autotest_name(executable_test.name)\
        .set_step_results(executable_test.step_results)\
        .set_setup_results(executable_test.setup_step_results)\
        .set_teardown_results(executable_test.teardown_step_results)\
        .set_duration(executable_test.duration)\
        .set_outcome(executable_test.outcome)\
        .set_status_type(executable_test.status_type)\
        .set_traces(executable_test.traces)\
        .set_attachments(executable_test.attachments)\
        .set_parameters(executable_test.parameters)\
        .set_properties(executable_test.properties)\
        .set_namespace(executable_test.namespace)\
        .set_classname(executable_test.classname)\
        .set_title(executable_test.title)\
        .set_description(executable_test.description)\
        .set_links(executable_test.links)\
        .set_result_links(executable_test.result_links)\
        .set_labels(executable_test.labels)\
        .set_tags(executable_test.tags)\
        .set_layer(executable_test.layer)\
        .set_work_item_ids(executable_test.work_item_ids) \
        .set_message(executable_test.message) \
        .set_external_key(pytest_autotest_keys)


def convert_node_id_to_pytest_autotest_keys(node_id: str) -> str:
    test_path_parts = __get_test_path_parts_by_node_id(node_id)
    directories_in_project = __get_directories_in_project_by_test_path_parts(test_path_parts)
    test_node_parts_from_module = __get_test_node_parts_from_module_by_test_path_parts(test_path_parts)

    return __join_test_node_parts_to_pytest_autotest_keys(directories_in_project + test_node_parts_from_module)


def __get_test_path_parts_by_node_id(node_id: str):
    return node_id.split('/')


def __get_directories_in_project_by_test_path_parts(test_path_parts: List[str]):
    return test_path_parts[:-1]


def __get_test_node_parts_from_module_by_test_path_parts(test_path_parts: List[str]):
    test_node_from_module = test_path_parts[-1]

    return test_node_from_module.split('::')


def __join_test_node_parts_to_pytest_autotest_keys(test_node_parts: List[str]):
    return ' and '.join(test_node_parts)


def fixtures_containers_to_test_results_with_all_fixture_step_results(
        fixtures_containers: dict,
        test_result_ids: dict) -> List[TestResultWithAllFixtureStepResults]:
    test_results_with_all_fixture_step_results = []

    for node_id, test_result_id in test_result_ids.items():
        test_result_with_all_fixture_step_results = TestResultWithAllFixtureStepResults(test_result_id)

        for uuid, fixtures_container in fixtures_containers.items():
            if node_id in fixtures_container.node_ids:
                if fixtures_container.befores:
                    test_result_with_all_fixture_step_results.set_setup_results(fixtures_container.befores[0].steps)

                if fixtures_container.afters:
                    test_result_with_all_fixture_step_results.set_teardown_results(fixtures_container.afters[0].steps)

        test_results_with_all_fixture_step_results.append(test_result_with_all_fixture_step_results)

    return test_results_with_all_fixture_step_results


def get_status(exception):
    if exception:
        if isinstance(exception, pytest.skip.Exception):
            return OutcomeType.SKIPPED
        return OutcomeType.FAILED
    else:
        return OutcomeType.PASSED


def get_outcome_status(outcome):
    _, exception, _ = outcome.excinfo or (None, None, None)
    return get_status(exception)


def get_traceback(exc_traceback):
    return ''.join(traceback.format_tb(exc_traceback)) if exc_traceback else None


def get_skip_message_from_report(report) -> str or None:
    if report is None:
        return None
    if not (getattr(report, 'skipped', False) or report.outcome == 'skipped'):
        return None
    # xfail is reported as skipped; reason belongs in message, not longrepr traceback.
    if hasattr(report, 'wasxfail'):
        return get_xfail_message_from_report(report)
    if report.longrepr is not None:
        return str(report.longrepr)
    skip_repr = getattr(report, 'longreprtext', None)
    return skip_repr if skip_repr else None


def get_failure_message_from_report(report) -> str or None:
    """
    Short failure text for the TMS Message field (red banner).
    Prefer pytest report.longrepr.reprcrash.message (like Playwright error.message);
    fall back to longreprtext when reprcrash is unavailable.
    """
    if report is None:
        return None

    longrepr = getattr(report, 'longrepr', None)
    if longrepr is not None:
        crash = getattr(longrepr, 'reprcrash', None)
        if crash is not None:
            crash_message = getattr(crash, 'message', None)
            if crash_message:
                return str(crash_message)

    longreprtext = getattr(report, 'longreprtext', None)
    if longreprtext:
        return str(longreprtext)

    if longrepr is not None:
        return str(longrepr)

    return None


def get_xfail_message_from_report(report) -> str or None:
    """Short reason for expected failure (wasxfail / mark reason), not the traceback."""
    if report is None or not hasattr(report, 'wasxfail'):
        return None
    reason = getattr(report, 'wasxfail', None)
    if reason is None:
        return None
    reason_text = str(reason).strip()
    return reason_text if reason_text else None


def get_message(etype, value):
    return '\n'.join(format_exception_only(etype, value)) if etype or value else None

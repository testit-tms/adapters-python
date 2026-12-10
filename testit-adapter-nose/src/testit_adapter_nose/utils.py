import hashlib
import logging
import re
import os
from typing import List
from traceback import format_exception_only
from nose2 import (
    util,
    result
)
import inspect

from testit_python_commons.models.link import Link
from testit_python_commons.models.link_type import LinkType
from testit_python_commons.models.test_result import TestResult
from testit_python_commons.models.status_type import StatusType


__ARRAY_TYPES = (frozenset, list, set, tuple,)
STATUS_TYPE = {
    result.PASS: StatusType.SUCCEEDED,
    result.FAIL: StatusType.FAILED,
    result.ERROR: StatusType.FAILED,
    result.SKIP: StatusType.INCOMPLETE,
}

def status_details(event):
    message, trace = None, None
    if event.exc_info:
        exc_type, value, _ = event.exc_info
        message = '\n'.join(format_exception_only(exc_type, value)) if exc_type or value else None
        trace = ''.join(util.exc_info_to_string(event.exc_info, event.test))
    elif event.reason:
        message = event.reason

    return message, trace


def get_outcome(event):
    outcome = event.outcome
    message = None
    trace = None

    if outcome == result.PASS and not event.expected:
        message = "test passes unexpectedly"
    elif outcome == result.FAIL and not event.expected:
        message, trace = status_details(event)
    elif outcome == result.ERROR:
        message, trace = status_details(event)
    elif outcome == result.SKIP:
        message, trace = status_details(event)

    return outcome, message, trace


def form_test(item, top_level_directory):
    if hasattr(item, '_testFunc'):
        function = item._testFunc
    elif hasattr(item, '_testMethodName'):
        function = getattr(item.__class__, item._testMethodName)
    else:
        raise Exception('')

    return {
        'externalID': __get_external_id_from(item, function),
        'autoTestName': __get_display_name_from(item, function),
        'steps': [],
        'stepResults': [],
        'setUp': [],
        'setUpResults': [],
        'tearDown': [],
        'tearDownResults': [],
        'resultLinks': [],
        'duration': 0,
        'outcome': None,
        'status_type': None,
        'failureReasonName': None,
        'traces': None,
        'attachments': [],
        'parameters': get_all_parameters(item),
        'properties': __get_properties_from(function),
        'namespace': __get_namespace_from(item, function),
        'classname': __get_class_name_from(item, function),
        'title': __get_title_from(item, function),
        'description': __get_description_from(item, function),
        'links': __get_links_from(item, function),
        'labels': __get_labels_from(item, function),
        'tags': __get_tags_from(item, function),
        'layer': __get_layer_from(item, function),
        'workItemsID': __get_work_item_ids_from(item, function),
        'message': None,
        'externalKey': __get_fullname(function, top_level_directory)
    }


def __get_display_name_from(item, function):
    display_name = __search_attribute(function, 'test_displayname')

    if not display_name:
        return function.__doc__ if \
            function.__doc__ else function.__name__

    return collect_parameters_in_string_attribute(display_name, get_all_parameters(item))


def __get_external_id_from(item, function):
    external_id = __search_attribute(function, 'test_external_id')

    if not external_id:
        return get_hash(function.__qualname__ + function.__name__)

    return collect_parameters_in_string_attribute(external_id, get_all_parameters(item))


def __get_title_from(item, function):
    title = __search_attribute(function, 'test_title')

    if not title:
        return None

    return collect_parameters_in_string_attribute(title, get_all_parameters(item))


def __get_description_from(item, function):
    description = __search_attribute(function, 'test_description')

    if not description:
        return None

    return collect_parameters_in_string_attribute(description, get_all_parameters(item))


def __get_namespace_from(item, function):
    namespace = __search_attribute(function, 'test_namespace')

    if not namespace:
        return function.__module__

    return collect_parameters_in_string_attribute(namespace, get_all_parameters(item))


def __get_class_name_from(item, function):
    class_name = __search_attribute(function, 'test_classname')

    if not class_name:
        i = function.__qualname__.find('.')

        if i != -1:
            return function.__qualname__[:i]

        return None

    return collect_parameters_in_string_attribute(class_name, get_all_parameters(item))


def __get_links_from(item, function):
    links = __search_attribute(function, 'test_links')

    if not links:
        return []

    return __set_parameters_to_links(links, get_all_parameters(item))


def __get_properties_from(function):
    return __search_attribute(function, 'test_properties')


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


def __get_labels_from(item, function) -> List[dict]:
    test_labels = __search_attribute(function, 'test_labels')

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


def __get_tags_from(item, function) -> List[str]:
    test_tags = __search_attribute(function, 'test_tags')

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


def __get_layer_from(item, function):
    test_layer = __search_attribute(function, 'test_layer')
    if not test_layer:
        return None

    return str(collect_parameters_in_string_attribute(
        test_layer,
        get_all_parameters(item)))


def __get_work_item_ids_from(item, function):
    test_workitems_id = __search_attribute(function, 'test_workitems_id')

    if not test_workitems_id:
        return []

    all_parameters = get_all_parameters(item)

    if not all_parameters:
        return test_workitems_id

    result = collect_parameters_in_mass_attribute(test_workitems_id[0], all_parameters)

    return map(str, result) if isinstance(result, __ARRAY_TYPES) else [str(result)]


def __get_fullname(function, top_level_directory: str):
    module_file_name = __get_module_file_name_by_test_function(function)

    if not module_file_name:
        return __join_nose_test_node([function.__module__, function.__qualname__])

    absolute_module_path = __get_absolute_module_path_by_file_name(module_file_name)
    module_node = __convert_absolute_module_path_to_nose_module_node(
        absolute_module_path, top_level_directory)

    if module_node is None:
        return __join_nose_test_node([function.__module__, function.__qualname__])

    module_name = function.__module__

    if not module_node or module_name == module_node or module_name.startswith(
            module_node + '.'):
        return __join_nose_test_node([module_name, function.__qualname__])

    return __join_nose_test_node([module_node, module_name, function.__qualname__])


def __get_module_file_name_by_test_function(test_function):
    return __import__(test_function.__module__).__file__


def __get_absolute_module_path_by_file_name(module_file_name: str):
    return os.path.dirname(module_file_name)


def __normalize_path(path: str) -> str:
    normalized = os.path.normpath(os.path.abspath(path))
    if os.name == 'nt':
        normalized = os.path.normcase(normalized)
    return normalized


def __convert_absolute_module_path_to_nose_module_node(
        absolute_module_path: str, top_level_directory: str):
    if not top_level_directory:
        return None

    file_dir = __normalize_path(absolute_module_path)
    top_level = __normalize_path(top_level_directory)

    try:
        relative = os.path.relpath(file_dir, top_level)
    except ValueError:
        return None

    if relative == os.curdir:
        project_root = os.path.dirname(top_level)
        if not project_root or project_root == top_level:
            return ''
        try:
            relative = os.path.relpath(file_dir, project_root)
        except ValueError:
            return None

    if relative.startswith('..'):
        return None

    if relative == os.curdir:
        return ''

    return relative.replace(os.sep, '.')


def __join_nose_test_node(test_node_parts: List[str]):
    return ".".join(part for part in test_node_parts if part)


def __search_attribute(function, attribute):
    if hasattr(function, attribute):
        return getattr(function, attribute)

    return


def get_all_parameters(item):
    def _params(names, values):
        return {name: str(value) for name, value in zip(names, values)}

    test_id = item.id()

    if len(test_id.split("\n")) > 1:
        if hasattr(item, "_testFunc"):
            wrapper_arg_spec = inspect.getfullargspec(item._testFunc)
            arg_set, obj = wrapper_arg_spec.defaults
            args = inspect.signature(obj).parameters.keys()

            return _params(args, arg_set)
        elif hasattr(item, "_testMethodName"):
            method = getattr(item, item._testMethodName)
            wrapper_arg_spec = inspect.getfullargspec(method)
            obj, arg_set = wrapper_arg_spec.defaults
            test_arg_spec = inspect.getfullargspec(obj)
            args = test_arg_spec.args

            return _params(args[1:], arg_set)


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


def get_hash(value: str):
    md = hashlib.sha256(bytes(value, encoding='utf-8'))
    return md.hexdigest()


def convert_executable_test_to_test_result_model(executable_test: dict) -> TestResult:
    return TestResult()\
        .set_external_id(executable_test['externalID'])\
        .set_autotest_name(executable_test['autoTestName'])\
        .set_step_results(executable_test['stepResults'])\
        .set_setup_results(executable_test['setUpResults'])\
        .set_teardown_results(executable_test['tearDownResults'])\
        .set_duration(executable_test['duration'])\
        .set_outcome(executable_test['outcome'])\
        .set_status_type(executable_test['status_type'])\
        .set_traces(executable_test['traces'])\
        .set_attachments(executable_test['attachments'])\
        .set_parameters(executable_test['parameters'])\
        .set_properties(executable_test['properties'])\
        .set_namespace(executable_test['namespace'])\
        .set_classname(executable_test['classname'])\
        .set_title(executable_test['title'])\
        .set_description(executable_test['description'])\
        .set_links(executable_test['links'])\
        .set_result_links(executable_test['resultLinks'])\
        .set_labels(executable_test['labels'])\
        .set_tags(executable_test['tags'])\
        .set_layer(executable_test.get('layer'))\
        .set_work_item_ids(executable_test['workItemsID'])\
        .set_message(executable_test['message'])\
        .set_external_key(executable_test['externalKey'])

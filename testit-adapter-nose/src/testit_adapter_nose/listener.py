import testit_python_commons.services as adapter
from testit_python_commons.services import (
    AdapterManager,
    StepManager)
from .utils import (
    form_test,
    get_outcome,
    convert_executable_test_to_test_result_model,
    STATUS_TYPE,
)


class AdapterListener(object):
    __executable_test = None

    def __init__(self, adapter_manager: AdapterManager, step_manager: StepManager, top_level_directory: str):
        self.__adapter_manager = adapter_manager
        self.__step_manager = step_manager
        self.__top_level_directory = top_level_directory

    def start_launch(self):
        test_run_id = self.__adapter_manager.get_test_run_id()

        self.__adapter_manager.set_test_run_id(test_run_id)
        self.__adapter_manager.on_running_started()

    def stop_launch(self):
        self.__adapter_manager.on_block_completed()
        self.__adapter_manager.write_tests()

    def get_tests_for_launch(self):
        self.__adapter_manager.on_running_started()
        return self.__adapter_manager.get_autotests_for_launch()

    def start_test(self, test):
        self.__executable_test = form_test(test, self.__top_level_directory)

    def set_outcome(self, event):
        outcome, message, trace = get_outcome(event)

        self.__executable_test['outcome'] = outcome
        self.__executable_test['status_type'] = STATUS_TYPE[outcome]
        self.__executable_test['traces'] = trace

        if not self.__executable_test['message']:
            self.__executable_test['message'] = message

    def stop_test(self):
        test_results_steps = self.__step_manager.get_steps_tree()
        self.__executable_test['stepResults'] = test_results_steps

        self.__adapter_manager.write_test(
            convert_executable_test_to_test_result_model(self.__executable_test))
        self.__executable_test = None

    @adapter.hookimpl
    def add_link(self, link):
        if self.__executable_test:
            self.__executable_test['resultLinks'].append(link)

    @adapter.hookimpl
    def add_message(self, test_message):
        if self.__executable_test:
            self.__executable_test['message'] = str(test_message)

    @adapter.hookimpl
    def add_attachments(self, attach_paths: list or tuple):
        if self.__executable_test:
            self.__executable_test['attachments'] += self.__adapter_manager.load_attachments(attach_paths)

    @adapter.hookimpl
    def create_attachment(self, body, name: str):
        if self.__executable_test:
            self.__executable_test['attachments'] += self.__adapter_manager.create_attachment(body, name)

    @adapter.hookimpl
    def add_work_item_id(self, test_work_item_id: str):
        if self.__executable_test:
            work_item_ids = self.__executable_test['workItemsID']
            if not isinstance(work_item_ids, list):
                work_item_ids = list(work_item_ids)
                self.__executable_test['workItemsID'] = work_item_ids
            work_item_ids.append(test_work_item_id)

    @adapter.hookimpl
    def add_display_name(self, test_display_name: str):
        if self.__executable_test:
            self.__executable_test['autoTestName'] = test_display_name

    @adapter.hookimpl
    def add_namespace(self, test_namespace: str):
        if self.__executable_test:
            self.__executable_test['namespace'] = test_namespace

    @adapter.hookimpl
    def add_classname(self, test_classname: str):
        if self.__executable_test:
            self.__executable_test['classname'] = test_classname

    @adapter.hookimpl
    def add_external_id(self, test_external_id: str):
        if self.__executable_test:
            self.__executable_test['externalID'] = test_external_id

    @adapter.hookimpl
    def add_title(self, test_title: str):
        if self.__executable_test:
            self.__executable_test['title'] = str(test_title)

    @adapter.hookimpl
    def add_description(self, test_description: str):
        if self.__executable_test:
            self.__executable_test['description'] = test_description

    @adapter.hookimpl
    def add_label(self, test_label: str):
        if self.__executable_test:
            self.__executable_test['labels'].append({'name': test_label})

    @adapter.hookimpl
    def add_tag(self, test_tag: str):
        if self.__executable_test:
            self.__executable_test['tags'].append(test_tag)

    @adapter.hookimpl
    def add_parameter(self, name: str, value: str):
        if self.__executable_test:
            self.__executable_test['parameters'][name] = value

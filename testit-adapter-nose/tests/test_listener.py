from unittest.mock import MagicMock

from testit_adapter_nose.listener import AdapterListener


def _make_executable_test(**overrides):
    executable_test = {
        'externalID': 'ext',
        'autoTestName': 'name',
        'resultLinks': [],
        'attachments': [],
        'parameters': {},
        'namespace': 'ns',
        'classname': 'cls',
        'title': None,
        'description': None,
        'labels': [],
        'tags': [],
        'workItemsID': [],
        'message': None,
    }
    executable_test.update(overrides)
    return executable_test


def _make_listener(executable_test=None):
    adapter_manager = MagicMock()
    step_manager = MagicMock()
    listener = AdapterListener(adapter_manager, step_manager, '/tmp')
    if executable_test is not None:
        listener._AdapterListener__executable_test = executable_test
    return listener, adapter_manager, executable_test


class TestAdapterListenerHooks:
    def test_add_link(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)
        link = {'url': 'https://example.test'}

        listener.add_link(link)

        assert executable_test['resultLinks'] == [link]

    def test_add_message(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_message(123)

        assert executable_test['message'] == '123'

    def test_add_attachments(self):
        executable_test = _make_executable_test()
        listener, adapter_manager, executable_test = _make_listener(executable_test)
        adapter_manager.load_attachments.return_value = ['a1']

        listener.add_attachments(['file.txt'])

        adapter_manager.load_attachments.assert_called_once_with(['file.txt'])
        assert executable_test['attachments'] == ['a1']

    def test_create_attachment(self):
        executable_test = _make_executable_test()
        listener, adapter_manager, executable_test = _make_listener(executable_test)
        adapter_manager.create_attachment.return_value = ['att']

        listener.create_attachment('body', 'name.txt')

        adapter_manager.create_attachment.assert_called_once_with('body', 'name.txt')
        assert executable_test['attachments'] == ['att']

    def test_add_work_item_id(self):
        executable_test = _make_executable_test(workItemsID=['1'])
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_work_item_id('2')

        assert executable_test['workItemsID'] == ['1', '2']

    def test_add_work_item_id_normalizes_non_list(self):
        executable_test = _make_executable_test(workItemsID=('1', '2'))
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_work_item_id('3')

        assert executable_test['workItemsID'] == ['1', '2', '3']

    def test_add_display_name(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_display_name('Display')

        assert executable_test['autoTestName'] == 'Display'

    def test_add_namespace(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_namespace('new.ns')

        assert executable_test['namespace'] == 'new.ns'

    def test_add_classname(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_classname('NewClass')

        assert executable_test['classname'] == 'NewClass'

    def test_add_external_id(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_external_id('new-ext')

        assert executable_test['externalID'] == 'new-ext'

    def test_add_title(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_title(42)

        assert executable_test['title'] == '42'

    def test_add_description(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_description('desc')

        assert executable_test['description'] == 'desc'

    def test_add_label(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_label('L1')

        assert executable_test['labels'] == [{'name': 'L1'}]

    def test_add_tag(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_tag('t1')

        assert executable_test['tags'] == ['t1']

    def test_add_parameter(self):
        executable_test = _make_executable_test()
        listener, _, executable_test = _make_listener(executable_test)

        listener.add_parameter('k', 'v')

        assert executable_test['parameters'] == {'k': 'v'}


class TestAdapterListenerHooksWithoutExecutableTest:
    def test_add_link_noop(self):
        listener, _, _ = _make_listener(None)
        listener._AdapterListener__executable_test = None

        listener.add_link({'url': 'https://example.test'})

        assert listener._AdapterListener__executable_test is None

    def test_add_work_item_id_noop(self):
        listener, _, _ = _make_listener(None)
        listener._AdapterListener__executable_test = None

        listener.add_work_item_id('1')

        assert listener._AdapterListener__executable_test is None
